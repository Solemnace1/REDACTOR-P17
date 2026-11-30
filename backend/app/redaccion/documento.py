"""Acuerdo en Word (.docx) con el diseño elegido (ver diseno.py)."""

import io
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from app.redaccion.diseno import Diseno

INLINE = re.compile(r"(\*\*.+?\*\*|__.+?__|\[[^\]\s]+@[^\]\s]+\])", re.S)


def _runs(p, texto: str, d: Diseno, base_negrita: bool = False, cursiva: bool = False, tamano: float | None = None):
    for pieza in INLINE.split(texto):
        if not pieza:
            continue
        neg, cur, color = base_negrita, cursiva, None
        if pieza.startswith("**") and pieza.endswith("**") and len(pieza) > 4:
            _runs(p, pieza[2:-2], d, True, cursiva, tamano)
            continue
        if pieza.startswith("__") and pieza.endswith("__") and len(pieza) > 4:
            _runs(p, pieza[2:-2], d, base_negrita, True, tamano)
            continue
        if pieza.startswith("[") and "@" in pieza and d.correos_color:
            color = RGBColor.from_string(d.correos_color.upper())
        r = p.add_run(pieza)
        r.bold, r.italic = neg, cur
        r.font.name = d.fuente
        r._element.rPr.rFonts.set(qn("w:eastAsia"), d.fuente)
        r.font.size = Pt(tamano or d.tamano)
        if color:
            r.font.color.rgb = color


def _campo_pagina(p, d: Diseno):
    for tipo, texto in (("begin", None), ("instr", " PAGE "), ("end", None)):
        r = p.add_run()
        r.font.size, r.font.name = Pt(8), d.fuente
        if tipo == "instr":
            e = OxmlElement("w:instrText")
            e.set(qn("xml:space"), "preserve")
            e.text = texto
        else:
            e = OxmlElement("w:fldChar")
            e.set(qn("w:fldCharType"), tipo)
        r._element.append(e)


def generar(texto: str, d: Diseno, borrador: bool = False, titulo: str = "Acuerdo") -> bytes:
    doc = Document()
    doc.core_properties.title = titulo
    s = doc.sections[0]
    s.page_width = Cm(21.59)
    s.page_height = Cm(34.0 if d.papel == "oficio" else 27.94)
    s.top_margin, s.bottom_margin = Cm(d.margenes.sup), Cm(d.margenes.inf)
    s.left_margin, s.right_margin = Cm(d.margenes.izq), Cm(d.margenes.der)
    estilo = doc.styles["Normal"]
    estilo.font.name, estilo.font.size = d.fuente, Pt(d.tamano)
    estilo.element.rPr.rFonts.set(qn("w:eastAsia"), d.fuente)

    if d.membrete:
        for linea in d.membrete.strip().split("\n"):
            hp = s.header.add_paragraph() if s.header.paragraphs[0].text else s.header.paragraphs[0]
            hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _runs(hp, linea.strip(), d, True, tamano=max(8, d.tamano - 2))
    pie = s.footer.paragraphs[0]
    pie.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    if borrador and d.marca_borrador:
        r = pie.add_run("BORRADOR — sin aprobar     ")
        r.font.size, r.font.name, r.bold = Pt(8), d.fuente, True
        r.font.color.rgb = RGBColor(0xB4, 0x23, 0x18)
    if d.numerar_paginas:
        r = pie.add_run("Página ")
        r.font.size, r.font.name = Pt(8), d.fuente
        _campo_pagina(pie, d)

    parrafos = [x.strip() for x in texto.strip().split("\n\n") if x.strip()]
    for i, t in enumerate(parrafos):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_after, pf.space_before = Pt(d.espacio_parrafos), Pt(0)
        pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        pf.line_spacing = d.interlineado
        es_encabezado = i < 2 and t.startswith("**") and t.endswith("**")
        es_iniciales = i == len(parrafos) - 1 and len(t) <= 12 and " " not in t
        if es_encabezado:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if d.encabezado_centrado else WD_ALIGN_PARAGRAPH.LEFT
            pf.line_spacing = min(d.interlineado, 1.5)
            pf.space_after = Pt(10)
            _runs(p, t, d)
            if i == 0 and d.encabezado_subrayado:
                for r in p.runs:
                    r.underline = True
            continue
        if es_iniciales:
            pf.line_spacing = 1
            _runs(p, t, d, tamano=8)
            continue
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if d.alineacion == "justificado" else WD_ALIGN_PARAGRAPH.LEFT
        if re.match(r"^\d+\.\d+\. ", t):
            pf.left_indent = Cm(0.8)
        elif d.sangria and not t.startswith("**"):
            pf.first_line_indent = Cm(1.25)
        _runs(p, t, d)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
