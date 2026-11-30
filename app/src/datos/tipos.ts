import type { Diseno } from "@/motor/diseno";
import type { Hallazgo, Machote } from "@/motor/tipos";

export type Estado = "borrador" | "en_revision" | "devuelto" | "aprobado";

export interface Juzgado { nombre: string; ciudad: string; domicilio: string | null }
export interface Perfil { nombre: string; iniciales: string; rol: "titular" | "proyectista" }

export interface Firmante { id: string; nombre: string; genero: "m" | "f"; cargo: string; diseno: Diseno; activo: boolean; version: number }

export interface Borrador {
  variante: string; nombre: string; numero: number; origen: "generado" | "editado"; texto: string; faltantes: string[]; hallazgos: Hallazgo[];
  creado_en?: string;
}

export interface Comentario { id: string; texto: string; autor_nombre: string; creado_en: string }

export interface ProyectoResumen {
  id: string; causa: string; titulo: string; machote_nombre: string; estado: Estado; variante_elegida: string | null;
  firmante_nombre: string | null; actualizado_en: string; version: number;
}

export interface Proyecto extends ProyectoResumen {
  machote_id: string; firmante_id: string | null; respuestas: Record<string, any>; escrito: string | null; texto_final: string | null;
  diseno: Diseno | null; diseno_efectivo: Diseno; borradores: Borrador[]; comentarios: Comentario[]; aprobado_en: string | null;
}

export interface NuevoProyecto { machote_id: string; firmante_id: string | null; respuestas: Record<string, any>; escrito: string | null }

export interface Panel { por_estado: Record<Estado, number>; recientes: ProyectoResumen[]; pendientes_revision: ProyectoResumen[]; devueltos: ProyectoResumen[] }

export interface Evento { id: string; accion: string; entidad: string; detalle: Record<string, any>; creado_en: string; usuario?: string | null }

/** Error que la interfaz puede mostrar tal cual. */
export class ErrorDatos extends Error {
  constructor(public codigo: string, mensaje: string, public detalle?: any) { super(mensaje); }
}

/** El "puerto" de datos: la app no sabe si guarda en este equipo o en el servidor del juzgado. */
export interface Repositorio {
  readonly tipo: "local" | "servidor";
  readonly descripcion: string;
  perfil(): Promise<Perfil>;
  juzgado(): Promise<Juzgado>;
  guardarJuzgado(j: Partial<Juzgado>): Promise<Juzgado>;

  firmantes(): Promise<Firmante[]>;
  guardarFirmante(f: Omit<Firmante, "id" | "version" | "activo"> & { id?: string; version?: number; activo?: boolean }): Promise<Firmante>;

  machotes(todos?: boolean): Promise<Machote[]>;
  guardarMachote(m: Omit<Machote, "id" | "version"> & { id?: string; version?: number }): Promise<Machote>;
  parciales(): Promise<{ bloques: Record<string, string>; version: number }>;
  guardarParciales(bloques: Record<string, string>, version: number): Promise<{ bloques: Record<string, string>; version: number }>;

  panel(): Promise<Panel>;
  proyectos(filtro?: { estado?: Estado; q?: string }): Promise<ProyectoResumen[]>;
  proyecto(id: string): Promise<Proyecto>;
  crearProyecto(d: NuevoProyecto): Promise<Proyecto>;
  cambiarProyecto(id: string, cambios: { respuestas?: Record<string, any>; firmante_id?: string | null; escrito?: string | null; diseno?: Diseno | null },
    version: number): Promise<Proyecto>;
  editarBorrador(id: string, variante: string, texto: string, version: number): Promise<Proyecto>;
  historial(id: string, variante: string): Promise<Borrador[]>;
  elegir(id: string, variante: string, version: number): Promise<Proyecto>;
  enviar(id: string, version: number, comentario?: string): Promise<Proyecto>;
  aprobar(id: string, version: number, aceptarAvisos?: boolean, comentario?: string): Promise<Proyecto>;
  devolver(id: string, version: number, comentario: string): Promise<Proyecto>;
  comentar(id: string, texto: string): Promise<Proyecto>;
  eliminar(id: string): Promise<void>;
  bitacora(proyectoId?: string): Promise<Evento[]>;

  /** Copia de seguridad completa (solo local). */
  exportar?(): Promise<Uint8Array>;
  importar?(bytes: Uint8Array): Promise<void>;
}
