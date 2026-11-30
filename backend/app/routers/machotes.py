"""Machotes: cuestionario + variantes. Cada juzgado arranca con los de app/redaccion/base.py."""

import uuid

from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from app.auditoria import registrar
from app.deps import DB, Actual, ClienteInfo, obtener, verificar_version
from app.models import Firmante, Machote
from app.permisos import exigir
from app.redaccion import base, extraccion, generar, plantillas
from app.routers.juzgado import parciales_de
from app.schemas import (
    BorradorSalida,
    ExtraerEntrada,
    MachoteCambio,
    MachoteEntrada,
    MachoteResumen,
    MachoteSalida,
    VistaPreviaEntrada,
)

router = APIRouter(prefix="/machotes", tags=["machotes"])
TIPOS_PREGUNTA = {"texto", "parrafo", "fecha", "hora", "numero", "select", "sino", "personas", "correo", "firmante"}


def validar_machote(preguntas: list[dict], variantes: list[dict], parciales: dict) -> None:
    ids = set()
    for p in preguntas:
        if not isinstance(p.get("id"), str) or not p["id"].replace("_", "").isalnum() or p["id"] in ids:
            raise HTTPException(
                422, {"codigo": "pregunta_invalida", "mensaje": f"Pregunta con id inválido o repetido: {p.get('id')}"}
            )
        if p.get("tipo") not in TIPOS_PREGUNTA or not p.get("etiqueta"):
            raise HTTPException(
                422,
                {"codigo": "pregunta_invalida", "mensaje": f"La pregunta {p['id']} necesita tipo y etiqueta válidos."},
            )
        ids.add(p["id"])
    claves = [v["clave"] for v in variantes]
    if len(set(claves)) != len(claves):
        raise HTTPException(422, {"codigo": "variante_repetida", "mensaje": "Dos variantes tienen la misma clave."})
    for v in variantes:
        try:
            plantillas.validar(v["plantilla"], parciales)
            plantillas.validar(v.get("rubro", ""), parciales)
        except plantillas.ErrorPlantilla as e:
            raise HTTPException(
                422, {"codigo": "plantilla_invalida", "mensaje": f"Variante «{v['nombre']}»: {e}"}
            ) from None


def resumen(m: Machote) -> MachoteResumen:
    r = MachoteResumen.model_validate(m)
    r.variantes_n = len(m.variantes or [])
    return r


async def sembrar(db, despacho_id: uuid.UUID) -> None:
    """Carga los machotes base si el juzgado no tiene ninguno."""
    hay = await db.scalar(select(Machote.id).where(Machote.despacho_id == despacho_id).limit(1))
    if hay:
        return
    for m in base.MACHOTES:
        c = base.con_comunes(m)
        db.add(
            Machote(
                despacho_id=despacho_id,
                clave=c["clave"],
                nombre=c["nombre"],
                descripcion=c["descripcion"],
                preguntas=c["preguntas"],
                variantes=c["variantes"],
            )
        )
    await db.flush()


@router.get("", response_model=list[MachoteResumen])
async def listar(usuario: Actual, db: DB, todos: bool = False):
    exigir(usuario, "machote:ver")
    await sembrar(db, usuario.despacho_id)
    await db.commit()
    q = select(Machote).where(Machote.despacho_id == usuario.despacho_id, Machote.eliminado_en.is_(None))
    if not todos:
        q = q.where(Machote.activo.is_(True))
    return [resumen(m) for m in (await db.execute(q.order_by(Machote.nombre))).scalars()]


@router.get("/{mid}", response_model=MachoteSalida)
async def ver(mid: uuid.UUID, usuario: Actual, db: DB):
    exigir(usuario, "machote:ver")
    m = await obtener(db, Machote, mid, usuario)
    s = MachoteSalida.model_validate(m)
    s.variantes_n = len(m.variantes)
    return s


@router.post("", response_model=MachoteSalida, status_code=201)
async def crear(datos: MachoteEntrada, usuario: Actual, db: DB, cli: ClienteInfo):
    exigir(usuario, "machote:administrar")
    variantes = [v.model_dump() for v in datos.variantes]
    validar_machote(datos.preguntas, variantes, (await parciales_de(db, usuario.despacho_id)).bloques)
    m = Machote(
        despacho_id=usuario.despacho_id,
        clave=datos.clave,
        nombre=datos.nombre,
        descripcion=datos.descripcion,
        preguntas=datos.preguntas,
        variantes=variantes,
    )
    db.add(m)
    await db.flush()
    registrar(db, usuario, "crear", "machote", m.id, detalle={"nombre": m.nombre}, cliente=cli)
    await db.commit()
    return MachoteSalida.model_validate(m)


@router.patch("/{mid}", response_model=MachoteSalida)
async def cambiar(mid: uuid.UUID, datos: MachoteCambio, usuario: Actual, db: DB, cli: ClienteInfo):
    exigir(usuario, "machote:administrar")
    m = await obtener(db, Machote, mid, usuario)
    verificar_version(m, datos.version)
    cambios = datos.model_dump(exclude_unset=True, exclude={"version"})
    if "variantes" in cambios or "preguntas" in cambios:
        validar_machote(
            cambios.get("preguntas", m.preguntas),
            cambios.get("variantes", m.variantes),
            (await parciales_de(db, usuario.despacho_id)).bloques,
        )
    for k, v in cambios.items():
        setattr(m, k, v)
    registrar(db, usuario, "editar", "machote", m.id, detalle={"campos": sorted(cambios)}, cliente=cli)
    await db.commit()
    return MachoteSalida.model_validate(m)


@router.post("/vista-previa", response_model=list[BorradorSalida])
async def vista_previa(datos: VistaPreviaEntrada, usuario: Actual, db: DB):
    """Genera los borradores sin guardar nada: sirve al llenar el cuestionario y al editar machotes."""
    exigir(usuario, "machote:ver")
    parciales = (await parciales_de(db, usuario.despacho_id)).bloques
    if datos.machote:
        machote = {**datos.machote.model_dump(), "variantes": [v.model_dump() for v in datos.machote.variantes]}
        validar_machote(machote["preguntas"], machote["variantes"], parciales)
    elif datos.machote_id:
        m = await obtener(db, Machote, datos.machote_id, usuario)
        machote = {"nombre": m.nombre, "preguntas": m.preguntas, "variantes": m.variantes}
    else:
        raise HTTPException(422, {"codigo": "validacion", "mensaje": "Indica el machote."})
    firmante = None
    if datos.firmante_id:
        f = await obtener(db, Firmante, datos.firmante_id, usuario)
        firmante = {"nombre": f.nombre, "genero": f.genero.value, "cargo": f.cargo}
    from app.models import Despacho

    d = await db.get(Despacho, usuario.despacho_id)
    return generar.generar(
        machote,
        parciales,
        datos.respuestas,
        firmante,
        {"ciudad": d.ciudad, "domicilio_tribunal": d.domicilio},
        datos.escrito,
    )


@router.post("/extraer")
async def extraer(datos: ExtraerEntrada, usuario: Actual):
    exigir(usuario, "proyecto:crear")
    return extraccion.extraer(datos.texto)
