/** Revisión automática de un borrador. Copia idéntica de backend/app/redaccion/revision.py. */
import * as letras from "./letras";
import { ordenar } from "./plantillas";
import type { Hallazgo } from "./tipos";

const MAXIMOS: Record<string, number> = {
  "Código Nacional de Procedimientos Penales": 490, "Constitución Política de los Estados Unidos Mexicanos": 136,
  "Constitución Federal": 136, "Código Penal del Estado": 400,
};
const CORREO = /^[^@\s[\]]+@[^@\s[\]]+\.[a-z]{2,}$/i;
const FECHAS_ANTERIORES: [string, string][] = [
  ["fecha_recepcion", "la recepción del escrito"], ["fecha_proveido_plazo", "el proveído que dio el plazo"], ["fecha_hechos", "los hechos"],
  ["fecha_sustraccion", "la declaratoria de sustracción"], ["fecha_orden", "la orden de aprehensión"],
  ["fecha_interrupcion", "la última actuación interruptora"], ["fecha_resolucion", "la resolución que cita"],
];
const L = "\\p{L}\\p{N}_";

type F = { y: number; m: number; d: number };
const f_ = (v: unknown): F | null => (v ? letras.leerFecha(v) : null);
const n_ = (f: F) => f.y * 10000 + f.m * 100 + f.d;
const h = (nivel: "error" | "aviso", codigo: string, mensaje: string): Hallazgo => ({ nivel, codigo, mensaje });
const capitalizar = (s: string) => s.charAt(0).toUpperCase() + s.slice(1).toLowerCase();

export function revisar(texto: string, ctx: Record<string, any>, escrito?: string | null): Hallazgo[] {
  const hs: Hallazgo[] = [];
  const plano = texto.replaceAll("**", "").replaceAll("__", "");
  const cuerpo = plano.split("NOTIFÍQUESE")[0];

  // 1. Datos sin llenar
  const faltan = ordenar([...new Set([...plano.matchAll(/\[([A-ZÁÉÍÓÚÑ ()]{3,})\]/g)].map((m) => m[1]))]);
  for (const m of faltan) hs.push(h("error", "falta_dato", `Falta un dato: ${capitalizar(m)}.`));
  if (plano.includes("____") && !/^\*\*____\.-/.test(texto))
    hs.push(h("aviso", "espacio_en_blanco", "Quedó un espacio en blanco (____) en el cuerpo del acuerdo."));

  // 2. Fechas imposibles
  const acuerdo = f_(ctx.fecha_acuerdo);
  if (acuerdo) {
    for (const [campo, nombre] of FECHAS_ANTERIORES) {
      const f = f_(ctx[campo]);
      if (f && n_(f) > n_(acuerdo))
        hs.push(h("error", "fecha_posterior", `El acuerdo tiene fecha ${letras.fecha(acuerdo)}, anterior a ${nombre} (${letras.fecha(f)}).`));
    }
    const audiencia = f_(ctx.audiencia_fecha);
    const pendiente = "audiencia_pendiente" in ctx ? ctx.audiencia_pendiente : true;
    if (audiencia && n_(audiencia) <= n_(acuerdo) && pendiente)
      hs.push(h("aviso", "audiencia_pasada", `La audiencia del ${letras.fecha(audiencia)} no es posterior a la fecha del acuerdo.`));
    const pres = f_(ctx.fecha_prescripcion);
    if (pres && n_(pres) > n_(acuerdo))
      hs.push(h("error", "no_prescrito", `Con esos datos, la prescripción operaría hasta el ${letras.fecha(pres)}: `
        + "todavía no ha transcurrido el término medio aritmético."));
  }
  const hechos = f_(ctx.fecha_hechos), rec = f_(ctx.fecha_recepcion);
  if (hechos && rec && n_(hechos) > n_(rec)) hs.push(h("error", "hechos_posteriores", "La fecha de los hechos es posterior a la recepción del escrito."));

  // 3. Concordancia de género y número
  const genero = ctx.firmante_genero || (ctx.juez === "Jueza" ? "f" : ctx.juez ? "m" : null);
  if (genero === "f" && /\bJuez\b(?! de Distrito)/.test(plano)) hs.push(h("error", "genero_juez", "Firma una jueza, pero el texto dice \"Juez\"."));
  if (genero === "m" && /\bJueza\b/.test(plano)) hs.push(h("error", "genero_juez", "Firma un juez, pero el texto dice \"Jueza\"."));
  const grupos: [string, RegExp, RegExp][] = [
    ["imputados", /\b(el|del|al) imputado\b|\bla imputada\b/i, /\b(los|las) imputad[oa]s\b/i],
    ["victimas", /\bla víctima\b/i, /\blas víctimas\b/i],
  ];
  for (const [grupo, sing, plur] of grupos) {
    const n = ctx[`${grupo}_n`] || 0;
    if (n > 1 && sing.test(cuerpo)) hs.push(h("aviso", "numero", `Hay ${n} ${grupo}, pero el texto habla en singular en algún punto.`));
    if (n === 1 && plur.test(cuerpo)) hs.push(h("aviso", "numero", `Hay una sola persona en ${grupo}, pero el texto habla en plural en algún punto.`));
  }
  if (/\bC\. [^.,;]+? y [^.,;]+/.test(plano) && (ctx.imputados_n || 0) > 1) hs.push(h("aviso", "cc", "Antes de varios nombres va \"CC.\", no \"C.\"."));

  // 4. Redacción
  if (/\bproceso penal\b/i.test(plano) && /\bcausa penal\b/i.test(plano))
    hs.push(h("aviso", "terminologia", "Se usan \"causa penal\" y \"proceso penal\": conviene un solo término."));
  if (/\b(?:el|la) licenciad[oa] Lic\./.test(plano)) hs.push(h("aviso", "titulo_doble", "Dice \"licenciado Lic.\": quita \"Lic.\" del nombre."));
  for (const m of plano.matchAll(new RegExp(`(?<![${L}])([${L}]{2,}) \\1(?![${L}])`, "giu")))
    if (!["que", "ii", "iii"].includes(m[1].toLowerCase())) hs.push(h("aviso", "palabra_repetida", `Palabra repetida: "${m[0]}".`));

  // 5. Artículos que no existen
  const leyes = "Código Nacional de Procedimientos Penales|Constitución Política de los Estados Unidos Mexicanos|Constitución Federal|Código Penal del Estado";
  for (const m of plano.matchAll(new RegExp(`art[íi]culos? ([^.;]*?) del? (${leyes})`, "gu"))) {
    const segmento = m[1].replace(new RegExp(`(fracci[óo]n(es)?|inciso|párrafo|apartado)\\s+[${L},)( ]+?(?=,|\\sy\\s|$)`, "gu"), "");
    for (const d of segmento.matchAll(/\b(\d{1,4})\b/g)) {
      const n = parseInt(d[1], 10);
      if (n > MAXIMOS[m[2]] || n === 0) hs.push(h("error", "articulo_inexistente", `El artículo ${d[1]} no existe en el ${m[2]}.`));
    }
  }

  // 6. Correos
  for (const c of plano.matchAll(/\[([^\]\s]*@[^\]\s]*)\]/g)) if (!CORREO.test(c[1])) hs.push(h("error", "correo", `Correo con formato inválido: ${c[1]}`));

  // 7. Nombres distintos a los del escrito
  if (escrito) {
    const base = escrito.toUpperCase().replace(/\s+/g, " ");
    for (const grupo of ["imputados", "victimas", "defensor", "mp"]) {
      for (const p of ctx[grupo] || []) {
        const nombre = String(p.NOMBRE ?? "").trim();
        const partes = nombre.split(/\s+/).filter(Boolean);
        if (partes.length < 3 || base.includes(nombre)) continue;
        const inicio = partes.slice(0, -1).join(" ");
        const m = new RegExp(inicio.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + " ([A-ZÁÉÍÓÚÑ]+)").exec(base);
        if (m && m[1] !== partes[partes.length - 1])
          hs.push(h("aviso", "nombre_distinto", `En el escrito dice "${inicio} ${m[1]}" y en el acuerdo "${nombre}".`));
      }
    }
  }

  const vistos = new Set<string>();
  const unicos = hs.filter((x) => (vistos.has(x.mensaje) ? false : (vistos.add(x.mensaje), true)));
  return [...unicos.filter((x) => x.nivel === "error"), ...unicos.filter((x) => x.nivel !== "error")];
}

export const aprobable = (hs: Hallazgo[]) => !hs.some((x) => x.nivel === "error");
