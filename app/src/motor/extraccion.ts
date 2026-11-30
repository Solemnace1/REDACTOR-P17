/** Lee el escrito pegado y sugiere respuestas. Copia de backend/app/redaccion/extraccion.py. */

const MESES: Record<string, number> = Object.fromEntries(
  "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split(" ").map((m, i) => [m, i + 1]));
const sinAcentos = (t: string) => t.normalize("NFD").replace(/\p{Mn}/gu, "");
const p2 = (n: number) => String(n).padStart(2, "0");

function fechas(t: string): string[] {
  const salida: string[] = [];
  for (const [, d, m, a] of t.matchAll(/(?<![\p{L}\p{N}_])(\d{1,2}) de ([\p{L}\p{N}_]+) (?:de|del) (\d{4})(?![\p{L}\p{N}_])/giu)) {
    const mes = MESES[sinAcentos(m.toLowerCase())];
    if (mes && +d >= 1 && +d <= 31) salida.push(`${a}-${p2(mes)}-${p2(+d)}`);
  }
  for (const [, d, m, a] of t.matchAll(/\b(\d{1,2})\/(\d{1,2})\/(\d{4})\b/g))
    if (+m >= 1 && +m <= 12 && +d >= 1 && +d <= 31) salida.push(`${a}-${p2(+m)}-${p2(+d)}`);
  return salida;
}

const NOMBRE = "([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?: (?:de la |del |de )?[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+){1,4}|[A-ZÁÉÍÓÚÑ]{2,}(?: (?:DE LA |DEL |DE )?[A-ZÁÉÍÓÚÑ]{2,}){1,4})";
const titulo = (s: string) => s.toLowerCase().replace(/(^|[^\p{L}])(\p{L})/gu, (_, a, b) => a + b.toUpperCase());
const normal = (s: string) => (s === s.toUpperCase() ? titulo(s) : s);

const TIPOS: [string, RegExp][] = [
  ["sobreseimiento", /sobresei|prescripci[oó]n/gi],
  ["remision_ija", /formular imputaci[oó]n|audiencia inicial|justicia alternativa/gi],
  ["designacion_defensor", /designa(?:ci[oó]n|do|da)? .{0,40}defens|defensor(?:a)? p[uú]blic[oa] .{0,60}(?:llevar[aá]|asum)/gi],
  ["revocacion_defensor", /revoc/gi],
  ["renuncia_defensa", /renunci/gi],
  ["contestacion_ispj", /servicios previos|medidas cautelares .{0,40}vigent|supervisi[oó]n/gi],
  ["formulacion_acusacion", /escrito de acusaci[oó]n|formula(?:r)? acusaci[oó]n|audiencia intermedia/gi],
  ["audiencia_inicial_ija", /concluir el asunto|falta de disposici[oó]n|sin que pudieran arribar/gi],
  ["sobreseimiento_mp", /no ejercicio|art[ií]culo 258|no fue impugnad/gi],
  ["copia_registros", /registro audiovisual|audio y video|copia (?:simple|certificada)/gi],
  ["cambio_correo", /(?:nuevo|diverso) correo|correo .{0,60}(?:dej[oó] de|sustitu)/gi],
  ["revision_suspension", /suspensi[oó]n condicional|informe final|incumpli/gi],
];

export function extraer(texto: string): Record<string, any> {
  const t = texto.replace(/[ \t]+/g, " ");
  const r: Record<string, any> = {};
  let m: RegExpExecArray | null;
  if ((m = /causa(?: penal)?(?: n[uú]mero| No\.?)?:? ?(\d{1,5}\/\d{4})/i.exec(t))) r.causa = m[1];
  if ((m = /\b(?:NUC|n[uú]mero [uú]nico de caso)[:\s]*(?:n[uú]mero\s*)?([0-9]{6,}[-/0-9]*)/i.exec(t))) r.nuc = m[1];
  if ((m = /oficio(?: n[uú]mero| No\.?)?:? ?([A-Z0-9][A-Z0-9/\-.]{4,})/i.exec(t))) r.oficio = m[1].replace(/\.+$/, "");
  const fs = fechas(t);
  if (fs.length) r.fecha_documento = fs[0];
  if ((m = /(?:delito|il[ií]cito) de ([A-ZÁÉÍÓÚÑa-záéíóúñ ]{4,60}?)(?:,| previsto| cometido| en perjuicio|\.)/i.exec(t))) r.delito = m[1].trim().toLowerCase();
  if ((m = new RegExp("(?:imputad[oa]s?|acusad[oa]s?)(?: C{1,2}\\.)? " + NOMBRE).exec(t))) r.imputados = [{ nombre: normal(m[1]) }];
  if ((m = new RegExp("en perjuicio de(?: la v[ií]ctima)?(?: C\\.)? " + NOMBRE).exec(t))) r.victima_nombre = normal(m[1]);
  if ((m = new RegExp("(?:Lic(?:enciad[oa])?\\.?|Licda\\.) " + NOMBRE).exec(t))) r.promovente = normal(m[1]);
  const correos = [...new Set(t.match(/[\p{L}\p{N}_.+-]+@[\p{L}\p{N}_-]+(?:\.[\p{L}\p{N}_-]+)+/gu) ?? [])].sort();
  if (correos.length) r.correos = correos;
  const puntos = TIPOS.map(([k, p]) => [k, (t.match(p) ?? []).length] as const);
  const mejor = puntos.reduce((a, b) => (b[1] > a[1] ? b : a));
  if (mejor[1]) r.tipo_sugerido = mejor[0];
  return r;
}
