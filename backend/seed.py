"""Datos de demostración del servidor central (todos los nombres son ficticios).

    python -m app.cli seed

Crea un juzgado con una titular y un proyectista, dos firmantes con diseños distintos, los
machotes base y tres proyectos en distintos estados.
"""

import json
from datetime import date, timedelta

from sqlalchemy import text

from app.db import SessionLocal
from app.models import Despacho, Estado, Firmante, Genero, Machote, Proyecto, Rol, Usuario
from app.redaccion import generar
from app.redaccion.base import PARCIALES
from app.redaccion.diseno import PREDETERMINADOS
from app.routers.machotes import sembrar
from app.security import hashear

CONTRASENA_DEMO = "Demo-Redactor-2026"
TABLAS = [
    "comentario",
    "borrador",
    "proyecto",
    "machote",
    "parciales",
    "firmante",
    "auditoria",
    "sesion",
    "usuario",
    "despacho",
]


def respuestas_ejemplo(clave: str, hoy: date) -> dict:
    comun = {
        "causa": "1067/2026",
        "fecha_acuerdo": hoy.isoformat(),
        "fecha_recepcion": (hoy - timedelta(days=1)).isoformat(),
        "hora_recepcion": "10:34",
        "iniciales": "ejr",
        "mp": [{"nombre": "Isabel Morales Cano", "genero": "f", "correo": "imorales@ejemplo.gob.mx"}],
        "imputados": [
            {
                "nombre": "Ramiro Ortiz Barrón",
                "genero": "m",
                "domicilio": "calle Ficticia número 100, colonia Centro",
                "telefono": "614-000-0000",
            }
        ],
    }
    if clave == "designacion_defensor":
        return {
            **comun,
            "oficio": "CDP/0260/11/2026",
            "coordinador": [{"nombre": "Laura Méndez Ríos", "genero": "f"}],
            "defensor": [{"nombre": "Mariana López Fierro", "genero": "f", "correo": "mlopez@ejemplo.gob.mx"}],
            "delito": "fraude",
            "audiencia_pendiente": True,
            "audiencia_tipo": "control judicial",
            "audiencia_fecha": (hoy + timedelta(days=20)).isoformat(),
            "audiencia_hora": "11:00",
        }
    if clave == "sobreseimiento":
        return {
            **comun,
            "causa": "88/2014",
            "defensor": [{"nombre": "Héctor Salas Vega", "genero": "m", "correo": "hsalas@ejemplo.gob.mx"}],
            "delito": "robo",
            "fecha_hechos": "2013-05-02",
            "fecha_orden": "2014-03-10",
            "pena_min_meses": 6,
            "pena_max_meses": 48,
            "fecha_interrupcion": "2014-03-10",
            "actuacion_interrupcion": "la orden de aprehensión",
        }
    return {
        **comun,
        "causa": "2833/2026",
        "oficio": "UIDIF/4521/2026",
        "nuc": "08-2026-00012345",
        "delito": "lesiones",
        "fecha_hechos": (hoy - timedelta(days=30)).isoformat(),
        "descripcion_hechos": "un choque entre dos vehículos",
        "victimas": [{"nombre": "Ana Ruiz Mena", "genero": "f", "domicilio": "avenida Inventada 200"}],
    }


async def main() -> None:
    hoy = date.today()
    async with SessionLocal() as db:
        await db.execute(text("ALTER TABLE auditoria DISABLE TRIGGER USER"))
        await db.execute(text(f"TRUNCATE {', '.join(TABLAS)} CASCADE"))
        await db.execute(text("ALTER TABLE auditoria ENABLE TRIGGER USER"))
        d = Despacho(
            nombre="Juzgado de Control de Ejemplo",
            ciudad="CHIHUAHUA, CHIHUAHUA",
            domicilio="calle Ejemplo número 1, Centro",
        )
        db.add(d)
        await db.flush()
        h = hashear(CONTRASENA_DEMO)
        titular = Usuario(
            despacho_id=d.id,
            nombre_completo="Lic. Elena Juárez Ramos",
            correo="titular@demo.p17.mx",
            contrasena_hash=h,
            rol=Rol.titular,
            iniciales="ejr",
        )
        proy = Usuario(
            despacho_id=d.id,
            nombre_completo="Pablo Ibarra Núñez",
            correo="proyectista@demo.p17.mx",
            contrasena_hash=h,
            rol=Rol.proyectista,
            iniciales="pin",
        )
        jueza = Firmante(
            despacho_id=d.id,
            nombre="Lizbeth Chávez Jurado",
            genero=Genero.f,
            cargo="Jueza de Control del Sistema Penal Acusatorio del Distrito Judicial Morelos",
            diseno=PREDETERMINADOS["juzgado"].model_dump(),
        )
        juez = Firmante(
            despacho_id=d.id,
            nombre="Arturo Medina Solís",
            genero=Genero.m,
            cargo="Juez de Control del Sistema Penal Acusatorio del Distrito Judicial Morelos",
            diseno=PREDETERMINADOS["clasico"].model_dump(),
        )
        db.add_all([titular, proy, jueza, juez])
        await db.flush()
        await sembrar(db, d.id)
        from sqlalchemy import select

        machotes = {
            m.clave: m for m in (await db.execute(select(Machote).where(Machote.despacho_id == d.id))).scalars()
        }
        from app.models import Borrador

        for clave, estado, firmante in (
            ("designacion_defensor", Estado.en_revision, jueza),
            ("sobreseimiento", Estado.borrador, juez),
            ("remision_ija", Estado.aprobado, jueza),
        ):
            m = machotes[clave]
            r = respuestas_ejemplo(clave, hoy)
            bs = generar.generar(
                {"nombre": m.nombre, "preguntas": m.preguntas, "variantes": m.variantes},
                PARCIALES,
                r,
                {"nombre": firmante.nombre, "genero": firmante.genero.value, "cargo": firmante.cargo},
                {"ciudad": d.ciudad, "domicilio_tribunal": d.domicilio},
            )
            p = Proyecto(
                despacho_id=d.id,
                machote_id=m.id,
                firmante_id=firmante.id,
                causa=r["causa"],
                titulo=f"{m.nombre} — {r['imputados'][0]['nombre']}",
                respuestas=json.dumps(r, ensure_ascii=False),
                estado=estado,
                creado_por_id=proy.id,
                variante_elegida=bs[0]["variante"] if estado != Estado.borrador else None,
            )
            if estado == Estado.aprobado:
                p.texto_final, p.aprobado_por_id = bs[0]["texto"], titular.id
            db.add(p)
            await db.flush()
            for b in bs:
                db.add(Borrador(proyecto_id=p.id, variante=b["variante"], texto=b["texto"], autor_id=proy.id))
        await db.commit()
    print(f"Listo. Entra con titular@demo.p17.mx o proyectista@demo.p17.mx / {CONTRASENA_DEMO}")
