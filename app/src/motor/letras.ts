/** Números, fechas y horas en letras. Copia idéntica de backend/app/redaccion/letras.py. */

const UNIDADES = ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez", "once", "doce", "trece",
  "catorce", "quince", "dieciséis", "diecisiete", "dieciocho", "diecinueve", "veinte", "veintiuno", "veintidós", "veintitrés",
  "veinticuatro", "veinticinco", "veintiséis", "veintisiete", "veintiocho", "veintinueve"];
const DECENAS = ["", "", "", "treinta", "cuarenta", "cincuenta", "sesenta", "setenta", "ochenta", "noventa"];
const CENTENAS = ["", "ciento", "doscientos", "trescientos", "cuatrocientos", "quinientos", "seiscientos", "setecientos", "ochocientos",
  "novecientos"];
export const MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre",
  "diciembre"];

function menorMil(n: number): string {
  if (n < 30) return UNIDADES[n];
  if (n < 100) {
    const d = Math.floor(n / 10), u = n % 10;
    return DECENAS[d] + (u ? ` y ${UNIDADES[u]}` : "");
  }
  if (n === 100) return "cien";
  const c = Math.floor(n / 100), r = n % 100;
  return CENTENAS[c] + (r ? ` ${menorMil(r)}` : "");
}

function apocopar(t: string): string {
  if (t.endsWith("veintiuno")) return t.slice(0, -9) + "veintiún";
  if (t.endsWith("uno")) return t.slice(0, -3) + "un";
  return t;
}

const femenino = (t: string) => (t.endsWith("uno") ? t.slice(0, -3) + "una" : t);

export function numero(n: number, apocope = false): string {
  if (n < 0) return "menos " + numero(-n, apocope);
  let t: string;
  if (n < 1000) t = menorMil(n);
  else if (n < 1_000_000) {
    const m = Math.floor(n / 1000), r = n % 1000;
    t = (m === 1 ? "mil" : `${apocopar(menorMil(m))} mil`) + (r ? ` ${menorMil(r)}` : "");
  } else {
    const mi = Math.floor(n / 1_000_000), r = n % 1_000_000;
    t = (mi === 1 ? "un millón" : `${apocopar(numero(mi))} millones`) + (r ? ` ${numero(r)}` : "");
  }
  return apocope ? apocopar(t) : t;
}

/** "AAAA-MM-DD" → fecha local sin desfase de zona horaria. */
export function leerFecha(v: unknown): { y: number; m: number; d: number } | null {
  const s = String(v ?? "").slice(0, 10);
  const r = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s);
  if (!r) return null;
  const y = +r[1], m = +r[2], d = +r[3];
  if (m < 1 || m > 12 || d < 1 || d > diasMes(y, m)) return null;
  return { y, m, d };
}

export const bisiesto = (y: number) => y % 4 === 0 && (y % 100 !== 0 || y % 400 === 0);
export const diasMes = (y: number, m: number) => [31, bisiesto(y) ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1];

export function fecha(f: { y: number; m: number; d: number }): string {
  const dia = f.d === 1 ? "primero" : numero(f.d);
  return `${dia} de ${MESES[f.m - 1]} de ${numero(f.y)}`;
}

export function hora(h: number, m: number): string {
  const hh = h === 1 ? "una hora" : `${femenino(numero(h))} horas`;
  if (!m) return hh;
  const mm = m === 1 ? "un minuto" : `${numero(m, true)} minutos`;
  return `${hh} con ${mm}`;
}

export const cifra = (n: number) => `${n} (${numero(n)})`;

export function duracion(meses: number): string {
  const a = Math.floor(meses / 12), m = meses % 12;
  const partes: string[] = [];
  if (a) partes.push(`${numero(a, true)} año${a !== 1 ? "s" : ""}`);
  if (m) partes.push(`${numero(m, true)} mes${m !== 1 ? "es" : ""}`);
  return partes.join(" ") || "cero meses";
}
