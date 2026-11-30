/** La copia en TypeScript del motor debe dar exactamente lo mismo que Python (data/paridad.json). */
import paridad from "@datos/paridad.json";
import * as comparar from "./comparar";
import { extraer } from "./extraccion";
import { generar } from "./generar";
import * as letras from "./letras";
import { revisar } from "./revision";

const P: any = paridad;

test("números en letra", () => {
  for (const [n, [normal, apoc]] of Object.entries<[string, string]>(P.numeros)) {
    expect(letras.numero(+n)).toBe(normal);
    expect(letras.numero(+n, true)).toBe(apoc);
  }
});

test("fechas, horas y duraciones", () => {
  for (const [f, t] of Object.entries<string>(P.fechas)) expect(letras.fecha(letras.leerFecha(f)!)).toBe(t);
  for (const [hm, t] of Object.entries<string>(P.horas)) { const [h, m] = hm.split(":").map(Number); expect(letras.hora(h, m)).toBe(t); }
  for (const [n, t] of Object.entries<string>(P.duraciones)) expect(letras.duracion(+n)).toBe(t);
});

test("cada machote, cada variante, cada caso: mismo texto, faltantes y revisión", () => {
  expect(P.generar.length).toBeGreaterThan(25);
  for (const c of P.generar) {
    const m = P.machotes.find((x: any) => x.clave === c.machote);
    const salida = generar(m, P.parciales, c.respuestas, c.firmante, c.juzgado, c.escrito, undefined, P.hoy);
    expect(salida.length).toBe(c.salida.length);
    salida.forEach((b, i) => {
      const esperado = c.salida[i];
      expect(b.variante).toBe(esperado.variante);
      expect(b.texto, `${c.machote}/${b.variante}`).toBe(esperado.texto);
      expect(b.faltantes, `${c.machote}/${b.variante}`).toEqual(esperado.faltantes);
      expect(b.hallazgos, `${c.machote}/${b.variante}`).toEqual(esperado.hallazgos);
    });
  }
});

test("revisión", () => {
  for (const c of P.revision) expect(revisar(c.texto, c.ctx)).toEqual(c.salida);
});

test("extracción de escritos", () => {
  for (const c of P.extraccion) expect(extraer(c.texto)).toEqual(c.salida);
});

test("diferencias palabra por palabra", () => {
  for (const c of P.comparar) {
    expect(comparar.diferencias(c.a, c.b)).toEqual(c.salida);
    expect(comparar.resumen(comparar.diferencias(c.a, c.b))).toEqual(c.resumen);
  }
});
