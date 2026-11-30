/** Motor de machotes. Copia idéntica de backend/app/redaccion/plantillas.py (ver la sintaxis ahí). */
import * as letras from "./letras";

export class ErrorPlantilla extends Error {}

type Nodo = string | [string, string, Nodo[] | null];
const TOKEN = /\{\{([\s\S]*?)\}\}/g;

export function arbol(plantilla: string): Nodo[] {
  const raiz: Nodo[] = [];
  const pila: [string, string, Nodo[]][] = [["raiz", "", raiz]];
  let pos = 0;
  for (const m of plantilla.matchAll(TOKEN)) {
    const ini = m.index!;
    if (ini > pos) pila[pila.length - 1][2].push(plantilla.slice(pos, ini));
    pos = ini + m[0].length;
    const t = m[1].trim();
    if (t.startsWith("#")) {
      const resto = t.slice(1);
      const i = resto.indexOf(" ");
      const tipo = i < 0 ? resto : resto.slice(0, i);
      const arg = (i < 0 ? "" : resto.slice(i + 1)).trim();
      if (!["si", "no", "cada"].includes(tipo)) throw new ErrorPlantilla(`Bloque desconocido: {{#${tipo}}}`);
      const nodo: Nodo[] = [];
      pila[pila.length - 1][2].push([tipo, arg, nodo]);
      pila.push([tipo, arg, nodo]);
    } else if (t.startsWith("/")) {
      if (pila.length === 1 || pila[pila.length - 1][0] !== t.slice(1).trim()) throw new ErrorPlantilla(`Cierre sin abrir: {{${t}}}`);
      pila.pop();
    } else if (t.startsWith(">")) {
      pila[pila.length - 1][2].push(["parcial", t.slice(1).trim(), null]);
    } else {
      pila[pila.length - 1][2].push(["var", t, null]);
    }
  }
  if (pila.length > 1) {
    const [tipo, arg] = pila[pila.length - 1];
    throw new ErrorPlantilla(`Falta cerrar {{#${tipo} ${arg}}}`);
  }
  pila[pila.length - 1][2].push(plantilla.slice(pos));
  return raiz;
}

export function valor(ctx: any, ruta: string): any {
  let v = ctx;
  for (const parte of ruta.split(".")) {
    if (v && typeof v === "object" && !Array.isArray(v) && parte in v) v = v[parte];
    else if (Array.isArray(v) && /^\d+$/.test(parte) && +parte < v.length) v = v[+parte];
    else return null;
  }
  return v === undefined ? null : v;
}

export function verdadero(v: unknown): boolean {
  if (typeof v === "string") return !["", "no", "false"].includes(v.trim());
  if (Array.isArray(v)) return v.length > 0;
  if (v && typeof v === "object") return Object.keys(v).length > 0;
  return Boolean(v);
}

/** str() de Python para los valores que llegan a una plantilla. */
export function texto(v: unknown): string {
  if (v === true) return "True";
  if (v === false) return "False";
  if (v === null || v === undefined) return "None";
  return String(v);
}

const esDigito = (s: string) => /^\d+$/.test(s);

export const FILTROS: Record<string, (v: any) => string> = {
  mayus: (v) => texto(v).toUpperCase(),
  minus: (v) => texto(v).toLowerCase(),
  capital: (v) => texto(v).slice(0, 1).toUpperCase() + texto(v).slice(1),
  letra: (v) => {
    const f = letras.leerFecha(v);
    if (f) return letras.fecha(f);
    return esDigito(texto(v)) ? letras.numero(parseInt(texto(v), 10)) : texto(v);
  },
  hora: (v) => {
    const s = texto(v);
    if (!/^\d{1,2}:\d{2}$/.test(s)) return s;
    const [h, m] = s.split(":").map(Number);
    return letras.hora(h, m);
  },
  cifra: (v) => (esDigito(texto(v)) ? letras.cifra(parseInt(texto(v), 10)) : texto(v)),
  lista: (v) => (Array.isArray(v) ? unir(v) : texto(v)),
};

export function unir(xs: unknown[]): string {
  const l = xs.map(texto).filter((x) => x.trim());
  if (!l.length) return "";
  return l.length === 1 ? l[0] : l.slice(0, -1).join(", ") + " y " + l[l.length - 1];
}

function render_(nodos: Nodo[], ctx: any, parciales: Record<string, string>, etiquetas: Record<string, string>, faltantes: string[],
  prof = 0): string {
  if (prof > 10) throw new ErrorPlantilla("Demasiados bloques anidados");
  const salida: string[] = [];
  for (const n of nodos) {
    if (typeof n === "string") { salida.push(n); continue; }
    const [tipo, arg, hijos] = n;
    if (tipo === "var") {
      const [nombre, ...filtros] = arg.split("|").map((x) => x.trim());
      let v = valor(ctx, nombre);
      if (v === null || v === "" || (Array.isArray(v) && v.length === 0)) {
        const etiqueta = etiquetas[nombre] ?? nombre.replace(/_/g, " ").replace(/\./g, " ");
        faltantes.push(etiqueta);
        salida.push(`[${etiqueta.toUpperCase()}]`);
        continue;
      }
      for (const f of filtros) {
        if (!(f in FILTROS)) throw new ErrorPlantilla(`Filtro desconocido: ${f}`);
        v = FILTROS[f](v);
      }
      salida.push(texto(v));
    } else if (tipo === "parcial") {
      if (!(arg in parciales)) throw new ErrorPlantilla(`No existe el bloque {{>${arg}}}`);
      salida.push(render_(arbol(parciales[arg]), ctx, parciales, etiquetas, faltantes, prof + 1));
    } else if (tipo === "si" || tipo === "no") {
      const i = arg.indexOf("=");
      const campo = i < 0 ? arg : arg.slice(0, i);
      const esperado = i < 0 ? "" : arg.slice(i + 1);
      const v = valor(ctx, campo.trim());
      const cumple = esperado ? texto(v) === esperado.trim() : verdadero(v);
      if (cumple === (tipo === "si")) salida.push(render_(hijos!, ctx, parciales, etiquetas, faltantes, prof + 1));
    } else if (tipo === "cada") {
      const lista = valor(ctx, arg) || [];
      lista.forEach((item: any, k: number) => {
        const interno = { ...ctx, ...(item && typeof item === "object" ? item : { valor: item }), n: k + 1, ultimo: k + 1 === lista.length };
        salida.push(render_(hijos!, interno, parciales, etiquetas, faltantes, prof + 1));
      });
    }
  }
  return salida.join("");
}

export function limpiar(t: string): string {
  t = t.replace(/[ \t]+\n/g, "\n");
  t = t.replace(/[ \t]{2,}/g, " ");
  t = t.replace(/ +([,.;:])/g, "$1");
  t = t.replace(/\n{3,}/g, "\n\n");
  return t.trim() + "\n";
}

/** Orden de Python (por punto de código). */
export const ordenar = (xs: string[]) => [...xs].sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));

export function render(plantilla: string, ctx: any, parciales: Record<string, string> = {}, etiquetas: Record<string, string> = {}):
  [string, string[]] {
  const faltantes: string[] = [];
  const t = render_(arbol(plantilla), ctx, parciales, etiquetas, faltantes);
  return [limpiar(t), ordenar([...new Set(faltantes)])];
}

export function validar(plantilla: string, parciales: Record<string, string>): void {
  const recorrer = (nodos: Nodo[]) => {
    for (const n of nodos) {
      if (typeof n === "string") continue;
      if (n[0] === "parcial" && !(n[1] in parciales)) throw new ErrorPlantilla(`No existe el bloque {{>${n[1]}}}`);
      if (n[0] === "var") for (const f of n[1].split("|").map((x) => x.trim()).slice(1)) if (!(f in FILTROS)) throw new ErrorPlantilla(`Filtro desconocido: ${f}`);
      if (n[2]) recorrer(n[2]);
    }
  };
  recorrer(arbol(plantilla));
}
