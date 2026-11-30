/** Diferencias palabra por palabra. Copia de backend/app/redaccion/comparar.py, con el mismo
 *  algoritmo que difflib.SequenceMatcher (sin basura, autojunk=False) para dar el mismo resultado. */

export interface Tramo { tipo: "igual" | "quitado" | "agregado"; texto: string }

export const tokens = (t: string) => t.match(/\s+|[^\s]+/g) ?? [];

function bloques(a: string[], b: string[]): [number, number, number][] {
  const b2j = new Map<string, number[]>();
  b.forEach((x, j) => (b2j.get(x) ?? b2j.set(x, []).get(x)!).push(j));
  const masLarga = (alo: number, ahi: number, blo: number, bhi: number): [number, number, number] => {
    let besti = alo, bestj = blo, bestsize = 0;
    let j2len = new Map<number, number>();
    for (let i = alo; i < ahi; i++) {
      const nuevo = new Map<number, number>();
      for (const j of b2j.get(a[i]) ?? []) {
        if (j < blo) continue;
        if (j >= bhi) break;
        const k = (j2len.get(j - 1) ?? 0) + 1;
        nuevo.set(j, k);
        if (k > bestsize) { besti = i - k + 1; bestj = j - k + 1; bestsize = k; }
      }
      j2len = nuevo;
    }
    while (besti > alo && bestj > blo && a[besti - 1] === b[bestj - 1]) { besti--; bestj--; bestsize++; }
    while (besti + bestsize < ahi && bestj + bestsize < bhi && a[besti + bestsize] === b[bestj + bestsize]) bestsize++;
    return [besti, bestj, bestsize];
  };
  const cola: [number, number, number, number][] = [[0, a.length, 0, b.length]];
  const encontrados: [number, number, number][] = [];
  while (cola.length) {
    const [alo, ahi, blo, bhi] = cola.pop()!;
    const [i, j, k] = masLarga(alo, ahi, blo, bhi);
    if (k) {
      encontrados.push([i, j, k]);
      if (alo < i && blo < j) cola.push([alo, i, blo, j]);
      if (i + k < ahi && j + k < bhi) cola.push([i + k, ahi, j + k, bhi]);
    }
  }
  encontrados.sort((x, y) => x[0] - y[0] || x[1] - y[1] || x[2] - y[2]);
  const salida: [number, number, number][] = [];
  let [i1, j1, k1] = [0, 0, 0];
  for (const [i2, j2, k2] of encontrados) {
    if (i1 + k1 === i2 && j1 + k1 === j2) k1 += k2;
    else { if (k1) salida.push([i1, j1, k1]); [i1, j1, k1] = [i2, j2, k2]; }
  }
  if (k1) salida.push([i1, j1, k1]);
  salida.push([a.length, b.length, 0]);
  return salida;
}

export function diferencias(a: string, b: string): Tramo[] {
  const ta = tokens(a), tb = tokens(b);
  const salida: Tramo[] = [];
  let i = 0, j = 0;
  for (const [ai, bj, size] of bloques(ta, tb)) {
    if (i < ai) salida.push({ tipo: "quitado", texto: ta.slice(i, ai).join("") });
    if (j < bj) salida.push({ tipo: "agregado", texto: tb.slice(j, bj).join("") });
    i = ai + size; j = bj + size;
    if (size) salida.push({ tipo: "igual", texto: ta.slice(ai, i).join("") });
  }
  return salida;
}

export function resumen(d: Tramo[]) {
  const contar = (t: string) => d.filter((x) => x.tipo === t).reduce((s, x) => s + (x.texto.match(/\S+/g)?.length ?? 0), 0);
  return { agregadas: contar("agregado"), quitadas: contar("quitado") };
}
