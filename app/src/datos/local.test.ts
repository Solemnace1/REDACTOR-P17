import path from "node:path";
import { RepositorioLocal } from "./local";
import { RepositorioServidor } from "./servidor";
import { ErrorDatos } from "./tipos";

const WASM = path.resolve(__dirname, "../../node_modules/sql.js/dist/sql-wasm.wasm");
const abrir = (bytes?: Uint8Array) => RepositorioLocal.abrir({ persistir: false, wasm: WASM, bytes: bytes ?? null });

const RESP = {
  causa: "1067/2026", fecha_acuerdo: "2026-11-20", fecha_recepcion: "2026-11-19", hora_recepcion: "10:34", oficio: "CDP/1/2026",
  coordinador: [{ nombre: "Laura Méndez Ríos", genero: "f" }], defensor: [{ nombre: "Mariana López Fierro", genero: "f", correo: "ml@ejemplo.mx" }],
  imputados: [{ nombre: "Juan Pérez Soto", genero: "m", domicilio: "calle Uno" }], delito: "fraude",
  mp: [{ nombre: "Isabel Morales Cano", genero: "f", correo: "mp@ejemplo.mx" }], iniciales: "ejr",
};

async function falla(p: Promise<unknown>, codigo: string) {
  await expect(p).rejects.toSatisfy((e: unknown) => e instanceof ErrorDatos && e.codigo === codigo);
}

test("flujo completo en la base local", async () => {
  const r = await abrir();
  const machotes = await r.machotes();
  expect(machotes).toHaveLength(13);
  const m = machotes.find((x) => x.clave === "designacion_defensor")!;
  const jueza = await r.guardarFirmante({ nombre: "Lizbeth Chávez Jurado", genero: "f", cargo: "Jueza de Control",
    diseno: { fuente: "Garamond", interlineado: 1.5 } as any });
  expect(jueza.diseno.fuente).toBe("Garamond");
  expect(jueza.diseno.tamano).toBe(12);

  await falla(r.crearProyecto({ machote_id: m.id, firmante_id: null, respuestas: {}, escrito: null }), "validacion");
  let p = await r.crearProyecto({ machote_id: m.id, firmante_id: jueza.id, respuestas: RESP, escrito: null });
  expect(p.borradores.map((b) => b.variante)).toEqual(["estandar", "breve", "requerimiento"]);
  expect(p.diseno_efectivo.fuente).toBe("Garamond");
  expect(p.borradores[0].texto).toContain("JUAN PÉREZ SOTO");

  await falla(r.aprobar(p.id, p.version), "sin_variante");
  p = await r.elegir(p.id, "estandar", p.version);
  await falla(r.elegir(p.id, "breve", p.version - 1), "conflicto_version");
  p = await r.editarBorrador(p.id, "estandar", p.borradores[0].texto.replace("Téngase", "Se tiene"), p.version);
  expect(p.borradores[0].numero).toBe(2);
  expect(await r.historial(p.id, "estandar")).toHaveLength(2);

  // Fecha imposible → no se puede terminar
  p = await r.cambiarProyecto(p.id, { respuestas: { ...RESP, fecha_acuerdo: "2026-11-01" } }, p.version);
  await falla(r.aprobar(p.id, p.version, true), "revision_con_errores");
  p = await r.cambiarProyecto(p.id, { respuestas: RESP }, p.version);
  try { p = await r.aprobar(p.id, p.version); } catch (e) { expect((e as ErrorDatos).codigo).toBe("revision_con_avisos"); p = await r.aprobar(p.id, p.version, true); }
  expect(p.estado).toBe("aprobado");
  expect(p.texto_final).toBeTruthy();
  await falla(r.editarBorrador(p.id, "estandar", "x", p.version), "no_editable");
  p = await r.cambiarProyecto(p.id, { diseno: { fuente: "Calibri" } as any }, p.version);
  expect(p.diseno_efectivo.fuente).toBe("Calibri");
  await falla(r.devolver(p.id, p.version, ""), "validacion");
  p = await r.devolver(p.id, p.version, "Corregir la hora");
  expect(p.estado).toBe("devuelto");
  expect(p.comentarios[0].texto).toBe("Corregir la hora");

  const panel = await r.panel();
  expect(panel.por_estado.devuelto).toBe(1);
  expect(await r.proyectos({ q: "1067" })).toHaveLength(1);
  expect((await r.bitacora(p.id)).map((e) => e.accion)).toContain("aprobar");

  // Respaldo e importación
  const respaldo = await r.exportar();
  await r.eliminar(p.id);
  expect(await r.proyectos()).toHaveLength(0);
  const otra = await abrir(respaldo);
  expect(await otra.proyectos()).toHaveLength(1);
  await falla(otra.importar(new Uint8Array([1, 2, 3])), "respaldo_invalido");
});

test("machotes y bloques comunes se validan", async () => {
  const r = await abrir();
  const [m] = await r.machotes();
  await falla(r.guardarMachote({ ...m, variantes: [{ ...m.variantes[0], plantilla: "{{#si x}}" }] }), "plantilla_invalida");
  await falla(r.guardarMachote({ ...m, preguntas: [{ id: "a b", tipo: "texto", etiqueta: "X" }] }), "pregunta_invalida");
  const nuevo = await r.guardarMachote({ ...m, nombre: "Copia" });
  expect(nuevo.version).toBe(m.version + 1);
  const par = await r.parciales();
  await falla(r.guardarParciales({ ...par.bloques, firma: "{{>nada}}" }, par.version), "plantilla_invalida");
  expect((await r.guardarParciales({ ...par.bloques, firma: "Firma." }, par.version)).version).toBe(2);
  expect((await r.guardarJuzgado({ ciudad: "DELICIAS, CHIHUAHUA" })).ciudad).toBe("DELICIAS, CHIHUAHUA");
  await falla(r.guardarJuzgado({ ciudad: " " }), "validacion");
});

test("el conector del servidor habla con la API y traduce errores", async () => {
  const llamadas: string[] = [];
  const falso = (async (url: string, init?: RequestInit) => {
    llamadas.push(`${init?.method ?? "GET"} ${url}`);
    if (url.endsWith("/salud")) return new Response(JSON.stringify({ servicio: "redactor-p17", version: "1.0.0" }));
    if (url.endsWith("/auth/login")) return new Response(JSON.stringify({ access_token: "t" }));
    if (url.endsWith("/auth/refresh")) return new Response("{}", { status: 401 });
    if (url.includes("/proyectos/x")) return new Response(JSON.stringify({ codigo: "no_encontrado", mensaje: "No encontrado." }), { status: 404 });
    if (url.endsWith("/api/v1/juzgado")) return new Response(JSON.stringify({ nombre: "J", ciudad: "C", domicilio: null }));
    return new Response("{}", { status: 401 });
  }) as typeof fetch;
  expect(await RepositorioServidor.probar("https://juzgado.ejemplo/", falso)).toContain("1.0.0");
  const s = new RepositorioServidor({ url: "https://juzgado.ejemplo", correo: "a@b.mx" }, falso);
  await s.entrar("x");
  expect(s.conectado).toBe(true);
  expect((await s.juzgado()).ciudad).toBe("C");
  await falla(s.proyecto("x"), "no_encontrado");
  await falla(s.panel(), "no_autenticado");
  expect(llamadas).toContain("POST https://juzgado.ejemplo/api/v1/auth/refresh");
  await falla(RepositorioServidor.probar("https://otro", (async () => { throw new Error("red"); }) as any), "sin_conexion");
});
