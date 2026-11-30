/** El acuerdo como se verá en Word: misma letra, tamaño, interlineado, sangría y márgenes. */
import { Fragment, type ReactNode } from "react";
import type { Diseno } from "@/motor/diseno";
import type { Tramo } from "@/motor/comparar";
import { cx } from "./ui";

const INLINE = /(\*\*[\s\S]+?\*\*|__[\s\S]+?__|\[[^\]\s]+@[^\]\s]+\]|\[[A-ZÁÉÍÓÚÑ ()]{3,}\])/;

export function enLinea(texto: string, d: Diseno): ReactNode[] {
  return texto.split(INLINE).filter(Boolean).map((p, i) => {
    if (p.startsWith("**") && p.endsWith("**") && p.length > 4) return <strong key={i}>{enLinea(p.slice(2, -2), d)}</strong>;
    if (p.startsWith("__") && p.endsWith("__") && p.length > 4) return <em key={i}>{enLinea(p.slice(2, -2), d)}</em>;
    if (p.startsWith("[") && p.includes("@")) return <span key={i} style={{ color: d.correos_color ? `#${d.correos_color}` : undefined }}>{p}</span>;
    if (/^\[[A-ZÁÉÍÓÚÑ ()]{3,}\]$/.test(p)) return <mark key={i} className="rounded-sm bg-error-claro px-0.5 text-error" title="Falta este dato">{p}</mark>;
    return <Fragment key={i}>{p}</Fragment>;
  });
}

const FUENTES_CSS: Record<string, string> = {
  Arial: "Arial, 'Liberation Sans', Helvetica, sans-serif",
  "Times New Roman": "'Times New Roman', 'Liberation Serif', Times, serif",
  Calibri: "Calibri, Carlito, 'Segoe UI', sans-serif",
  "Book Antiqua": "'Book Antiqua', Palatino, 'Palatino Linotype', serif",
  Garamond: "Garamond, 'EB Garamond', serif",
  "Century Gothic": "'Century Gothic', 'URW Gothic', sans-serif",
};

export function Hoja({ texto, diseno, borrador, escala = 1, className, diff }: { texto: string; diseno: Diseno; borrador?: boolean; escala?: number;
  className?: string; diff?: Tramo[] }) {
  const d = diseno;
  const parrafos = texto.trim().split("\n\n").map((x) => x.trim()).filter(Boolean);
  const pt = (n: number) => `${n * escala}pt`;
  const cm = (n: number) => `${n * escala * 37.8}px`;
  return <div className={cx("relative mx-auto bg-hoja text-black shadow-hoja", className)}
    style={{ width: cm(21.59), minHeight: cm(d.papel === "oficio" ? 34 : 27.94), padding: `${cm(d.margenes.sup)} ${cm(d.margenes.der)} ${cm(d.margenes.inf)} ${cm(d.margenes.izq)}`,
      fontFamily: FUENTES_CSS[d.fuente] ?? d.fuente, fontSize: pt(d.tamano) }}
    aria-label="Vista del acuerdo como saldrá en Word">
    {d.membrete && <div className="mb-4 text-center font-bold" style={{ fontSize: pt(Math.max(8, d.tamano - 2)), lineHeight: 1.3 }}>
      {d.membrete.split("\n").map((l, i) => <div key={i}>{l}</div>)}</div>}
    {diff ? <div style={{ lineHeight: d.interlineado * 1.15, textAlign: "justify", whiteSpace: "pre-wrap" }}>
      {diff.map((t, i) => t.tipo === "igual" ? <Fragment key={i}>{t.texto.replace(/\*\*|__/g, "")}</Fragment>
        : t.tipo === "agregado" ? <ins key={i} className="bg-bien-claro text-bien no-underline">{t.texto.replace(/\*\*|__/g, "")}</ins>
          : <del key={i} className="bg-error-claro text-error">{t.texto.replace(/\*\*|__/g, "")}</del>)}
    </div> : parrafos.map((t, i) => {
      const encabezado = i < 2 && t.startsWith("**") && t.endsWith("**");
      const iniciales = i === parrafos.length - 1 && t.length <= 12 && !t.includes(" ");
      if (encabezado) return <p key={i} style={{ textAlign: d.encabezado_centrado ? "center" : "left", lineHeight: Math.min(d.interlineado, 1.5) * 1.15,
        marginBottom: pt(10), textDecoration: i === 0 && d.encabezado_subrayado ? "underline" : undefined }}>{enLinea(t, d)}</p>;
      if (iniciales) return <p key={i} style={{ fontSize: pt(8) }}>{t}</p>;
      const lista = /^\d+\.\d+\. /.test(t);
      return <p key={i} style={{ textAlign: d.alineacion === "justificado" ? "justify" : "left", lineHeight: d.interlineado * 1.15,
        marginBottom: pt(d.espacio_parrafos), textIndent: !lista && d.sangria && !t.startsWith("**") ? cm(1.25) : undefined,
        paddingLeft: lista ? cm(0.8) : undefined }} lang="es">{enLinea(t, d)}</p>;
    })}
    {(borrador && d.marca_borrador) || d.numerar_paginas ? <div className="absolute bottom-0 right-0 text-right" style={{ fontSize: pt(8),
      padding: `0 ${cm(d.margenes.der)} ${cm(Math.max(0.6, d.margenes.inf / 2))} 0` }}>
      {borrador && d.marca_borrador && <span className="mr-4 font-bold text-error">BORRADOR — sin aprobar</span>}
      {d.numerar_paginas && <span>Página 1</span>}
    </div> : null}
  </div>;
}
