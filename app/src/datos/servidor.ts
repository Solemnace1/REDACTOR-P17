/** Conector "Servidor P17": la misma interfaz, pero contra el servidor central del juzgado
 *  (backend/ de este repositorio, con PostgreSQL). Queda listo aunque por ahora no se use. */
import type { Diseno } from "@/motor/diseno";
import type { Machote } from "@/motor/tipos";
import { ErrorDatos, type Estado, type Evento, type Firmante, type Juzgado, type NuevoProyecto, type Panel, type Perfil, type Proyecto,
  type ProyectoResumen, type Repositorio } from "./tipos";

export interface Conexion { url: string; correo: string }

export class RepositorioServidor implements Repositorio {
  readonly tipo = "servidor" as const;
  private token: string | null = null;
  constructor(private conexion: Conexion, private fetcher: typeof fetch = (...a) => fetch(...a)) {}

  get descripcion() { return `Servidor del juzgado (${new URL(this.conexion.url).host})`; }
  private get api() { return this.conexion.url.replace(/\/+$/, "") + "/api/v1"; }

  async entrar(contrasena: string, codigo_totp?: string): Promise<void> {
    const r = await this.fetcher(`${this.api}/auth/login`, { method: "POST", credentials: "include", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ correo: this.conexion.correo, contrasena, codigo_totp: codigo_totp || null, recordarme: true }) });
    const d = await r.json().catch(() => ({}));
    if (!r.ok) throw new ErrorDatos(d.codigo ?? "error", d.mensaje ?? "No se pudo entrar al servidor.", d.detalle);
    this.token = d.access_token;
  }

  get conectado() { return !!this.token; }

  private async renovar(): Promise<boolean> {
    const r = await this.fetcher(`${this.api}/auth/refresh`, { method: "POST", credentials: "include" });
    if (!r.ok) return false;
    this.token = (await r.json()).access_token;
    return true;
  }

  private async pedir<T>(metodo: string, ruta: string, cuerpo?: unknown, crudo = false, reintento = true): Promise<T> {
    let r: Response;
    try {
      r = await this.fetcher(this.api + ruta, { method: metodo, credentials: "include",
        headers: { ...(this.token ? { Authorization: `Bearer ${this.token}` } : {}), ...(cuerpo !== undefined ? { "Content-Type": "application/json" } : {}) },
        body: cuerpo !== undefined ? JSON.stringify(cuerpo) : undefined });
    } catch {
      throw new ErrorDatos("sin_conexion", "No hay conexión con el servidor del juzgado. Revisa la red o cambia a «Este equipo» en Ajustes.");
    }
    if (r.status === 401 && reintento && (await this.renovar())) return this.pedir(metodo, ruta, cuerpo, crudo, false);
    if (r.status === 401) throw new ErrorDatos("no_autenticado", "Tu sesión en el servidor terminó. Vuelve a entrar en Ajustes → Conexión.");
    if (!r.ok) {
      const d = await r.json().catch(() => ({}));
      throw new ErrorDatos(d.codigo ?? "error", d.mensaje ?? `El servidor respondió ${r.status}.`, d.detalle);
    }
    if (crudo) return (await r.arrayBuffer()) as T;
    return (r.status === 204 ? undefined : await r.json()) as T;
  }

  async perfil(): Promise<Perfil> {
    const u = await this.pedir<any>("GET", "/auth/me");
    return { nombre: u.nombre_completo, iniciales: u.iniciales ?? "", rol: u.rol };
  }
  juzgado() { return this.pedir<Juzgado>("GET", "/juzgado"); }
  guardarJuzgado(j: Partial<Juzgado>) { return this.pedir<Juzgado>("PATCH", "/juzgado", j); }
  firmantes() { return this.pedir<Firmante[]>("GET", "/firmantes"); }
  guardarFirmante(f: Omit<Firmante, "id" | "version" | "activo"> & { id?: string; version?: number; activo?: boolean }) {
    const { id, ...resto } = f;
    return id ? this.pedir<Firmante>("PATCH", `/firmantes/${id}`, resto) : this.pedir<Firmante>("POST", "/firmantes", resto);
  }

  async machotes(todos = false): Promise<Machote[]> {
    const lista = await this.pedir<{ id: string }[]>("GET", `/machotes${todos ? "?todos=true" : ""}`);
    return Promise.all(lista.map((m) => this.pedir<Machote>("GET", `/machotes/${m.id}`)));
  }
  guardarMachote(m: Omit<Machote, "id" | "version"> & { id?: string; version?: number }) {
    const { id, ...resto } = m;
    return id ? this.pedir<Machote>("PATCH", `/machotes/${id}`, resto) : this.pedir<Machote>("POST", "/machotes", resto);
  }
  parciales() { return this.pedir<{ bloques: Record<string, string>; version: number }>("GET", "/parciales"); }
  guardarParciales(bloques: Record<string, string>, version: number) { return this.pedir<any>("PUT", "/parciales", { bloques, version }); }

  panel() { return this.pedir<Panel>("GET", "/proyectos/panel"); }
  async proyectos(f: { estado?: Estado; q?: string } = {}) {
    const q = new URLSearchParams({ limite: "100", ...(f.estado ? { estado: f.estado } : {}), ...(f.q ? { q: f.q } : {}) });
    return (await this.pedir<{ elementos: ProyectoResumen[] }>("GET", `/proyectos?${q}`)).elementos;
  }
  proyecto(id: string) { return this.pedir<Proyecto>("GET", `/proyectos/${id}`); }
  crearProyecto(d: NuevoProyecto) { return this.pedir<Proyecto>("POST", "/proyectos", d); }
  cambiarProyecto(id: string, cambios: { respuestas?: Record<string, any>; firmante_id?: string | null; escrito?: string | null; diseno?: Diseno | null },
    version: number) { return this.pedir<Proyecto>("PATCH", `/proyectos/${id}`, { ...cambios, version }); }
  editarBorrador(id: string, variante: string, texto: string, version: number) {
    return this.pedir<Proyecto>("POST", `/proyectos/${id}/borradores`, { variante, texto, version });
  }
  historial(id: string, variante: string) { return this.pedir<any[]>("GET", `/proyectos/${id}/borradores/${encodeURIComponent(variante)}/historial`); }
  elegir(id: string, variante: string, version: number) { return this.pedir<Proyecto>("POST", `/proyectos/${id}/elegir`, { variante, version }); }
  enviar(id: string, version: number, comentario?: string) { return this.pedir<Proyecto>("POST", `/proyectos/${id}/enviar`, { version, comentario }); }
  aprobar(id: string, version: number, aceptar_avisos = false, comentario?: string) {
    return this.pedir<Proyecto>("POST", `/proyectos/${id}/aprobar`, { version, aceptar_avisos, comentario });
  }
  devolver(id: string, version: number, comentario: string) { return this.pedir<Proyecto>("POST", `/proyectos/${id}/devolver`, { version, comentario }); }
  comentar(id: string, texto: string) { return this.pedir<Proyecto>("POST", `/proyectos/${id}/comentarios`, { texto }); }
  eliminar(id: string) { return this.pedir<void>("DELETE", `/proyectos/${id}`); }
  async bitacora(proyectoId?: string): Promise<Evento[]> {
    const ev = await this.pedir<any[]>("GET", `/auditoria${proyectoId ? `?proyecto_id=${proyectoId}` : ""}`);
    return ev.map((e) => ({ id: e.id, accion: e.accion, entidad: e.entidad, detalle: e.detalle, creado_en: e.creado_en }));
  }

  /** Prueba la conexión sin entrar: ¿responde un servidor de Redactor P17 en esa dirección? */
  static async probar(url: string, fetcher: typeof fetch = (...a) => fetch(...a)): Promise<string> {
    try {
      const r = await fetcher(url.replace(/\/+$/, "") + "/api/v1/salud");
      const d = await r.json();
      if (d.servicio !== "redactor-p17") throw new Error();
      return `Servidor Redactor P17 versión ${d.version}`;
    } catch {
      throw new ErrorDatos("sin_conexion", "En esa dirección no responde un servidor de Redactor P17.");
    }
  }
}
