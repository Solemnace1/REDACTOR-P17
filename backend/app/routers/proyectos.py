"""Proyectos de acuerdo: cuestionario → borradores por variante → revisión → aprobación → Word.

Flujo: borrador → (enviar) en_revision → (aprobar) aprobado | (devolver) devuelto → borrador…
Un proyecto aprobado ya no se edita; si hace falta corregir, el titular lo devuelve primero."""

import json
import re
import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, Response
from sqlalchemy import func, select

from app.auditoria import registrar
from app.deps import DB, Actual, ClienteInfo, obtener, verificar_version
from app.models import Borrador, Comentario, Despacho, Estado, Firmante, Machote, Proyecto, Rol, Usuario
from app.permisos import exigir
from app.redaccion import comparar, documento, generar
from app.redaccion.diseno import Diseno
from app.routers.juzgado import parciales_de
from app.schemas import (
    BorradorSalida,
    ComentarioEntrada,
    DecisionEntrada,
    DiferenciaSalida,
    EdicionEntrada,
    EleccionEntrada,
    Pagina,
    PanelSalida,
    ProyectoCambio,
    ProyectoEntrada,
    ProyectoResumen,
    ProyectoSalida,
)

router = APIRouter(prefix="/proyectos", tags=["proyectos"])


def _error(codigo: str, mensaje: str, status: int = 409, detalle=None) -> HTTPException:
    return HTTPException(status, {"codigo": codigo, "mensaje": mensaje, "detalle": detalle})


def _firmante_dict(f: Firmante | None) -> dict | None:
    return {"nombre": f.nombre, "genero": f.genero.value, "cargo": f.cargo} if f else None


def _resumen(p: Proyecto, nombres: dict | None = None) -> ProyectoResumen:
    return ProyectoResumen(
        id=p.id,
        causa=p.causa,
        titulo=p.titulo,
        machote_nombre=p.machote.nombre,
        estado=p.estado,
        variante_elegida=p.variante_elegida,
        firmante_nombre=p.firmante.nombre if p.firmante else None,
        creado_por_nombre=(nombres or {}).get(p.creado_por_id),
        actualizado_en=p.actualizado_en,
        version=p.version,
    )


def _titulo(machote: Machote, respuestas: dict) -> str:
    personas = respuestas.get("imputados") or []
    nombres = ", ".join(x.get("nombre", "") for x in personas if x.get("nombre"))
    return f"{machote.nombre}{' — ' + nombres if nombres else ''}"[:300]


async def _contexto_generacion(db, p: Proyecto, usuario: Usuario):
    parciales = (await parciales_de(db, usuario.despacho_id)).bloques
    d = await db.get(Despacho, usuario.despacho_id)
    machote = {"nombre": p.machote.nombre, "preguntas": p.machote.preguntas, "variantes": p.machote.variantes}
    return machote, parciales, {"ciudad": d.ciudad, "domicilio_tribunal": d.domicilio}


async def _ultimos(db, pid: uuid.UUID) -> dict[str, Borrador]:
    filas = (
        await db.execute(
            select(Borrador).where(Borrador.proyecto_id == pid).order_by(Borrador.variante, Borrador.numero)
        )
    ).scalars()
    ultimos: dict[str, Borrador] = {}
    for b in filas:
        ultimos[b.variante] = b
    return ultimos


async def _generar_borradores(db, p: Proyecto, usuario: Usuario) -> None:
    machote, parciales, juzgado = await _contexto_generacion(db, p, usuario)
    respuestas = json.loads(p.respuestas)
    previos = await _ultimos(db, p.id)
    for b in generar.generar(machote, parciales, respuestas, _firmante_dict(p.firmante), juzgado, p.escrito):
        n = previos[b["variante"]].numero + 1 if b["variante"] in previos else 1
        if b["variante"] in previos and previos[b["variante"]].texto == b["texto"]:
            continue
        db.add(
            Borrador(
                proyecto_id=p.id,
                variante=b["variante"],
                numero=n,
                texto=b["texto"],
                origen="generado",
                autor_id=usuario.id,
            )
        )
    await db.flush()


async def _salida(db, p: Proyecto) -> ProyectoSalida:
    respuestas = json.loads(p.respuestas)
    firm = _firmante_dict(p.firmante)
    nombres_var = {v["clave"]: v["nombre"] for v in p.machote.variantes}
    borradores = []
    for b in (await _ultimos(db, p.id)).values():
        hallazgos = generar.revisar_texto({"preguntas": p.machote.preguntas}, respuestas, firm, b.texto, p.escrito)
        faltantes = sorted(set(re.findall(r"\[([A-ZÁÉÍÓÚÑ ()]{3,})\]", b.texto)))
        borradores.append(
            BorradorSalida(
                id=b.id,
                variante=b.variante,
                nombre=nombres_var.get(b.variante, b.variante),
                numero=b.numero,
                origen=b.origen,
                texto=b.texto,
                faltantes=faltantes,
                hallazgos=hallazgos,
                creado_en=b.creado_en,
            )
        )
    orden = list(nombres_var)
    borradores.sort(key=lambda x: orden.index(x.variante) if x.variante in orden else 99)
    coms = (
        (await db.execute(select(Comentario).where(Comentario.proyecto_id == p.id).order_by(Comentario.creado_en)))
        .scalars()
        .all()
    )
    creador = await db.get(Usuario, p.creado_por_id)
    return ProyectoSalida(
        **_resumen(p, {p.creado_por_id: creador.nombre_completo if creador else None}).model_dump(),
        machote_id=p.machote_id,
        firmante_id=p.firmante_id,
        respuestas=respuestas,
        escrito=p.escrito,
        texto_final=p.texto_final,
        diseno=p.diseno,
        diseno_efectivo=_diseno(p).model_dump(),
        borradores=borradores,
        comentarios=[
            {"id": c.id, "texto": c.texto, "autor_nombre": c.autor.nombre_completo, "creado_en": c.creado_en}
            for c in coms
        ],
        aprobado_en=p.aprobado_en,
    )


def _diseno(p: Proyecto) -> Diseno:
    if p.diseno:
        return Diseno.model_validate(p.diseno)
    if p.firmante and p.firmante.diseno:
        return Diseno.model_validate(p.firmante.diseno)
    return Diseno()


def _editable(p: Proyecto) -> None:
    if p.estado in (Estado.aprobado, Estado.en_revision):
        raise _error(
            "no_editable",
            "Este proyecto está "
            + ("aprobado" if p.estado == Estado.aprobado else "en revisión")
            + "; no se puede editar.",
        )


# ---------------------------------------------------------------- consulta


@router.get("", response_model=Pagina[ProyectoResumen])
async def listar(
    usuario: Actual, db: DB, estado: Estado | None = None, q: str | None = None, pagina: int = 1, limite: int = 30
):
    exigir(usuario, "proyecto:ver")
    base = select(Proyecto).where(Proyecto.despacho_id == usuario.despacho_id, Proyecto.eliminado_en.is_(None))
    if estado:
        base = base.where(Proyecto.estado == estado)
    if q:
        base = base.where(Proyecto.causa.ilike(f"%{q.strip()}%"))
    total = await db.scalar(select(func.count()).select_from(base.subquery()))
    limite = max(1, min(limite, 100))
    filas = (
        (await db.execute(base.order_by(Proyecto.actualizado_en.desc()).offset((pagina - 1) * limite).limit(limite)))
        .unique()
        .scalars()
        .all()
    )
    nombres = dict(
        (
            await db.execute(
                select(Usuario.id, Usuario.nombre_completo).where(Usuario.despacho_id == usuario.despacho_id)
            )
        ).all()
    )
    return Pagina(elementos=[_resumen(p, nombres) for p in filas], total=total or 0, pagina=pagina, limite=limite)


@router.get("/panel", response_model=PanelSalida)
async def panel(usuario: Actual, db: DB):
    exigir(usuario, "proyecto:ver")
    vivos = select(Proyecto).where(Proyecto.despacho_id == usuario.despacho_id, Proyecto.eliminado_en.is_(None))
    todos = (await db.execute(vivos.order_by(Proyecto.actualizado_en.desc()))).unique().scalars().all()
    nombres = dict(
        (
            await db.execute(
                select(Usuario.id, Usuario.nombre_completo).where(Usuario.despacho_id == usuario.despacho_id)
            )
        ).all()
    )
    por_estado = {e.value: 0 for e in Estado}
    por_machote: dict[str, int] = {}
    for p in todos:
        por_estado[p.estado.value] += 1
        por_machote[p.machote.nombre] = por_machote.get(p.machote.nombre, 0) + 1
    mios = [p for p in todos if usuario.rol == Rol.titular or p.creado_por_id == usuario.id]
    return PanelSalida(
        por_estado=por_estado,
        pendientes_revision=[_resumen(p, nombres) for p in todos if p.estado == Estado.en_revision][:20],
        devueltos=[_resumen(p, nombres) for p in mios if p.estado == Estado.devuelto][:20],
        recientes=[_resumen(p, nombres) for p in mios][:10],
        por_machote=[{"nombre": k, "total": v} for k, v in sorted(por_machote.items(), key=lambda x: -x[1])],
    )


@router.get("/{pid}", response_model=ProyectoSalida)
async def ver(pid: uuid.UUID, usuario: Actual, db: DB):
    exigir(usuario, "proyecto:ver")
    return await _salida(db, await obtener(db, Proyecto, pid, usuario))


# ---------------------------------------------------------------- edición


@router.post("", response_model=ProyectoSalida, status_code=201)
async def crear(datos: ProyectoEntrada, usuario: Actual, db: DB, cli: ClienteInfo):
    exigir(usuario, "proyecto:crear")
    m = await obtener(db, Machote, datos.machote_id, usuario)
    if datos.firmante_id:
        await obtener(db, Firmante, datos.firmante_id, usuario)
    faltan = generar.faltan_requeridas(m.preguntas, datos.respuestas)
    if not (datos.respuestas.get("causa") or "").strip():
        faltan = faltan or ["Causa penal"]
    if "Causa penal" in faltan:
        raise _error("validacion", "Falta la causa penal.", 422, {"faltan": faltan})
    p = Proyecto(
        despacho_id=usuario.despacho_id,
        machote_id=m.id,
        firmante_id=datos.firmante_id or None,
        causa=datos.respuestas["causa"].strip()[:60],
        titulo=_titulo(m, datos.respuestas),
        respuestas=json.dumps(datos.respuestas, ensure_ascii=False),
        escrito=datos.escrito,
        creado_por_id=usuario.id,
    )
    db.add(p)
    await db.flush()
    await db.refresh(p, ["machote", "firmante"])
    await _generar_borradores(db, p, usuario)
    registrar(
        db,
        usuario,
        "crear",
        "proyecto",
        p.id,
        proyecto_id=p.id,
        detalle={"machote": m.nombre, "causa": p.causa},
        cliente=cli,
    )
    await db.commit()
    return await _salida(db, p)


@router.patch("/{pid}", response_model=ProyectoSalida)
async def cambiar(pid: uuid.UUID, datos: ProyectoCambio, usuario: Actual, db: DB, cli: ClienteInfo):
    """Cambiar respuestas regenera los borradores (las ediciones a mano se conservan como versión anterior)."""
    exigir(usuario, "proyecto:editar")
    p = await obtener(db, Proyecto, pid, usuario)
    cambios = datos.model_dump(exclude_unset=True, exclude={"version"})
    if set(cambios) - {"diseno"}:
        _editable(p)
    verificar_version(p, datos.version)
    if "firmante_id" in cambios and cambios["firmante_id"]:
        await obtener(db, Firmante, cambios["firmante_id"], usuario)
    if "respuestas" in cambios:
        p.respuestas = json.dumps(cambios["respuestas"], ensure_ascii=False)
        p.causa = (cambios["respuestas"].get("causa") or p.causa).strip()[:60]
        p.titulo = _titulo(p.machote, cambios["respuestas"])
    if "escrito" in cambios:
        p.escrito = cambios["escrito"]
    if "firmante_id" in cambios:
        p.firmante_id = cambios["firmante_id"]
    if "diseno" in cambios:
        p.diseno = cambios["diseno"]
    await db.flush()
    await db.refresh(p, ["firmante"])
    if {"respuestas", "firmante_id", "escrito"} & set(cambios):
        await _generar_borradores(db, p, usuario)
        if p.estado == Estado.devuelto:
            p.estado = Estado.borrador
    registrar(
        db, usuario, "editar", "proyecto", p.id, proyecto_id=p.id, detalle={"campos": sorted(cambios)}, cliente=cli
    )
    await db.commit()
    return await _salida(db, p)


@router.post("/{pid}/borradores", response_model=ProyectoSalida)
async def editar_borrador(pid: uuid.UUID, datos: EdicionEntrada, usuario: Actual, db: DB, cli: ClienteInfo):
    exigir(usuario, "proyecto:editar")
    p = await obtener(db, Proyecto, pid, usuario)
    _editable(p)
    verificar_version(p, datos.version)
    ultimos = await _ultimos(db, p.id)
    if datos.variante not in ultimos:
        raise _error("no_encontrado", "Esa variante no existe en este proyecto.", 404)
    db.add(
        Borrador(
            proyecto_id=p.id,
            variante=datos.variante,
            numero=ultimos[datos.variante].numero + 1,
            texto=datos.texto,
            origen="editado",
            autor_id=usuario.id,
        )
    )
    registrar(
        db,
        usuario,
        "editar_borrador",
        "proyecto",
        p.id,
        proyecto_id=p.id,
        detalle={"variante": datos.variante},
        cliente=cli,
    )
    await db.commit()
    return await _salida(db, p)


@router.get("/{pid}/borradores/{variante}/historial", response_model=list[BorradorSalida])
async def historial(pid: uuid.UUID, variante: str, usuario: Actual, db: DB):
    exigir(usuario, "proyecto:ver")
    p = await obtener(db, Proyecto, pid, usuario)
    filas = (
        (
            await db.execute(
                select(Borrador)
                .where(Borrador.proyecto_id == p.id, Borrador.variante == variante)
                .order_by(Borrador.numero.desc())
            )
        )
        .scalars()
        .all()
    )
    return [
        BorradorSalida(
            id=b.id, variante=b.variante, numero=b.numero, origen=b.origen, texto=b.texto, creado_en=b.creado_en
        )
        for b in filas
    ]


@router.get("/{pid}/comparar", response_model=DiferenciaSalida)
async def diferencias(pid: uuid.UUID, a: str, b: str, usuario: Actual, db: DB):
    """`a` y `b` son claves de variante, o `variante:numero` para comparar versiones."""
    exigir(usuario, "proyecto:ver")
    p = await obtener(db, Proyecto, pid, usuario)

    async def texto(ref: str) -> str:
        var, _, num = ref.partition(":")
        q = select(Borrador).where(Borrador.proyecto_id == p.id, Borrador.variante == var)
        q = q.where(Borrador.numero == int(num)) if num.isdigit() else q.order_by(Borrador.numero.desc())
        x = (await db.execute(q.limit(1))).scalar_one_or_none()
        if x is None:
            raise _error("no_encontrado", f"No existe el borrador {ref}.", 404)
        return x.texto

    tramos = comparar.diferencias(await texto(a), await texto(b))
    return DiferenciaSalida(tramos=tramos, **comparar.resumen(tramos))


@router.post("/{pid}/elegir", response_model=ProyectoSalida)
async def elegir(pid: uuid.UUID, datos: EleccionEntrada, usuario: Actual, db: DB, cli: ClienteInfo):
    exigir(usuario, "proyecto:editar")
    p = await obtener(db, Proyecto, pid, usuario)
    _editable(p)
    if datos.variante not in await _ultimos(db, p.id):
        raise _error("no_encontrado", "Esa variante no existe en este proyecto.", 404)
    verificar_version(p, datos.version)
    p.variante_elegida = datos.variante
    registrar(
        db,
        usuario,
        "elegir_variante",
        "proyecto",
        p.id,
        proyecto_id=p.id,
        detalle={"variante": datos.variante},
        cliente=cli,
    )
    await db.commit()
    return await _salida(db, p)


# ---------------------------------------------------------------- flujo de revisión


async def _comentar(db, p: Proyecto, usuario: Usuario, texto: str | None) -> None:
    if texto and texto.strip():
        db.add(Comentario(proyecto_id=p.id, autor_id=usuario.id, texto=texto.strip()))


async def _texto_elegido(db, p: Proyecto) -> str:
    if not p.variante_elegida:
        raise _error("sin_variante", "Primero elige cuál borrador se va a usar.")
    return (await _ultimos(db, p.id))[p.variante_elegida].texto


@router.post("/{pid}/enviar", response_model=ProyectoSalida)
async def enviar(pid: uuid.UUID, datos: DecisionEntrada, usuario: Actual, db: DB, cli: ClienteInfo):
    exigir(usuario, "proyecto:enviar")
    p = await obtener(db, Proyecto, pid, usuario)
    if p.estado not in (Estado.borrador, Estado.devuelto):
        raise _error("estado_invalido", "Solo se envía a revisión un proyecto en borrador o devuelto.")
    await _texto_elegido(db, p)
    verificar_version(p, datos.version)
    p.estado = Estado.en_revision
    await _comentar(db, p, usuario, datos.comentario)
    registrar(db, usuario, "enviar_revision", "proyecto", p.id, proyecto_id=p.id, cliente=cli)
    await db.commit()
    return await _salida(db, p)


@router.post("/{pid}/aprobar", response_model=ProyectoSalida)
async def aprobar(pid: uuid.UUID, datos: DecisionEntrada, usuario: Actual, db: DB, cli: ClienteInfo):
    exigir(usuario, "proyecto:aprobar")
    p = await obtener(db, Proyecto, pid, usuario)
    if p.estado == Estado.aprobado:
        raise _error("estado_invalido", "Ya está aprobado.")
    texto = await _texto_elegido(db, p)
    hallazgos = generar.revisar_texto(
        {"preguntas": p.machote.preguntas}, json.loads(p.respuestas), _firmante_dict(p.firmante), texto, p.escrito
    )
    errores = [h for h in hallazgos if h["nivel"] == "error"]
    avisos = [h for h in hallazgos if h["nivel"] == "aviso"]
    if errores:
        raise _error("revision_con_errores", "El borrador tiene errores que corregir antes de aprobar.", 422, errores)
    if avisos and not datos.aceptar_avisos:
        raise _error("revision_con_avisos", "Revisa los avisos y confirma para aprobar.", 409, avisos)
    if not p.firmante_id:
        raise _error("sin_firmante", "Indica quién firma antes de aprobar.", 422)
    verificar_version(p, datos.version)
    p.estado, p.texto_final, p.aprobado_por_id, p.aprobado_en = Estado.aprobado, texto, usuario.id, datetime.now(UTC)
    await _comentar(db, p, usuario, datos.comentario)
    registrar(
        db,
        usuario,
        "aprobar",
        "proyecto",
        p.id,
        proyecto_id=p.id,
        detalle={"variante": p.variante_elegida, "avisos_aceptados": len(avisos)},
        cliente=cli,
    )
    await db.commit()
    return await _salida(db, p)


@router.post("/{pid}/devolver", response_model=ProyectoSalida)
async def devolver(pid: uuid.UUID, datos: DecisionEntrada, usuario: Actual, db: DB, cli: ClienteInfo):
    exigir(usuario, "proyecto:aprobar")
    p = await obtener(db, Proyecto, pid, usuario)
    if p.estado not in (Estado.en_revision, Estado.aprobado):
        raise _error("estado_invalido", "Solo se devuelve un proyecto en revisión o aprobado.")
    if not (datos.comentario or "").strip():
        raise _error("validacion", "Escribe qué hay que corregir.", 422)
    verificar_version(p, datos.version)
    p.estado, p.texto_final, p.aprobado_por_id, p.aprobado_en = Estado.devuelto, None, None, None
    await _comentar(db, p, usuario, datos.comentario)
    registrar(db, usuario, "devolver", "proyecto", p.id, proyecto_id=p.id, cliente=cli)
    await db.commit()
    return await _salida(db, p)


@router.post("/{pid}/comentarios", response_model=ProyectoSalida, status_code=201)
async def comentar(pid: uuid.UUID, datos: ComentarioEntrada, usuario: Actual, db: DB):
    exigir(usuario, "proyecto:ver")
    p = await obtener(db, Proyecto, pid, usuario)
    await _comentar(db, p, usuario, datos.texto)
    await db.commit()
    return await _salida(db, p)


@router.delete("/{pid}", status_code=204)
async def eliminar(pid: uuid.UUID, usuario: Actual, db: DB, cli: ClienteInfo):
    exigir(usuario, "proyecto:eliminar")
    p = await obtener(db, Proyecto, pid, usuario)
    p.eliminado_en = datetime.now(UTC)
    registrar(db, usuario, "eliminar", "proyecto", p.id, proyecto_id=p.id, cliente=cli)
    await db.commit()


# ---------------------------------------------------------------- Word


@router.get("/{pid}/word")
async def word(pid: uuid.UUID, usuario: Actual, db: DB, cli: ClienteInfo, variante: str | None = None):
    """El aprobado sale limpio; cualquier otro lleva la marca BORRADOR (si el diseño la tiene)."""
    exigir(usuario, "proyecto:ver")
    p = await obtener(db, Proyecto, pid, usuario)
    if p.estado == Estado.aprobado and not variante:
        texto, es_borrador, var = p.texto_final, False, p.variante_elegida
    else:
        ultimos = await _ultimos(db, p.id)
        var = variante or p.variante_elegida or next(iter(ultimos), None)
        if var not in ultimos:
            raise _error("no_encontrado", "Esa variante no existe en este proyecto.", 404)
        texto, es_borrador = ultimos[var].texto, True
    datos = documento.generar(texto, _diseno(p), borrador=es_borrador, titulo=p.titulo)
    registrar(
        db,
        usuario,
        "descargar_word",
        "proyecto",
        p.id,
        proyecto_id=p.id,
        detalle={"variante": var, "borrador": es_borrador},
        cliente=cli,
    )
    await db.commit()
    nombre = f"{p.causa.replace('/', '-')}_{var}{'_BORRADOR' if es_borrador else ''}.docx"
    return Response(
        datos,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f'attachment; filename="{nombre}"'},
    )
