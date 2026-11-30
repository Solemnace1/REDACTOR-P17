/** Cuestionario → borradores. Copia de backend/app/redaccion/generar.py. */
import { construir, type Firmante } from "./contexto";
import { render, verdadero } from "./plantillas";
import { revisar } from "./revision";
import type { BorradorGenerado, Pregunta } from "./tipos";

export function visible(p: Pregunta, respuestas: Record<string, any>): boolean {
  const c = p.mostrar_si;
  if (!c) return true;
  const v = respuestas[c.id];
  if (typeof c.valor === "boolean") return verdadero(v) === c.valor && (!(v === false || v === "no") || !c.valor);
  return String(v ?? "None") === String(c.valor);
}

export function faltanRequeridas(preguntas: Pregunta[], respuestas: Record<string, any>): string[] {
  const salida: string[] = [];
  for (const p of preguntas) {
    if (!p.requerido || !visible(p, respuestas)) continue;
    const v = p.id in respuestas ? respuestas[p.id] : p.por_defecto;
    const ok = p.tipo === "personas" ? (v || []).some((x: any) => String(x?.nombre ?? "").trim()) : !(v === null || v === undefined || v === ""
      || (Array.isArray(v) && !v.length));
    if (!ok) salida.push(p.etiqueta);
  }
  return salida;
}

export function etiquetas(preguntas: Pregunta[]): Record<string, string> {
  const e: Record<string, string> = Object.fromEntries(preguntas.map((p) => [p.id, p.etiqueta]));
  for (const p of preguntas)
    if (p.tipo === "personas") for (const suf of ["nombre", "NOMBRE", "nombres", "correo"]) e[`${p.id}_${suf}`] = `${p.etiqueta}${suf === "correo" ? " (correo)" : ""}`;
  Object.assign(e, { termino_medio: "pena mínima y máxima", fecha_prescripcion: "fecha de prescripción", pena_min_texto: "pena mínima",
    pena_max_texto: "pena máxima", firmante_NOMBRE: "quién firma", firmante_cargo: "cargo de quien firma", firmante_lic: "quién firma",
    iniciales: "iniciales" });
  return e;
}

function preparar(preguntas: Pregunta[], respuestas: Record<string, any>) {
  const resp: Record<string, any> = {};
  for (const p of preguntas) if (visible(p, respuestas) && respuestas[p.id] !== null && respuestas[p.id] !== undefined) resp[p.id] = respuestas[p.id];
  return resp;
}

export interface MachoteGen { nombre: string; preguntas: Pregunta[]; variantes: { clave: string; nombre: string; rubro?: string; plantilla: string }[] }

export function generar(machote: MachoteGen, parciales: Record<string, string>, respuestas: Record<string, any>, firmante?: Firmante | null,
  juzgado?: Record<string, any> | null, escrito?: string | null, solo?: string, hoy?: string): BorradorGenerado[] {
  const ctx = construir(machote.preguntas, preparar(machote.preguntas, respuestas), firmante, juzgado, hoy);
  if (firmante) ctx.firmante_genero = firmante.genero;
  const et = etiquetas(machote.preguntas);
  const salida: BorradorGenerado[] = [];
  for (const v of machote.variantes) {
    if (solo && v.clave !== solo) continue;
    const local = { ...ctx };
    local.rubro = render(v.rubro || machote.nombre.toUpperCase(), local, parciales, et)[0].trim();
    const [texto, faltantes] = render(v.plantilla, local, parciales, et);
    salida.push({ variante: v.clave, nombre: v.nombre, texto, faltantes, hallazgos: revisar(texto, local, escrito) });
  }
  return salida;
}

export function revisarTexto(preguntas: Pregunta[], respuestas: Record<string, any>, firmante: Firmante | null | undefined, texto: string,
  escrito?: string | null, hoy?: string) {
  const ctx = construir(preguntas, preparar(preguntas, respuestas), firmante, null, hoy);
  if (firmante) ctx.firmante_genero = firmante.genero;
  return revisar(texto, ctx, escrito);
}
