"""Datos del juzgado, firmantes (con su diseño de Word), bloques comunes y bitácora."""

import uuid

from fastapi import APIRouter
from sqlalchemy import select

from app.auditoria import instantanea, registrar
from app.deps import DB, Actual, ClienteInfo, obtener, verificar_version
from app.models import Auditoria, Despacho, Firmante, Parciales
from app.permisos import exigir
from app.redaccion import base
from app.redaccion.diseno import PREDETERMINADOS
from app.schemas import (
    AuditoriaSalida,
    FirmanteCambio,
    FirmanteEntrada,
    FirmanteSalida,
    JuzgadoCambio,
    JuzgadoSalida,
    ParcialesEntrada,
)

router = APIRouter(tags=["juzgado"])


@router.get("/juzgado", response_model=JuzgadoSalida)
async def ver(usuario: Actual, db: DB):
    return await db.get(Despacho, usuario.despacho_id)


@router.patch("/juzgado", response_model=JuzgadoSalida)
async def cambiar(datos: JuzgadoCambio, usuario: Actual, db: DB, cli: ClienteInfo):
    exigir(usuario, "juzgado:administrar")
    d = await db.get(Despacho, usuario.despacho_id)
    cambios = datos.model_dump(exclude_unset=True)
    for k, v in cambios.items():
        setattr(d, k, v)
    registrar(db, usuario, "editar", "juzgado", d.id, detalle=cambios, cliente=cli)
    await db.commit()
    return d


@router.get("/disenos")
async def disenos(usuario: Actual):
    return {k: v.model_dump() for k, v in PREDETERMINADOS.items()}


@router.get("/firmantes", response_model=list[FirmanteSalida])
async def firmantes(usuario: Actual, db: DB):
    exigir(usuario, "firmante:ver")
    q = (
        select(Firmante)
        .where(Firmante.despacho_id == usuario.despacho_id, Firmante.eliminado_en.is_(None))
        .order_by(Firmante.nombre)
    )
    return (await db.execute(q)).scalars().all()


@router.post("/firmantes", response_model=FirmanteSalida, status_code=201)
async def crear_firmante(datos: FirmanteEntrada, usuario: Actual, db: DB, cli: ClienteInfo):
    exigir(usuario, "firmante:administrar")
    f = Firmante(
        despacho_id=usuario.despacho_id,
        nombre=datos.nombre,
        genero=datos.genero,
        cargo=datos.cargo,
        diseno=datos.diseno.model_dump(),
    )
    db.add(f)
    await db.flush()
    registrar(db, usuario, "crear", "firmante", f.id, detalle={"nombre": f.nombre}, cliente=cli)
    await db.commit()
    return f


@router.patch("/firmantes/{fid}", response_model=FirmanteSalida)
async def cambiar_firmante(fid: uuid.UUID, datos: FirmanteCambio, usuario: Actual, db: DB, cli: ClienteInfo):
    exigir(usuario, "firmante:administrar")
    f = await obtener(db, Firmante, fid, usuario)
    verificar_version(f, datos.version)
    antes = instantanea(f, ["nombre", "genero", "cargo", "activo"])
    for k, v in datos.model_dump(exclude_unset=True, exclude={"version"}).items():
        setattr(f, k, v)
    registrar(
        db,
        usuario,
        "editar",
        "firmante",
        f.id,
        detalle={"antes": antes, "diseno_cambiado": datos.diseno is not None},
        cliente=cli,
    )
    await db.commit()
    return f


async def parciales_de(db, despacho_id: uuid.UUID) -> Parciales:
    p = await db.scalar(select(Parciales).where(Parciales.despacho_id == despacho_id))
    if p is None:
        p = Parciales(despacho_id=despacho_id, bloques=dict(base.PARCIALES))
        db.add(p)
        await db.flush()
    return p


@router.get("/parciales")
async def ver_parciales(usuario: Actual, db: DB):
    exigir(usuario, "machote:ver")
    p = await parciales_de(db, usuario.despacho_id)
    await db.commit()
    return {"bloques": p.bloques, "version": p.version}


@router.put("/parciales")
async def guardar_parciales(datos: ParcialesEntrada, usuario: Actual, db: DB, cli: ClienteInfo):
    from app.redaccion import plantillas

    exigir(usuario, "machote:administrar")
    for texto in datos.bloques.values():
        plantillas.validar(texto, datos.bloques)
    p = await parciales_de(db, usuario.despacho_id)
    verificar_version(p, datos.version)
    p.bloques = datos.bloques
    registrar(db, usuario, "editar", "parciales", p.id, detalle={"bloques": sorted(datos.bloques)}, cliente=cli)
    await db.commit()
    return {"bloques": p.bloques, "version": p.version}


@router.get("/auditoria", response_model=list[AuditoriaSalida])
async def auditoria(usuario: Actual, db: DB, proyecto_id: uuid.UUID | None = None, limite: int = 200):
    exigir(usuario, "auditoria:ver")
    q = select(Auditoria).where(Auditoria.despacho_id == usuario.despacho_id)
    if proyecto_id:
        q = q.where(Auditoria.proyecto_id == proyecto_id)
    return (await db.execute(q.order_by(Auditoria.creado_en.desc()).limit(min(limite, 1000)))).scalars().all()
