/** Opciones de diseño del Word. Copia de backend/app/redaccion/diseno.py. */

export interface Diseno {
  fuente: string;
  tamano: number;
  interlineado: number;
  alineacion: "justificado" | "izquierda";
  sangria: boolean;
  espacio_parrafos: number;
  papel: "carta" | "oficio";
  margenes: { sup: number; inf: number; izq: number; der: number };
  encabezado_centrado: boolean;
  encabezado_subrayado: boolean;
  correos_color: string | null;
  membrete: string | null;
  numerar_paginas: boolean;
  marca_borrador: boolean;
}

export const FUENTES = ["Arial", "Times New Roman", "Calibri", "Book Antiqua", "Garamond", "Century Gothic"];

export const DISENO_BASE: Diseno = {
  fuente: "Arial", tamano: 12, interlineado: 2, alineacion: "justificado", sangria: true, espacio_parrafos: 0, papel: "carta",
  margenes: { sup: 3, inf: 2.5, izq: 3, der: 3 }, encabezado_centrado: true, encabezado_subrayado: true, correos_color: "1F4E9E",
  membrete: null, numerar_paginas: true, marca_borrador: true,
};

export const PREDETERMINADOS: Record<string, { nombre: string; diseno: Diseno }> = {
  juzgado: { nombre: "Juzgado (Arial 12, doble espacio)", diseno: DISENO_BASE },
  compacto: { nombre: "Compacto (Arial 11, 1.5)", diseno: { ...DISENO_BASE, interlineado: 1.5, tamano: 11, margenes: { sup: 2.5, inf: 2, izq: 2.5, der: 2.5 } } },
  clasico: { nombre: "Clásico (Times 13, 1.5)", diseno: { ...DISENO_BASE, fuente: "Times New Roman", tamano: 13, interlineado: 1.5, encabezado_subrayado: false, correos_color: null } },
};

const limitar = (v: unknown, min: number, max: number, def: number) => {
  const n = Number(v);
  return Number.isFinite(n) ? Math.min(max, Math.max(min, n)) : def;
};

/** Completa y acota un diseño guardado (los valores fuera de rango se ajustan, no truenan). */
export function normalizar(d?: Partial<Diseno> | null): Diseno {
  const b = DISENO_BASE, x: any = d || {};
  const m = x.margenes || {};
  return {
    fuente: typeof x.fuente === "string" && x.fuente.trim() ? x.fuente : b.fuente,
    tamano: limitar(x.tamano, 9, 16, b.tamano),
    interlineado: limitar(x.interlineado, 1, 3, b.interlineado),
    alineacion: x.alineacion === "izquierda" ? "izquierda" : "justificado",
    sangria: x.sangria ?? b.sangria,
    espacio_parrafos: limitar(x.espacio_parrafos, 0, 24, b.espacio_parrafos),
    papel: x.papel === "oficio" ? "oficio" : "carta",
    margenes: { sup: limitar(m.sup, 0.5, 6, 3), inf: limitar(m.inf, 0.5, 6, 2.5), izq: limitar(m.izq, 0.5, 6, 3), der: limitar(m.der, 0.5, 6, 3) },
    encabezado_centrado: x.encabezado_centrado ?? b.encabezado_centrado,
    encabezado_subrayado: x.encabezado_subrayado ?? b.encabezado_subrayado,
    correos_color: x.correos_color === null ? null : /^[0-9a-f]{6}$/i.test(x.correos_color ?? "") ? x.correos_color : b.correos_color,
    membrete: x.membrete ? String(x.membrete).slice(0, 400) : null,
    numerar_paginas: x.numerar_paginas ?? b.numerar_paginas,
    marca_borrador: x.marca_borrador ?? b.marca_borrador,
  };
}
