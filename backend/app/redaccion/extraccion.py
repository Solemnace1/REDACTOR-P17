"""Lee el escrito u oficio pegado y propone respuestas para el cuestionario. Nunca sobreescribe lo
que el usuario ya llenó: solo sugiere. Copia en frontend/src/motor/extraccion.ts."""

import re
import unicodedata

MESES = {
    m: i + 1
    for i, m in enumerate(
        "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
    )
}


def _sin_acentos(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


def _fechas(t: str) -> list[str]:
    salida = []
    for d, m, a in re.findall(r"\b(\d{1,2}) de (\w+) (?:de|del) (\d{4})\b", t, re.I):
        mes = MESES.get(_sin_acentos(m.lower()))
        if mes and 1 <= int(d) <= 31:
            salida.append(f"{a}-{mes:02d}-{int(d):02d}")
    for d, m, a in re.findall(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", t):
        if 1 <= int(m) <= 12 and 1 <= int(d) <= 31:
            salida.append(f"{a}-{int(m):02d}-{int(d):02d}")
    return salida


NOMBRE = r"([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?: (?:de la |del |de )?[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+){1,4}|[A-ZÁÉÍÓÚÑ]{2,}(?: (?:DE LA |DEL |DE )?[A-ZÁÉÍÓÚÑ]{2,}){1,4})"

TIPOS = [
    ("sobreseimiento", r"sobresei|prescripci[oó]n"),
    ("remision_ija", r"formular imputaci[oó]n|audiencia inicial|justicia alternativa"),
    (
        "designacion_defensor",
        r"designa(?:ci[oó]n|do|da)? .{0,40}defens|defensor(?:a)? p[uú]blic[oa] .{0,60}(?:llevar[aá]|asum)",
    ),
    ("revocacion_defensor", r"revoc"),
    ("renuncia_defensa", r"renunci"),
    ("contestacion_ispj", r"servicios previos|medidas cautelares .{0,40}vigent|supervisi[oó]n"),
    ("formulacion_acusacion", r"escrito de acusaci[oó]n|formula(?:r)? acusaci[oó]n|audiencia intermedia"),
    ("audiencia_inicial_ija", r"concluir el asunto|falta de disposici[oó]n|sin que pudieran arribar"),
    ("sobreseimiento_mp", r"no ejercicio|art[ií]culo 258|no fue impugnad"),
    ("copia_registros", r"registro audiovisual|audio y video|copia (?:simple|certificada)"),
    ("cambio_correo", r"(?:nuevo|diverso) correo|correo .{0,60}(?:dej[oó] de|sustitu)"),
    ("revision_suspension", r"suspensi[oó]n condicional|informe final|incumpli"),
]


def extraer(texto: str) -> dict:
    t = re.sub(r"[ \t]+", " ", texto)
    r: dict = {}
    if m := re.search(r"causa(?: penal)?(?: n[uú]mero| No\.?)?:? ?(\d{1,5}/\d{4})", t, re.I):
        r["causa"] = m.group(1)
    if m := re.search(r"\b(?:NUC|n[uú]mero [uú]nico de caso)[:\s]*(?:n[uú]mero\s*)?([0-9]{6,}[-/0-9]*)", t, re.I):
        r["nuc"] = m.group(1)
    if m := re.search(r"oficio(?: n[uú]mero| No\.?)?:? ?([A-Z0-9][A-Z0-9/\-.]{4,})", t, re.I):
        r["oficio"] = m.group(1).rstrip(".")
    fechas = _fechas(t)
    if fechas:
        r["fecha_documento"] = fechas[0]
    if m := re.search(
        r"(?:delito|il[ií]cito) de ([A-ZÁÉÍÓÚÑa-záéíóúñ ]{4,60}?)(?:,| previsto| cometido| en perjuicio|\.)", t, re.I
    ):
        r["delito"] = m.group(1).strip().lower()
    if m := re.search(r"(?:imputad[oa]s?|acusad[oa]s?)(?: C{1,2}\.)? " + NOMBRE, t):
        r["imputados"] = [{"nombre": m.group(1).title() if m.group(1).isupper() else m.group(1)}]
    if m := re.search(r"en perjuicio de(?: la v[ií]ctima)?(?: C\.)? " + NOMBRE, t):
        r["victima_nombre"] = m.group(1).title() if m.group(1).isupper() else m.group(1)
    if m := re.search(r"(?:Lic(?:enciad[oa])?\.?|Licda\.) " + NOMBRE, t):
        r["promovente"] = m.group(1).title() if m.group(1).isupper() else m.group(1)
    correos = sorted(set(re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", t)))
    if correos:
        r["correos"] = correos
    puntos = {k: len(re.findall(p, t, re.I)) for k, p in TIPOS}
    mejor = max(puntos, key=puntos.get)
    if puntos[mejor]:
        r["tipo_sugerido"] = mejor
    return r
