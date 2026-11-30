/** Acuerdo en Word (.docx) con el diseño elegido. Equivale a backend/app/redaccion/documento.py. */
import { AlignmentType, Document, Footer, Header, LineRuleType, Packer, PageNumber, Paragraph, TextRun, UnderlineType } from "docx";
import type { Diseno } from "./diseno";

const CM = 567; // twips por centímetro
const INLINE = /(\*\*[\s\S]+?\*\*|__[\s\S]+?__|\[[^\]\s]+@[^\]\s]+\])/;

interface Estilo { negrita?: boolean; cursiva?: boolean; tamano?: number; subrayado?: boolean }

function runs(texto: string, d: Diseno, e: Estilo = {}): TextRun[] {
  const salida: TextRun[] = [];
  for (const pieza of texto.split(INLINE)) {
    if (!pieza) continue;
    if (pieza.startsWith("**") && pieza.endsWith("**") && pieza.length > 4) { salida.push(...runs(pieza.slice(2, -2), d, { ...e, negrita: true })); continue; }
    if (pieza.startsWith("__") && pieza.endsWith("__") && pieza.length > 4) { salida.push(...runs(pieza.slice(2, -2), d, { ...e, cursiva: true })); continue; }
    const correo = pieza.startsWith("[") && pieza.includes("@") && d.correos_color;
    salida.push(new TextRun({ text: pieza, bold: e.negrita, italics: e.cursiva, font: d.fuente, size: Math.round((e.tamano ?? d.tamano) * 2),
      color: correo ? d.correos_color!.toUpperCase() : undefined, underline: e.subrayado ? { type: UnderlineType.SINGLE } : undefined }));
  }
  return salida;
}

export function construirDocumento(texto: string, d: Diseno, borrador = false, titulo = "Acuerdo"): Document {
  const parrafos = texto.trim().split("\n\n").map((x) => x.trim()).filter(Boolean);
  const linea = (x: number) => ({ line: Math.round(240 * x), lineRule: LineRuleType.AUTO });
  const hijos = parrafos.map((t, i) => {
    const encabezado = i < 2 && t.startsWith("**") && t.endsWith("**");
    const iniciales = i === parrafos.length - 1 && t.length <= 12 && !t.includes(" ");
    if (encabezado)
      return new Paragraph({ alignment: d.encabezado_centrado ? AlignmentType.CENTER : AlignmentType.LEFT,
        spacing: { ...linea(Math.min(d.interlineado, 1.5)), after: 200, before: 0 },
        children: runs(t, d, { subrayado: i === 0 && d.encabezado_subrayado }) });
    if (iniciales) return new Paragraph({ spacing: linea(1), children: runs(t, d, { tamano: 8 }) });
    const lista = /^\d+\.\d+\. /.test(t);
    return new Paragraph({
      alignment: d.alineacion === "justificado" ? AlignmentType.JUSTIFIED : AlignmentType.LEFT,
      spacing: { ...linea(d.interlineado), after: d.espacio_parrafos * 20, before: 0 },
      indent: lista ? { left: Math.round(0.8 * CM) } : d.sangria && !t.startsWith("**") ? { firstLine: Math.round(1.25 * CM) } : undefined,
      children: runs(t, d),
    });
  });
  const pie: TextRun[] = [];
  if (borrador && d.marca_borrador) pie.push(new TextRun({ text: "BORRADOR — sin aprobar     ", bold: true, size: 16, font: d.fuente, color: "B42318" }));
  if (d.numerar_paginas) pie.push(new TextRun({ children: ["Página ", PageNumber.CURRENT], size: 16, font: d.fuente }));
  const membrete = d.membrete?.trim()
    ? new Header({ children: d.membrete.trim().split("\n").map((l) => new Paragraph({ alignment: AlignmentType.CENTER,
      children: runs(l.trim(), d, { negrita: true, tamano: Math.max(8, d.tamano - 2) }) })) })
    : undefined;
  return new Document({
    title: titulo,
    creator: "Redactor P17",
    styles: { default: { document: { run: { font: d.fuente, size: d.tamano * 2 } } } },
    sections: [{
      properties: { page: {
        size: { width: Math.round(21.59 * CM), height: Math.round((d.papel === "oficio" ? 34 : 27.94) * CM) },
        margin: { top: Math.round(d.margenes.sup * CM), bottom: Math.round(d.margenes.inf * CM), left: Math.round(d.margenes.izq * CM),
          right: Math.round(d.margenes.der * CM) },
      } },
      headers: membrete ? { default: membrete } : undefined,
      footers: pie.length ? { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: pie })] }) } : undefined,
      children: hijos,
    }],
  });
}

export async function wordBlob(texto: string, d: Diseno, borrador = false, titulo = "Acuerdo"): Promise<Blob> {
  return Packer.toBlob(construirDocumento(texto, d, borrador, titulo));
}

export async function wordBytes(texto: string, d: Diseno, borrador = false, titulo = "Acuerdo"): Promise<Uint8Array> {
  return new Uint8Array(await Packer.toBuffer(construirDocumento(texto, d, borrador, titulo)));
}
