/** Conector local: una base SQLite (sql.js) que vive en este equipo. Repite las reglas del servidor
 *  (flujo de estados, versiones, revisión antes de aprobar) para que cambiar de conector no
 *  cambie el comportamiento. */
import type { Database, SqlJsStatic } from "sql.js";
import base from "@datos/machotes.json";
import { DISENO_BASE, normalizar, type Diseno } from "@/motor/diseno";
import { faltanRequeridas, generar, revisarTexto } from "@/motor/generar";
import { validar, ErrorPlantilla } from "@/motor/plantillas";
import type { Machote } from "@/motor/tipos";
import * as almacen from "./almacen";
import {
  ErrorDatos, type Borrador, type Estado, type Evento, type Firmante, type Juzgado, type NuevoProyecto, type Panel, type Perfil, type Proyecto,
  type ProyectoResumen, type Repositorio,
} from "./tipos";

const ESQUEMA = `
CREATE TABLE IF NOT EXISTS ajustes (clave TEXT PRIMARY KEY, valor TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS firmantes (id TEXT PRIMARY KEY, datos TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS machotes (id TEXT PRIMARY KEY, datos TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS proyectos (id TEXT PRIMARY KEY, causa TEXT NOT NULL, estado TEXT NOT NULL, actualizado TEXT NOT NULL,
  eliminado INTEGER NOT NULL DEFAULT 0, datos TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS ix_proyectos_act ON proyectos (actualizado);
CREATE TABLE IF NOT EXISTS borradores (id TEXT PRIMARY KEY, proyecto_id TEXT NOT NULL, variante TEXT NOT NULL, numero INTEGER NOT NULL,
  texto TEXT NOT NULL, origen TEXT NOT NULL, creado TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS ix_borradores_p ON borradores (proyecto_id, variante, numero);
CREATE TABLE IF NOT EXISTS comentarios (id TEXT PRIMARY KEY, proyecto_id TEXT NOT NULL, texto TEXT NOT NULL, autor TEXT NOT NULL, creado TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS bitacora (id TEXT PRIMARY KEY, accion TEXT NOT NULL, entidad TEXT NOT NULL, entidad_id TEXT, proyecto_id TEXT,
  detalle TEXT NOT NULL, creado TEXT NOT NULL);
CREATE TRIGGER IF NOT EXISTS bitacora_inmutable BEFORE UPDATE ON bitacora BEGIN SELECT RAISE(ABORT, 'La bitácora es de solo inserción'); END;
`;
const VERSION_ESQUEMA = "1";

const uid = () => (globalThis.crypto?.randomUUID?.() ?? `${Date.now().toString(36)}-${Math.random().toString(36).slice(2)}`);
const ahora = () => new Date().toISOString();

interface ProyectoGuardado {
  id: string; machote_id: string; firmante_id: string | null; causa: string; titulo: string; respuestas: Record<string, any>; escrito: string | null;
  estado: Estado; variante_elegida: string | null; texto_final: string | null; diseno: Diseno | null; version: number; creado_en: string;
  actualizado_en: string; aprobado_en: string | null;
}

let sqlPromesa: Promise<SqlJsStatic> | null = null;
async function cargarSql(wasm?: string): Promise<SqlJsStatic> {
  if (!sqlPromesa) {
    sqlPromesa = (async () => {
      const init = (await import("sql.js")).default;
      if (wasm) return init({ locateFile: () => wasm });
      // En la demo de un solo HTML el wasm queda incrustado como data: (assetsInlineLimit); en el programa, como archivo.
      const url = (await import("sql.js/dist/sql-wasm.wasm?url")).default;
      return init({ locateFile: () => url });
    })();
  }
  return sqlPromesa;
}

export class RepositorioLocal implements Repositorio {
  readonly tipo = "local" as const;
  readonly descripcion = "Este equipo";
  /** true si el navegador no deja guardar: todo funciona, pero se pierde al cerrar. */
  soloMemoria = false;
  private constructor(private db: Database, private persistir: boolean) {}

  static async abrir(opciones: { bytes?: Uint8Array | null; persistir?: boolean; wasm?: string } = {}): Promise<RepositorioLocal> {
    const SQL = await cargarSql(opciones.wasm);
    const persistir = opciones.persistir ?? true;
    let bytes: Uint8Array | null = null, memoria = false;
    if (opciones.bytes !== undefined) bytes = opciones.bytes;
    else if (persistir) {
      try { bytes = await almacen.leer(); }
      catch { memoria = true; }
    }
    const r = new RepositorioLocal(bytes ? new SQL.Database(bytes) : new SQL.Database(), persistir && !memoria);
    r.soloMemoria = memoria;
    r.db.exec(ESQUEMA);
    r.inicializar();
    await r.guardar();
    return r;
  }

  // ------------------------------------------------------------ utilidades

  private filas<T = any>(sql: string, p: any[] = []): T[] {
    const st = this.db.prepare(sql);
    st.bind(p);
    const salida: T[] = [];
    while (st.step()) salida.push(st.getAsObject() as T);
    st.free();
    return salida;
  }

  private ajuste<T>(clave: string, def: T): T {
    const f = this.filas<{ valor: string }>("SELECT valor FROM ajustes WHERE clave = ?", [clave])[0];
    return f ? JSON.parse(f.valor) : def;
  }

  private ponerAjuste(clave: string, valor: unknown) {
    this.db.run("INSERT INTO ajustes (clave, valor) VALUES (?, ?) ON CONFLICT(clave) DO UPDATE SET valor = excluded.valor", [clave, JSON.stringify(valor)]);
  }

  private async guardar() {
    if (!this.persistir) return;
    try { await almacen.guardar(this.db.export()); }
    catch { this.persistir = false; this.soloMemoria = true; }
  }

  private registrar(accion: string, entidad: string, entidadId: string | null, proyectoId: string | null, detalle: Record<string, any> = {}) {
    this.db.run("INSERT INTO bitacora (id, accion, entidad, entidad_id, proyecto_id, detalle, creado) VALUES (?, ?, ?, ?, ?, ?, ?)",
      [uid(), accion, entidad, entidadId, proyectoId, JSON.stringify(detalle), ahora()]);
  }

  private inicializar() {
    if (this.ajuste("esquema", null) === null) {
      this.ponerAjuste("esquema", VERSION_ESQUEMA);
      this.ponerAjuste("juzgado", { nombre: "Juzgado de Control", ciudad: "CHIHUAHUA, CHIHUAHUA", domicilio: null } satisfies Juzgado);
      this.ponerAjuste("perfil", { nombre: "", iniciales: "", rol: "titular" } satisfies Perfil);
      this.ponerAjuste("parciales", { bloques: (base as any).parciales, version: 1 });
      for (const m of (base as any).machotes) {
        const id = uid();
        this.db.run("INSERT INTO machotes (id, datos) VALUES (?, ?)", [id, JSON.stringify({ ...m, id, activo: true, version: 1 })]);
      }
    }
  }

  private conflicto(actual: number, enviada: number) {
    if (actual !== enviada) throw new ErrorDatos("conflicto_version", "Este proyecto cambió en otra ventana. Vuelve a abrirlo.", { version_actual: actual });
  }

  // ------------------------------------------------------------ juzgado, perfil, firmantes

  async perfil(): Promise<Perfil> { return this.ajuste("perfil", { nombre: "", iniciales: "", rol: "titular" }); }

  async guardarPerfil(p: Partial<Perfil>): Promise<Perfil> {
    const nuevo = { ...(await this.perfil()), ...p, rol: "titular" as const };
    this.ponerAjuste("perfil", nuevo);
    await this.guardar();
    return nuevo;
  }

  async juzgado(): Promise<Juzgado> { return this.ajuste("juzgado", { nombre: "", ciudad: "CHIHUAHUA, CHIHUAHUA", domicilio: null }); }

  async guardarJuzgado(j: Partial<Juzgado>): Promise<Juzgado> {
    const nuevo = { ...(await this.juzgado()), ...j };
    if (!nuevo.ciudad?.trim()) throw new ErrorDatos("validacion", "Escribe la ciudad.");
    this.ponerAjuste("juzgado", nuevo);
    this.registrar("editar", "juzgado", null, null, j);
    await this.guardar();
    return nuevo;
  }

  async firmantes(): Promise<Firmante[]> {
    return this.filas<{ datos: string }>("SELECT datos FROM firmantes").map((f) => JSON.parse(f.datos) as Firmante)
      .sort((a, b) => a.nombre.localeCompare(b.nombre, "es"));
  }

  async guardarFirmante(f: Omit<Firmante, "id" | "version" | "activo"> & { id?: string; version?: number; activo?: boolean }): Promise<Firmante> {
    if (!f.nombre?.trim() || f.nombre.trim().length < 3) throw new ErrorDatos("validacion", "Escribe el nombre completo.");
    if (!f.cargo?.trim()) throw new ErrorDatos("validacion", "Escribe el cargo.");
    let nuevo: Firmante;
    if (f.id) {
      const actual = (await this.firmantes()).find((x) => x.id === f.id);
      if (!actual) throw new ErrorDatos("no_encontrado", "No encontrado.");
      this.conflicto(actual.version, f.version ?? actual.version);
      nuevo = { ...actual, ...f, diseno: normalizar(f.diseno), version: actual.version + 1 } as Firmante;
      this.db.run("UPDATE firmantes SET datos = ? WHERE id = ?", [JSON.stringify(nuevo), f.id]);
    } else {
      nuevo = { id: uid(), nombre: f.nombre.trim(), genero: f.genero, cargo: f.cargo.trim(), diseno: normalizar(f.diseno), activo: true, version: 1 };
      this.db.run("INSERT INTO firmantes (id, datos) VALUES (?, ?)", [nuevo.id, JSON.stringify(nuevo)]);
    }
    this.registrar(f.id ? "editar" : "crear", "firmante", nuevo.id, null, { nombre: nuevo.nombre });
    await this.guardar();
    return nuevo;
  }

  // ------------------------------------------------------------ machotes

  async machotes(todos = false): Promise<Machote[]> {
    return this.filas<{ datos: string }>("SELECT datos FROM machotes").map((f) => JSON.parse(f.datos) as Machote)
      .filter((m) => todos || m.activo).sort((a, b) => a.nombre.localeCompare(b.nombre, "es"));
  }

  private async machote(id: string): Promise<Machote> {
    const m = (await this.machotes(true)).find((x) => x.id === id);
    if (!m) throw new ErrorDatos("no_encontrado", "Ese tipo de acuerdo ya no existe.");
    return m;
  }

  async guardarMachote(m: Omit<Machote, "id" | "version"> & { id?: string; version?: number }): Promise<Machote> {
    const { bloques } = await this.parciales();
    const ids = new Set<string>();
    for (const p of m.preguntas) {
      if (!/^[A-Za-z0-9_]+$/.test(p.id ?? "") || ids.has(p.id)) throw new ErrorDatos("pregunta_invalida", `Pregunta con id inválido o repetido: ${p.id}`);
      ids.add(p.id);
    }
    if (!m.variantes.length) throw new ErrorDatos("validacion", "Hace falta al menos un borrador.");
    for (const v of m.variantes) {
      try { validar(v.plantilla, bloques); validar(v.rubro ?? "", bloques); }
      catch (e) { if (e instanceof ErrorPlantilla) throw new ErrorDatos("plantilla_invalida", `Borrador «${v.nombre}»: ${e.message}`); throw e; }
    }
    let nuevo: Machote;
    if (m.id) {
      const actual = await this.machote(m.id);
      this.conflicto(actual.version, m.version ?? actual.version);
      nuevo = { ...actual, ...m, id: actual.id, version: actual.version + 1 };
      this.db.run("UPDATE machotes SET datos = ? WHERE id = ?", [JSON.stringify(nuevo), m.id]);
    } else {
      nuevo = { ...m, id: uid(), version: 1, activo: m.activo ?? true } as Machote;
      this.db.run("INSERT INTO machotes (id, datos) VALUES (?, ?)", [nuevo.id, JSON.stringify(nuevo)]);
    }
    this.registrar(m.id ? "editar" : "crear", "machote", nuevo.id, null, { nombre: nuevo.nombre });
    await this.guardar();
    return nuevo;
  }

  async parciales() { return this.ajuste("parciales", { bloques: (base as any).parciales as Record<string, string>, version: 1 }); }

  async guardarParciales(bloques: Record<string, string>, version: number) {
    const actual = await this.parciales();
    this.conflicto(actual.version, version);
    try { for (const t of Object.values(bloques)) validar(t, bloques); }
    catch (e) { if (e instanceof ErrorPlantilla) throw new ErrorDatos("plantilla_invalida", e.message); throw e; }
    const nuevo = { bloques, version: actual.version + 1 };
    this.ponerAjuste("parciales", nuevo);
    this.registrar("editar", "parciales", null, null, { bloques: Object.keys(bloques) });
    await this.guardar();
    return nuevo;
  }

  // ------------------------------------------------------------ proyectos

  private leerProyecto(id: string): ProyectoGuardado {
    const f = this.filas<{ datos: string }>("SELECT datos FROM proyectos WHERE id = ? AND eliminado = 0", [id])[0];
    if (!f) throw new ErrorDatos("no_encontrado", "Ese proyecto no existe o fue eliminado.");
    return JSON.parse(f.datos);
  }

  private escribirProyecto(p: ProyectoGuardado) {
    this.db.run(`INSERT INTO proyectos (id, causa, estado, actualizado, datos) VALUES (?, ?, ?, ?, ?)
      ON CONFLICT(id) DO UPDATE SET causa = excluded.causa, estado = excluded.estado, actualizado = excluded.actualizado, datos = excluded.datos`,
      [p.id, p.causa, p.estado, p.actualizado_en, JSON.stringify(p)]);
  }

  private ultimos(pid: string): Map<string, { variante: string; numero: number; texto: string; origen: string; creado: string }> {
    const m = new Map();
    for (const b of this.filas("SELECT variante, numero, texto, origen, creado FROM borradores WHERE proyecto_id = ? ORDER BY variante, numero", [pid]))
      m.set(b.variante, b);
    return m;
  }

  private async contexto(p: ProyectoGuardado) {
    const m = await this.machote(p.machote_id);
    const f = p.firmante_id ? (await this.firmantes()).find((x) => x.id === p.firmante_id) ?? null : null;
    const j = await this.juzgado();
    return { m, f, juzgado: { ciudad: j.ciudad, domicilio_tribunal: j.domicilio }, parciales: (await this.parciales()).bloques };
  }

  private async generarBorradores(p: ProyectoGuardado) {
    const { m, f, juzgado, parciales } = await this.contexto(p);
    const previos = this.ultimos(p.id);
    for (const b of generar(m, parciales, p.respuestas, f, juzgado, p.escrito)) {
      const previo = previos.get(b.variante);
      if (previo && previo.texto === b.texto) continue;
      this.db.run("INSERT INTO borradores (id, proyecto_id, variante, numero, texto, origen, creado) VALUES (?, ?, ?, ?, ?, 'generado', ?)",
        [uid(), p.id, b.variante, previo ? previo.numero + 1 : 1, b.texto, ahora()]);
    }
  }

  private resumen(p: ProyectoGuardado, m: Machote | undefined, f: Firmante | undefined): ProyectoResumen {
    return { id: p.id, causa: p.causa, titulo: p.titulo, machote_nombre: m?.nombre ?? "—", estado: p.estado, variante_elegida: p.variante_elegida,
      firmante_nombre: f?.nombre ?? null, actualizado_en: p.actualizado_en, version: p.version };
  }

  private async salida(p: ProyectoGuardado): Promise<Proyecto> {
    const { m, f } = await this.contexto(p);
    const nombres = Object.fromEntries(m.variantes.map((v) => [v.clave, v.nombre]));
    const orden = m.variantes.map((v) => v.clave);
    const posicion = (k: string) => (orden.includes(k) ? orden.indexOf(k) : 99);
    const borradores: Borrador[] = [...this.ultimos(p.id).values()].map((b) => ({
      variante: b.variante, nombre: nombres[b.variante] ?? b.variante, numero: b.numero, origen: b.origen as Borrador["origen"], texto: b.texto,
      faltantes: [...new Set([...b.texto.matchAll(/\[([A-ZÁÉÍÓÚÑ ()]{3,})\]/g)].map((x) => x[1]))].sort(),
      hallazgos: revisarTexto(m.preguntas, p.respuestas, f, b.texto, p.escrito), creado_en: b.creado,
    })).sort((a, b) => posicion(a.variante) - posicion(b.variante));
    const comentarios = this.filas("SELECT id, texto, autor, creado FROM comentarios WHERE proyecto_id = ? ORDER BY creado", [p.id])
      .map((c) => ({ id: c.id, texto: c.texto, autor_nombre: c.autor, creado_en: c.creado }));
    return {
      ...this.resumen(p, m, f ?? undefined), machote_id: p.machote_id, firmante_id: p.firmante_id, respuestas: p.respuestas, escrito: p.escrito,
      texto_final: p.texto_final, diseno: p.diseno, diseno_efectivo: normalizar(p.diseno ?? f?.diseno ?? DISENO_BASE), borradores, comentarios,
      aprobado_en: p.aprobado_en,
    };
  }

  private titulo(m: Machote, r: Record<string, any>) {
    const nombres = (r.imputados || []).map((x: any) => x?.nombre).filter(Boolean).join(", ");
    return `${m.nombre}${nombres ? " — " + nombres : ""}`.slice(0, 300);
  }

  private editable(p: ProyectoGuardado) {
    if (p.estado === "aprobado") throw new ErrorDatos("no_editable", "Este acuerdo ya está terminado. Reábrelo para corregirlo.");
    if (p.estado === "en_revision") throw new ErrorDatos("no_editable", "Este acuerdo está en revisión; no se puede editar.");
  }

  private async tocar(p: ProyectoGuardado, accion: string, detalle: Record<string, any> = {}): Promise<Proyecto> {
    p.version += 1;
    p.actualizado_en = ahora();
    this.escribirProyecto(p);
    this.registrar(accion, "proyecto", p.id, p.id, detalle);
    await this.guardar();
    return this.salida(p);
  }

  async panel(): Promise<Panel> {
    const todos = await this.proyectos();
    const por_estado = { borrador: 0, en_revision: 0, devuelto: 0, aprobado: 0 } as Record<Estado, number>;
    for (const p of todos) por_estado[p.estado]++;
    return { por_estado, recientes: todos.slice(0, 10), pendientes_revision: todos.filter((p) => p.estado === "en_revision"),
      devueltos: todos.filter((p) => p.estado === "devuelto") };
  }

  async proyectos(filtro: { estado?: Estado; q?: string } = {}): Promise<ProyectoResumen[]> {
    const ms = new Map((await this.machotes(true)).map((m) => [m.id, m]));
    const fs = new Map((await this.firmantes()).map((f) => [f.id, f]));
    const q = filtro.q?.trim().toLowerCase();
    return this.filas<{ datos: string }>("SELECT datos FROM proyectos WHERE eliminado = 0 ORDER BY actualizado DESC")
      .map((f) => JSON.parse(f.datos) as ProyectoGuardado)
      .filter((p) => (!filtro.estado || p.estado === filtro.estado) && (!q || p.causa.toLowerCase().includes(q) || p.titulo.toLowerCase().includes(q)))
      .map((p) => this.resumen(p, ms.get(p.machote_id), p.firmante_id ? fs.get(p.firmante_id) : undefined));
  }

  async proyecto(id: string) { return this.salida(this.leerProyecto(id)); }

  async crearProyecto(d: NuevoProyecto): Promise<Proyecto> {
    const m = await this.machote(d.machote_id);
    if (!String(d.respuestas.causa ?? "").trim()) throw new ErrorDatos("validacion", "Falta la causa penal.", { faltan: faltanRequeridas(m.preguntas, d.respuestas) });
    if (d.firmante_id && !(await this.firmantes()).some((f) => f.id === d.firmante_id)) throw new ErrorDatos("no_encontrado", "Ese juez no existe.");
    const t = ahora();
    const p: ProyectoGuardado = { id: uid(), machote_id: m.id, firmante_id: d.firmante_id || null, causa: String(d.respuestas.causa).trim().slice(0, 60),
      titulo: this.titulo(m, d.respuestas), respuestas: d.respuestas, escrito: d.escrito || null, estado: "borrador", variante_elegida: null,
      texto_final: null, diseno: null, version: 0, creado_en: t, actualizado_en: t, aprobado_en: null };
    await this.generarBorradores(p);
    return this.tocar(p, "crear", { machote: m.nombre, causa: p.causa });
  }

  async cambiarProyecto(id: string, cambios: { respuestas?: Record<string, any>; firmante_id?: string | null; escrito?: string | null; diseno?: Diseno | null },
    version: number): Promise<Proyecto> {
    const p = this.leerProyecto(id);
    const claves = Object.keys(cambios);
    if (claves.some((k) => k !== "diseno")) this.editable(p);
    this.conflicto(p.version, version);
    if (cambios.respuestas) {
      const m = await this.machote(p.machote_id);
      p.respuestas = cambios.respuestas;
      p.causa = String(cambios.respuestas.causa || p.causa).trim().slice(0, 60);
      p.titulo = this.titulo(m, cambios.respuestas);
    }
    if ("escrito" in cambios) p.escrito = cambios.escrito || null;
    if ("firmante_id" in cambios) p.firmante_id = cambios.firmante_id || null;
    if ("diseno" in cambios) p.diseno = cambios.diseno ? normalizar(cambios.diseno) : null;
    if (claves.some((k) => ["respuestas", "firmante_id", "escrito"].includes(k))) {
      await this.generarBorradores(p);
      if (p.estado === "devuelto") p.estado = "borrador";
    }
    return this.tocar(p, "editar", { campos: claves.sort() });
  }

  async editarBorrador(id: string, variante: string, texto: string, version: number) {
    const p = this.leerProyecto(id);
    this.editable(p);
    this.conflicto(p.version, version);
    const previo = this.ultimos(id).get(variante);
    if (!previo) throw new ErrorDatos("no_encontrado", "Ese borrador no existe.");
    if (!texto.trim()) throw new ErrorDatos("validacion", "El borrador no puede quedar vacío.");
    if (previo.texto !== texto)
      this.db.run("INSERT INTO borradores (id, proyecto_id, variante, numero, texto, origen, creado) VALUES (?, ?, ?, ?, ?, 'editado', ?)",
        [uid(), id, variante, previo.numero + 1, texto, ahora()]);
    return this.tocar(p, "editar_borrador", { variante });
  }

  async historial(id: string, variante: string): Promise<Borrador[]> {
    this.leerProyecto(id);
    return this.filas("SELECT variante, numero, texto, origen, creado FROM borradores WHERE proyecto_id = ? AND variante = ? ORDER BY numero DESC", [id, variante])
      .map((b) => ({ variante: b.variante, nombre: b.variante, numero: b.numero, origen: b.origen, texto: b.texto, faltantes: [], hallazgos: [], creado_en: b.creado }));
  }

  async elegir(id: string, variante: string, version: number) {
    const p = this.leerProyecto(id);
    this.editable(p);
    if (!this.ultimos(id).has(variante)) throw new ErrorDatos("no_encontrado", "Ese borrador no existe.");
    this.conflicto(p.version, version);
    p.variante_elegida = variante;
    return this.tocar(p, "elegir_variante", { variante });
  }

  private comentar_(p: ProyectoGuardado, texto?: string, autor = "Yo") {
    if (texto?.trim()) this.db.run("INSERT INTO comentarios (id, proyecto_id, texto, autor, creado) VALUES (?, ?, ?, ?, ?)", [uid(), p.id, texto.trim(), autor, ahora()]);
  }

  private textoElegido(p: ProyectoGuardado): string {
    if (!p.variante_elegida) throw new ErrorDatos("sin_variante", "Primero elige cuál borrador vas a usar.");
    return this.ultimos(p.id).get(p.variante_elegida)!.texto;
  }

  async enviar(id: string, version: number, comentario?: string) {
    const p = this.leerProyecto(id);
    if (!["borrador", "devuelto"].includes(p.estado)) throw new ErrorDatos("estado_invalido", "Solo se envía a revisión un borrador.");
    this.textoElegido(p);
    this.conflicto(p.version, version);
    p.estado = "en_revision";
    this.comentar_(p, comentario, (await this.perfil()).nombre || "Yo");
    return this.tocar(p, "enviar_revision");
  }

  async aprobar(id: string, version: number, aceptarAvisos = false, comentario?: string) {
    const p = this.leerProyecto(id);
    if (p.estado === "aprobado") throw new ErrorDatos("estado_invalido", "Ya está terminado.");
    const texto = this.textoElegido(p);
    const { m, f } = await this.contexto(p);
    const hs = revisarTexto(m.preguntas, p.respuestas, f, texto, p.escrito);
    const errores = hs.filter((h) => h.nivel === "error"), avisos = hs.filter((h) => h.nivel === "aviso");
    if (errores.length) throw new ErrorDatos("revision_con_errores", "El borrador tiene errores que corregir antes de terminarlo.", errores);
    if (avisos.length && !aceptarAvisos) throw new ErrorDatos("revision_con_avisos", "Revisa los avisos y confirma.", avisos);
    if (!p.firmante_id) throw new ErrorDatos("sin_firmante", "Elige quién firma antes de terminar.");
    this.conflicto(p.version, version);
    Object.assign(p, { estado: "aprobado", texto_final: texto, aprobado_en: ahora() });
    this.comentar_(p, comentario, (await this.perfil()).nombre || "Yo");
    return this.tocar(p, "aprobar", { variante: p.variante_elegida, avisos_aceptados: avisos.length });
  }

  async devolver(id: string, version: number, comentario: string) {
    const p = this.leerProyecto(id);
    if (!["en_revision", "aprobado"].includes(p.estado)) throw new ErrorDatos("estado_invalido", "Solo se reabre un acuerdo en revisión o terminado.");
    if (!comentario?.trim()) throw new ErrorDatos("validacion", "Escribe qué hay que corregir.");
    this.conflicto(p.version, version);
    Object.assign(p, { estado: "devuelto", texto_final: null, aprobado_en: null });
    this.comentar_(p, comentario, (await this.perfil()).nombre || "Yo");
    return this.tocar(p, "devolver");
  }

  async comentar(id: string, texto: string) {
    const p = this.leerProyecto(id);
    this.comentar_(p, texto, (await this.perfil()).nombre || "Yo");
    await this.guardar();
    return this.salida(p);
  }

  async eliminar(id: string) {
    this.leerProyecto(id);
    this.db.run("UPDATE proyectos SET eliminado = 1 WHERE id = ?", [id]);
    this.registrar("eliminar", "proyecto", id, id);
    await this.guardar();
  }

  async bitacora(proyectoId?: string): Promise<Evento[]> {
    const sql = "SELECT id, accion, entidad, detalle, creado FROM bitacora" + (proyectoId ? " WHERE proyecto_id = ?" : "") + " ORDER BY creado DESC LIMIT 500";
    return this.filas(sql, proyectoId ? [proyectoId] : []).map((e) => ({ id: e.id, accion: e.accion, entidad: e.entidad, detalle: JSON.parse(e.detalle),
      creado_en: e.creado }));
  }

  async exportar(): Promise<Uint8Array> { return this.db.export(); }

  async importar(bytes: Uint8Array): Promise<void> {
    const SQL = await cargarSql();
    const prueba = new SQL.Database(bytes);
    try { prueba.exec("SELECT count(*) FROM proyectos; SELECT count(*) FROM machotes;"); }
    catch { prueba.close(); throw new ErrorDatos("respaldo_invalido", "Ese archivo no es un respaldo de Redactor P17."); }
    this.db.close();
    this.db = prueba;
    this.db.exec(ESQUEMA);
    this.registrar("importar_respaldo", "base", null, null);
    await this.guardar();
  }
}
