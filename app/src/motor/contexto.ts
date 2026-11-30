/** Respuestas del cuestionario → datos del machote (concordancia, notificaciones, prescripción).
 *  Copia idéntica de backend/app/redaccion/contexto.py. */
import * as letras from "./letras";
import { unir, verdadero } from "./plantillas";
import type { Pregunta } from "./tipos";

const ART: Record<string, [string, string, string, string]> = {
  m: ["el", "del", "al", "licenciado"],
  f: ["la", "de la", "a la", "licenciada"],
  mp: ["los", "de los", "a los", "licenciados"],
  fp: ["las", "de las", "a las", "licenciadas"],
};

const clave = (genero: string, plural: boolean) => (genero === "f" ? "f" : "m") + (plural ? "p" : "");
const capitalizar = (s: string) => s.charAt(0).toUpperCase() + s.slice(1).toLowerCase();

export function iso(f: { y: number; m: number; d: number }): string {
  return `${String(f.y).padStart(4, "0")}-${String(f.m).padStart(2, "0")}-${String(f.d).padStart(2, "0")}`;
}

export function hoyISO(): string {
  const d = new Date();
  return iso({ y: d.getFullYear(), m: d.getMonth() + 1, d: d.getDate() });
}

export function sumarMeses(f: { y: number; m: number; d: number }, meses: number) {
  const t = f.m - 1 + meses;
  const y = f.y + Math.floor(t / 12), m = (t % 12) + 1;
  return { y, m, d: Math.min(f.d, letras.diasMes(y, m)) };
}

export function calidad(p: Pregunta, genero: string, plural: boolean): string {
  const c = p.calidad || {};
  return c[clave(genero, plural)] || c.m || p.etiqueta || "";
}

export function personas(p: Pregunta, items: any[]): Record<string, any> {
  items = (items || []).filter((i) => String(i?.nombre ?? "").trim());
  const plural = items.length > 1;
  const genero = items.length && items.every((i) => i.genero === "f") ? "f" : "m";
  // Algunas calidades tienen género gramatical fijo: "la víctima" aunque sea un hombre.
  const fijo = p.genero_gramatical;
  const [el, de, al] = ART[clave(fijo || genero, plural)];
  const lic = ART[clave(genero, plural)][3];
  const salida = items.map((i) => {
    const g = i.genero === "f" ? "f" : "m";
    const [e1, d1, a1] = ART[fijo || g];
    const l1 = ART[g][3];
    const nombre = String(i.nombre).trim();
    return { ...i, nombre, NOMBRE: nombre.toUpperCase(), lic: `${e1} ${l1}`, el: e1, del: d1, al: a1, calidad: calidad(p, g, false) };
  });
  const pid = p.id;
  const cal = calidad(p, genero, plural);
  return {
    [pid]: salida,
    [`${pid}_n`]: salida.length,
    [`${pid}_plural`]: plural,
    [`${pid}_nombres`]: unir(salida.map((x) => `**${x.NOMBRE}**`)),
    [`${pid}_nombre`]: salida.length ? salida[0].nombre : null,
    [`${pid}_NOMBRE`]: salida.length ? salida[0].NOMBRE : null,
    [`${pid}_lic`]: `${el} ${lic}`,
    [`${pid}_calidad`]: cal,
    [`${pid}_el`]: `${el} ${cal}`,
    [`${pid}_del`]: `${de} ${cal}`,
    [`${pid}_al`]: `${al} ${cal}`,
    [`${pid}_cc`]: plural ? "CC." : "C.",
    [`${pid}_ambos`]: salida.length === 2 ? (genero === "f" ? "AMBAS" : "AMBOS") : plural ? (genero === "f" ? "TODAS" : "TODOS") : "",
    [`${pid}_correo`]: salida.length ? salida[0].correo || null : null,
  };
}

export function notificacionCorreo(p: Pregunta, x: any): string {
  const titulo = p.titulo_notificacion || x.calidad;
  return `${capitalizar(x.al)} ${titulo}, ${x.lic} ${x.nombre} [${x.correo || "CORREO"}]`;
}

export function notificacionPersonal(_p: Pregunta, x: any): string {
  let t = `${capitalizar(x.al)} ${x.calidad} **${x.NOMBRE}**`;
  const dom = String(x.domicilio ?? "").trim(), tel = String(x.telefono ?? "").trim();
  if (dom) {
    t += `, de manera personal en el domicilio ubicado en ${dom}`;
    if (tel) t += `, y de no ser posible por tal medio, al número telefónico ${tel}`;
  } else if (tel) t += `, al número telefónico ${tel}`;
  else t += ", de manera personal en el domicilio [DOMICILIO]";
  return t + ".";
}

const entero = (v: unknown): number | null => {
  if (v === null || v === undefined || v === "" || v === 0 || v === false) return 0;
  if (typeof v === "number") return Number.isInteger(v) ? v : Math.trunc(v);
  const s = String(v).trim();
  return /^[+-]?\d+$/.test(s) ? parseInt(s, 10) : null;
};

export interface Firmante { nombre: string; genero: string; cargo: string }

export function construir(preguntas: Pregunta[], respuestas: Record<string, any>, firmante?: Firmante | null,
  juzgado?: Record<string, any> | null, hoy?: string): Record<string, any> {
  const ctx: Record<string, any> = { ciudad: "CHIHUAHUA, CHIHUAHUA", ...(juzgado || {}) };
  const notifCorreo: any[] = [], notifPersonal: any[] = [];
  for (const p of preguntas) {
    const pid = p.id, tipo = p.tipo || "texto";
    const v = pid in respuestas ? respuestas[pid] : p.por_defecto ?? null;
    if (tipo === "personas") {
      const datos = personas(p, v || []);
      Object.assign(ctx, datos);
      for (const x of datos[pid]) {
        if (p.notificar === "correo") notifCorreo.push({ texto: notificacionCorreo(p, x) });
        else if (p.notificar === "personal") notifPersonal.push({ texto: notificacionPersonal(p, x) });
      }
    } else if (tipo === "correo" && p.notificar === "correo") {
      ctx[pid] = v;
      if (v) notifCorreo.push({ texto: `${p.al || "Al"} ${p.destinatario} [${v}]` });
    } else if (tipo === "sino") {
      ctx[pid] = verdadero(v) && v !== false && v !== "no";
    } else {
      ctx[pid] = typeof v === "string" ? v.trim() : v;
    }
  }
  for (const x of [...notifCorreo, ...notifPersonal]) x.texto_min = x.texto.slice(0, 1).toLowerCase() + x.texto.slice(1);
  ctx.notif_correo = notifCorreo;
  ctx.notif_personal = notifPersonal;
  ctx.hay_notif_correo = notifCorreo.length > 0;
  ctx.hay_notif_personal = notifPersonal.length > 0;

  if (firmante) {
    const f = firmante.genero === "f";
    Object.assign(ctx, {
      firmante_nombre: firmante.nombre, firmante_NOMBRE: (firmante.nombre || "").toUpperCase(), firmante_cargo: firmante.cargo,
      firmante_lic: f ? "la licenciada" : "el licenciado", juez: f ? "Jueza" : "Juez", el_juez: f ? "la Jueza" : "el Juez",
    });
  }
  ctx.fecha_acuerdo = ctx.fecha_acuerdo || hoy || hoyISO();

  let pmin = entero(ctx.pena_min_meses), pmax = entero(ctx.pena_max_meses);
  if (pmin === null || pmax === null) pmin = pmax = 0;
  if (pmax) {
    const medio = Math.floor((pmin + pmax) / 2);
    ctx.termino_medio = letras.duracion(medio);
    ctx.pena_min_texto = letras.duracion(pmin);
    ctx.pena_max_texto = letras.duracion(pmax);
    if (ctx.fecha_interrupcion) {
      const f = letras.leerFecha(ctx.fecha_interrupcion);
      if (f && String(ctx.fecha_interrupcion).length === 10) ctx.fecha_prescripcion = iso(sumarMeses(f, medio));
    }
  }
  return ctx;
}
