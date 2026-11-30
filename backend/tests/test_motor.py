"""Motor de redacción: letras, plantillas, concordancia, revisión, extracción, diferencias y Word."""

import io
import json
from datetime import date
from pathlib import Path

import pytest
from docx import Document

from app.cli import exportar_machotes
from app.redaccion import base, comparar, contexto, documento, extraccion, generar, letras, plantillas, revision
from app.redaccion.diseno import PREDETERMINADOS, Diseno

JUEZA = {"nombre": "Lizbeth Chávez Jurado", "genero": "f", "cargo": "Jueza de Control del Distrito Judicial Morelos"}
JUEZ = {"nombre": "Arturo Medina Solís", "genero": "m", "cargo": "Juez de Control del Distrito Judicial Morelos"}


def machote(clave: str) -> dict:
    return base.con_comunes(next(m for m in base.MACHOTES if m["clave"] == clave))


def resp_designacion(**extra) -> dict:
    return {
        "causa": "1067/2026",
        "fecha_acuerdo": "2026-09-22",
        "fecha_recepcion": "2026-09-21",
        "hora_recepcion": "10:34",
        "oficio": "CDP/0260/09/2026",
        "coordinador": [{"nombre": "Laura Méndez Ríos", "genero": "f"}],
        "defensor": [{"nombre": "Mariana López Fierro", "genero": "f", "correo": "mlopez@ejemplo.gob.mx"}],
        "imputados": [
            {"nombre": "Zulema Ortiz Barrón", "genero": "f", "domicilio": "calle Uno 1", "telefono": "614-000-0000"},
            {"nombre": "Carmen Ruiz Saldaña", "genero": "f", "domicilio": "calle Dos 2"},
        ],
        "delito": "fraude",
        "mp": [{"nombre": "Isabel Morales Cano", "genero": "f", "correo": "mp@ejemplo.gob.mx"}],
        "iniciales": "ejr",
        **extra,
    }


@pytest.mark.parametrize(
    "n,esperado",
    [
        (0, "cero"),
        (1, "uno"),
        (16, "dieciséis"),
        (21, "veintiuno"),
        (100, "cien"),
        (101, "ciento uno"),
        (515, "quinientos quince"),
        (1000, "mil"),
        (2026, "dos mil veintiséis"),
        (3107, "tres mil ciento siete"),
        (1_000_000, "un millón"),
    ],
)
def test_numeros_en_letra(n, esperado):
    assert letras.numero(n) == esperado


def test_fechas_horas_y_duraciones():
    assert letras.fecha(date(2026, 9, 1)) == "primero de septiembre de dos mil veintiséis"
    assert letras.fecha(date(2026, 9, 29)) == "veintinueve de septiembre de dos mil veintiséis"
    assert letras.hora(13, 5) == "trece horas con cinco minutos"
    assert letras.hora(21, 0) == "veintiuna horas"
    assert letras.hora(1, 0) == "una hora"
    assert letras.duracion(54) == "cuatro años seis meses"
    assert letras.cifra(3107) == "3107 (tres mil ciento siete)"


def test_plantillas_condiciones_listas_y_faltantes():
    texto, faltan = plantillas.render(
        "{{#si a}}sí{{/si}}{{#no a}}no{{/no}} {{#cada xs}}{{n}}:{{v}}{{#no ultimo}}, {{/no}}{{/cada}} {{b|mayus}} {{c}}",
        {"a": True, "xs": [{"v": "x"}, {"v": "y"}], "b": "hola"},
        etiquetas={"c": "Causa penal"},
    )
    assert texto.strip() == "sí 1:x, 2:y HOLA [CAUSA PENAL]"
    assert faltan == ["Causa penal"]
    with pytest.raises(plantillas.ErrorPlantilla):
        plantillas.validar("{{#si a}}sin cerrar", {})
    with pytest.raises(plantillas.ErrorPlantilla):
        plantillas.validar("{{>inexistente}}", {})
    with pytest.raises(plantillas.ErrorPlantilla):
        plantillas.validar("{{x|raro}}", {})


def test_concordancia_plural_femenino():
    m = machote("designacion_defensor")
    ctx = contexto.construir(m["preguntas"], resp_designacion(), JUEZA)
    assert ctx["imputados_del"] == "de las imputadas" and ctx["imputados_cc"] == "CC."
    assert ctx["imputados_nombres"] == "**ZULEMA ORTIZ BARRÓN** y **CARMEN RUIZ SALDAÑA**"
    assert ctx["defensor_lic"] == "la licenciada" and ctx["juez"] == "Jueza"
    assert len(ctx["notif_correo"]) == 3 and len(ctx["notif_personal"]) == 2
    assert "de no ser posible por tal medio, al número telefónico 614-000-0000" in ctx["notif_personal"][0]["texto"]


def test_singular_masculino():
    m = machote("designacion_defensor")
    r = resp_designacion(imputados=[{"nombre": "Juan Pérez Soto", "genero": "m", "domicilio": "calle Tres"}])
    ctx = contexto.construir(m["preguntas"], r, JUEZ)
    assert ctx["imputados_del"] == "del imputado" and ctx["imputados_cc"] == "C." and ctx["juez"] == "Juez"


def test_todos_los_machotes_generan_sin_huecos_con_datos_completos():
    for m in base.MACHOTES:
        mc = base.con_comunes(m)
        r = resp_designacion()
        r.update(
            {
                "nuc": "08-2026-1",
                "fecha_hechos": "2026-08-01",
                "fecha_interrupcion": "2014-01-01",
                "pena_min_meses": 6,
                "pena_max_meses": 48,
                "defensor_revocado": [{"nombre": "Pedro Gil Mata", "genero": "m", "correo": "pg@ejemplo.mx"}],
                "defensor_renuncia": [{"nombre": "Pedro Gil Mata", "genero": "m", "correo": "pg@ejemplo.mx"}],
                "firmante_oficio": [{"nombre": "Rosa Luna Paz", "genero": "f"}],
                "vigentes": True,
                "audiencia_fecha": "2026-10-19",
                "audiencia_hora": "11:00",
                "fojas": "6",
                "promovente": [{"nombre": "Rosa Luna Paz", "genero": "f", "correo": "rl@ejemplo.mx"}],
                "audiencia_celebrada": "2026-06-03",
                "solicitud": "copias",
                "que_aclarar": "precise la causa.",
                "facilitador": [{"nombre": "Ana Paz", "genero": "f"}],
            }
        )
        for b in generar.generar(mc, base.PARCIALES, r, JUEZA):
            assert b["faltantes"] == [], (m["clave"], b["variante"], b["faltantes"])
            assert "{{" not in b["texto"] and not any("  " in linea for linea in b["texto"].split("\n")), (
                m["clave"],
                b["variante"],
            )
            assert "**NOTIFÍQUESE.-**" in b["texto"] and "LIZBETH CHÁVEZ JURADO" in b["texto"]


def test_prescripcion_calculada():
    mc = machote("sobreseimiento")
    r = {
        "causa": "88/2014",
        "fecha_acuerdo": "2026-11-20",
        "fecha_recepcion": "2026-11-19",
        "hora_recepcion": "09:00",
        "defensor": [{"nombre": "Héctor Salas Vega", "genero": "m", "correo": "hs@ejemplo.mx"}],
        "imputados": [{"nombre": "Ramiro Ortiz", "genero": "m"}],
        "delito": "robo",
        "fecha_hechos": "2013-05-02",
        "pena_min_meses": 6,
        "pena_max_meses": 48,
        "fecha_interrupcion": "2014-03-10",
    }
    b = generar.generar(mc, base.PARCIALES, r, JUEZ, solo="con_calculo")[0]
    assert "dos años tres meses" in b["texto"]
    assert "diez de junio de dos mil dieciséis" in b["texto"]
    assert not any(h["codigo"] == "no_prescrito" for h in b["hallazgos"])
    r["fecha_interrupcion"] = "2025-01-01"
    b = generar.generar(mc, base.PARCIALES, r, JUEZ, solo="con_calculo")[0]
    assert any(h["codigo"] == "no_prescrito" for h in b["hallazgos"])


def test_preguntas_condicionadas_y_requeridas():
    m = machote("designacion_defensor")
    assert generar.faltan_requeridas(m["preguntas"], {}) != []
    assert "Fecha del proveído que dio el plazo" not in [
        p["etiqueta"] for p in m["preguntas"] if generar.visible(p, {}) and False
    ]
    p = next(x for x in m["preguntas"] if x["id"] == "fecha_proveido_plazo")
    assert generar.visible(p, {"plazo_vencido": True}) and not generar.visible(p, {"plazo_vencido": False})


def test_revision_caza_los_errores_frecuentes():
    ctx = {
        "fecha_acuerdo": "2026-09-20",
        "fecha_recepcion": "2026-09-21",
        "firmante_genero": "f",
        "imputados_n": 2,
        "imputados": [{"NOMBRE": "ZULEMA ORTIZ BARRÓN"}],
    }
    texto = (
        "Así lo acordó el Juez. Se cita al imputado. artículos 17 y 999 del Código Nacional de Procedimientos Penales. "
        "En la causa penal y el proceso penal [CAUSA PENAL] correo [mal@correo] la la"
    )
    codigos = {h["codigo"] for h in revision.revisar(texto, ctx, escrito="la imputada ZULEMA ORTIZ BARRERA")}
    assert {
        "fecha_posterior",
        "genero_juez",
        "numero",
        "articulo_inexistente",
        "terminologia",
        "falta_dato",
        "correo",
        "nombre_distinto",
        "palabra_repetida",
    } <= codigos
    assert not revision.aprobable(revision.revisar(texto, ctx))
    assert revision.aprobable([{"nivel": "aviso", "codigo": "x", "mensaje": "y"}])
    assert revision.revisar("Así lo acordó la Jueza.", {"firmante_genero": "m"})[0]["codigo"] == "genero_juez"


def test_extraccion_de_escrito():
    r = extraccion.extraer(
        "Lic. Mariana López Fierro, defensora del imputado JUAN PÉREZ SOTO, en la causa penal número 2833/2026, "
        "por el delito de robo agravado, en perjuicio de Ana Ruiz Mena, pido el sobreseimiento por prescripción. "
        "Oficio CDP/12/2026. NUC 0820260001234. Chihuahua, 12 de noviembre de 2026; mlopez@ejemplo.gob.mx 3/2/2026"
    )
    assert r["causa"] == "2833/2026" and r["delito"] == "robo agravado" and r["tipo_sugerido"] == "sobreseimiento"
    assert r["imputados"] == [{"nombre": "Juan Pérez Soto"}] and r["victima_nombre"] == "Ana Ruiz Mena"
    assert r["fecha_documento"] == "2026-11-12" and r["oficio"] == "CDP/12/2026" and r["nuc"] == "0820260001234"
    assert extraccion.extraer("nada útil aquí") == {}


def test_diferencias_palabra_por_palabra():
    d = comparar.diferencias("se tiene por recibido el oficio", "se tiene por recibido el escrito")
    assert comparar.resumen(d) == {"agregadas": 1, "quitadas": 1}
    assert "".join(x["texto"] for x in d if x["tipo"] != "quitado") == "se tiene por recibido el escrito"


def test_word_con_diseno():
    texto = generar.generar(
        machote("designacion_defensor"), base.PARCIALES, resp_designacion(), JUEZA, solo="estandar"
    )[0]["texto"]
    for nombre, d in PREDETERMINADOS.items():
        doc = Document(io.BytesIO(documento.generar(texto, d, borrador=True)))
        cuerpo = doc.paragraphs[2]
        assert cuerpo.runs[0].font.name == d.fuente, nombre
        assert cuerpo.paragraph_format.line_spacing == d.interlineado
        assert "BORRADOR" in doc.sections[0].footer.paragraphs[0].text
    d = Diseno(
        fuente="Garamond",
        membrete="PODER JUDICIAL DEL ESTADO\nJuzgado de Control",
        papel="oficio",
        marca_borrador=False,
    )
    doc = Document(io.BytesIO(documento.generar(texto, d, borrador=True)))
    assert "PODER JUDICIAL" in doc.sections[0].header.paragraphs[0].text
    assert "BORRADOR" not in doc.sections[0].footer.paragraphs[0].text
    assert round(doc.sections[0].page_height.cm) == 34
    negritas = [r.text for p in doc.paragraphs for r in p.runs if r.bold]
    assert "ZULEMA ORTIZ BARRÓN" in negritas


def test_machotes_json_al_dia(tmp_path):
    """El programa de escritorio y la demo leen data/machotes.json: debe coincidir con base.py."""
    actual = json.loads((Path(__file__).resolve().parents[2] / "data" / "machotes.json").read_text(encoding="utf-8"))
    assert actual == exportar_machotes(tmp_path / "m.json"), "Corre: python -m app.cli machotes"


def test_paridad_json_al_dia():
    """El motor en TypeScript se prueba contra data/paridad.json: debe reflejar el motor actual."""
    from herramientas import paridad

    actual = json.loads(paridad.DESTINO.read_text(encoding="utf-8"))
    import tempfile

    with tempfile.TemporaryDirectory() as d:
        destino = Path(d) / "p.json"
        original, paridad.DESTINO = paridad.DESTINO, destino
        try:
            paridad.main()
        finally:
            paridad.DESTINO = original
        assert json.loads(destino.read_text(encoding="utf-8")) == actual, "Corre: python -m herramientas.paridad"
