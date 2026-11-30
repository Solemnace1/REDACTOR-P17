"""Genera ../data/paridad.json: entradas y salidas del motor en Python. Las pruebas del programa
(app/src/motor/paridad.test.ts) exigen que la copia en TypeScript dé exactamente lo mismo.

    python -m herramientas.paridad
"""

import json
from datetime import date
from pathlib import Path

from app.redaccion import base, comparar, extraccion, generar, letras, revision

DESTINO = Path(__file__).resolve().parents[2] / "data" / "paridad.json"
HOY = "2026-11-20"

JUEZA = {
    "nombre": "Lizbeth Chávez Jurado",
    "genero": "f",
    "cargo": "Jueza de Control del Sistema Penal Acusatorio del Distrito Judicial Morelos",
}
JUEZ = {
    "nombre": "Arturo Medina Solís",
    "genero": "m",
    "cargo": "Juez de Control del Sistema Penal Acusatorio del Distrito Judicial Morelos",
}
JUZGADO = {"ciudad": "CHIHUAHUA, CHIHUAHUA", "domicilio_tribunal": "calle Ejemplo número 1, Centro"}

PERSONAS = {
    "una_m": [{"nombre": "Juan Pérez Soto", "genero": "m", "domicilio": "calle Uno 1", "telefono": "614-111-1111"}],
    "una_f": [{"nombre": " Zulema Ortiz Barrón ", "genero": "f", "telefono": "614-000-0000"}],
    "dos_f": [
        {"nombre": "Zulema Ortiz Barrón", "genero": "f", "domicilio": "calle Uno 1"},
        {"nombre": "Carmen Ruiz Saldaña", "genero": "f"},
    ],
    "tres_mixto": [
        {"nombre": "Ana Paz", "genero": "f"},
        {"nombre": "Luis Mar", "genero": "m", "domicilio": "calle 3"},
        {"nombre": "Eva Sol", "genero": "f", "domicilio": "calle 4", "telefono": "614"},
    ],
    "vacio": [],
}


def respuestas(variante: str, gente: str, fecha_acuerdo: str = HOY) -> dict:
    r = {
        "causa": "1067/2026",
        "fecha_acuerdo": fecha_acuerdo,
        "numero_acuerdo": "3" if variante == "num" else "",
        "iniciales": "EJR",
        "fecha_recepcion": "2026-11-19",
        "hora_recepcion": "13:05",
        "oficio": "CDP/0260/11/2026",
        "nuc": "08-2026-00012345",
        "coordinador": [{"nombre": "Laura Méndez Ríos", "genero": "f"}],
        "defensor": [{"nombre": "Mariana López Fierro", "genero": "f", "correo": "mlopez@ejemplo.gob.mx"}],
        "defensor_revocado": [{"nombre": "Pedro Gil Mata", "genero": "m", "correo": "pgil@ejemplo.mx"}],
        "defensor_renuncia": [{"nombre": "Pedro Gil Mata", "genero": "m"}],
        "firmante_oficio": [{"nombre": "Rosa Luna Paz", "genero": "f"}],
        "imputados": PERSONAS[gente],
        "victimas": PERSONAS["una_f"] if gente != "vacio" else [],
        "mp": [{"nombre": "Isabel Morales Cano", "genero": "f", "correo": "mp@ejemplo.gob.mx"}],
        "asesor": [{"nombre": "Raúl Díaz", "genero": "m", "telefono": "614-2"}],
        "delito": "robo agravado",
        "articulo_pena": "212, fracción II",
        "articulo_delito": "236, fracción II",
        "victima_nombre": "Ana Ruiz Mena",
        "fecha_hechos": "2013-05-02",
        "hora_hechos": "21:00",
        "lugar_hechos": "la avenida Uno",
        "descripcion_hechos": "un choque entre dos vehículos",
        "modalidad": "dolosa" if variante == "alt" else "imprudencial",
        "fecha_orden": "2014-03-10",
        "fecha_sustraccion": "2014-04-01",
        "pena_min_meses": "6",
        "pena_max_meses": 48,
        "fecha_interrupcion": "2014-03-10",
        "plazo_vencido": variante != "alt",
        "fecha_proveido_plazo": "2026-11-01",
        "audiencia_pendiente": variante == "alt",
        "fojas": "6",
        "copias_traslado": "3" if variante == "alt" else "",
        "tiene_defensor": variante != "alt",
        "pedir_defensor": variante == "alt",
        "victima_sociedad": variante == "alt",
        "facilitador": [{"nombre": "Ana Paz", "genero": "f"}],
        "motivo_conclusion": "inasistencia" if variante == "alt" else "voluntad",
        "promovente": [{"nombre": "Rosa Luna Paz", "genero": "f", "correo": "rl@ejemplo.mx"}],
        "caracter": "Asesor Jurídico",
        "audiencia_celebrada": "2026-06-03",
        "tipo_copia": "certificada" if variante == "alt" else "simple",
        "entrega": "correo" if variante == "alt" else "dispositivo",
        "autorizado": "Luis Mar" if variante == "alt" else "",
        "cumplio": variante == "alt",
        "detalle_incumplimiento": "Acudió a firmar dos veces.",
        "fecha_vencimiento": "2026-11-23",
        "solicitud": "se señale audiencia",
        "que_aclarar": "precise la causa.",
        "determinacion": "el no ejercicio de la acción penal",
        "fecha_determinacion": "2026-10-01",
        "fecha_notificacion_victima": "2026-10-02",
        "audiencia_tipo": "control judicial",
        "audiencia_fecha": "2026-12-01",
        "audiencia_hora": "11:30",
        "motivo": "ninguno" if variante == "alt" else "economico",
        "plazo_dias": "3",
        "vigentes": variante == "alt",
        "fecha_resolucion": "2026-10-01",
        "resolucion": "el sobreseimiento total",
    }
    if variante == "faltan":
        for k in ("oficio", "delito", "mp", "fecha_hechos", "pena_max_meses"):
            r.pop(k)
    return r


def casos_generar() -> list[dict]:
    casos = []
    for m in base.MACHOTES:
        mc = base.con_comunes(m)
        for variante, gente, firmante, escrito in (
            ("base", "una_m", JUEZ, None),
            ("alt", "dos_f", JUEZA, "la imputada ZULEMA ORTIZ BARRERA"),
            ("num", "tres_mixto", JUEZA, None),
            ("faltan", "una_f", None, None),
            ("base", "vacio", JUEZ, "nada"),
        ):
            r = respuestas(variante, gente)
            casos.append(
                {
                    "machote": mc["clave"],
                    "respuestas": r,
                    "firmante": firmante,
                    "juzgado": JUZGADO,
                    "escrito": escrito,
                    "salida": generar.generar(mc, base.PARCIALES, r, firmante, JUZGADO, escrito),
                }
            )
    # Fecha del acuerdo anterior a la recepción, y sin prescribir
    mc = base.con_comunes(base.MACHOTES[1])
    r = {**respuestas("base", "una_m", "2026-11-01"), "fecha_interrupcion": "2025-01-01"}
    casos.append(
        {
            "machote": mc["clave"],
            "respuestas": r,
            "firmante": JUEZA,
            "juzgado": JUZGADO,
            "escrito": None,
            "salida": generar.generar(mc, base.PARCIALES, r, JUEZA, JUZGADO),
        }
    )
    return casos


TEXTOS_REVISION = [
    (
        "Así lo acordó el Juez. Se cita al imputado. artículos 17, 121 y 999 del Código Nacional de Procedimientos Penales.",
        {"firmante_genero": "f", "imputados_n": 2},
    ),
    (
        "El C. JUAN y PEDRO. proceso penal y causa penal. la la causa. Está está bien. [CORREO MAL] [x@y] [ok@ejemplo.mx]",
        {"imputados_n": 2},
    ),
    (
        "artículo 20, apartado B, fracción VIII, de la Constitución Política de los Estados Unidos Mexicanos; artículo 0 del Código Penal del Estado.",
        {},
    ),
    (
        "**____.- RUBRO:** texto ____ con hueco. Firma la Jueza.",
        {"juez": "Juez", "fecha_acuerdo": "2026-01-01", "audiencia_fecha": "2025-12-31"},
    ),
    (
        "las imputadas comparecen. el licenciado Lic. Pérez.",
        {"imputados_n": 1, "victimas_n": 2, "fecha_hechos": "2026-02-02", "fecha_recepcion": "2026-01-01"},
    ),
]

ESCRITOS = [
    "Lic. Mariana López Fierro, defensora del imputado JUAN PÉREZ SOTO, en la causa penal número 2833/2026, por el delito de robo agravado, "
    "en perjuicio de Ana Ruiz Mena, pido el sobreseimiento por prescripción. Oficio CDP/12/2026. NUC 0820260001234. Chihuahua, 12 de "
    "noviembre de 2026; mlopez@ejemplo.gob.mx 3/2/2026",
    "OFICIO No. UIDIF-4521/2026. Se solicita audiencia inicial para formular imputación al imputado C. Ramiro Ortiz Barrón por el ilícito "
    "de lesiones, cometido en perjuicio de la víctima C. ANA MARÍA RUIZ. NUC: 08-2026-00012345. Causa 15/2026. Fecha 1 de Septiembre del 2026.",
    "La Coordinadora informa que la defensora pública Laura Pérez asumirá la defensa. Designación de defensor.",
    "Por recibido el escrito de acusación del Ministerio Público; se solicita audiencia intermedia. Causa penal 1304/2026, delito de robo agravado.",
    "El asesor jurídico informa que su correo dejó de funcionar y señala como nuevo correo el diverso nuevo@ejemplo.mx",
    "Solicita copia simple del registro audiovisual de la audiencia intermedia.",
    "nada útil",
]

PARES = [
    ("se tiene por recibido el oficio", "se tiene por recibido el escrito"),
    ("uno dos tres cuatro cinco", "cero uno tres cuatro seis cinco"),
    ("a a a b b", "b a b a a"),
    ("", "texto nuevo"),
    ("Téngase  por\nrecibido", "Se tiene por\nrecibido hoy"),
]


def main() -> None:
    datos = {
        "nota": "Generado por backend/herramientas/paridad.py. No editar a mano.",
        "numeros": {
            str(n): [letras.numero(n), letras.numero(n, apocope=True)]
            for n in [
                0,
                1,
                15,
                21,
                29,
                30,
                31,
                99,
                100,
                101,
                121,
                200,
                999,
                1000,
                1001,
                1021,
                2026,
                21000,
                100000,
                999999,
                1000000,
                1000021,
                2500000,
                21000000,
            ]
        },
        "fechas": {
            f: letras.fecha(date.fromisoformat(f))
            for f in ["2026-09-01", "2026-09-29", "2000-12-31", "2026-02-21", "1999-01-11"]
        },
        "horas": {f"{h}:{m}": letras.hora(h, m) for h in (0, 1, 12, 13, 21, 23) for m in (0, 1, 5, 21, 59)},
        "duraciones": {str(n): letras.duracion(n) for n in (0, 1, 6, 12, 13, 24, 27, 54, 252)},
        "parciales": base.PARCIALES,
        "machotes": [base.con_comunes(m) for m in base.MACHOTES],
        "hoy": HOY,
        "generar": casos_generar(),
        "revision": [{"texto": t, "ctx": c, "salida": revision.revisar(t, c)} for t, c in TEXTOS_REVISION],
        "extraccion": [{"texto": t, "salida": extraccion.extraer(t)} for t in ESCRITOS],
        "comparar": [
            {
                "a": a,
                "b": b,
                "salida": comparar.diferencias(a, b),
                "resumen": comparar.resumen(comparar.diferencias(a, b)),
            }
            for a, b in PARES
        ],
    }
    DESTINO.write_text(json.dumps(datos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(datos['generar'])} casos de generación → {DESTINO}")


if __name__ == "__main__":
    main()
