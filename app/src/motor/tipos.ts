export type TipoPregunta = "texto" | "parrafo" | "fecha" | "hora" | "numero" | "select" | "sino" | "personas" | "correo" | "firmante";

export interface Pregunta {
  id: string;
  tipo: TipoPregunta;
  etiqueta: string;
  ayuda?: string;
  grupo?: string;
  requerido?: boolean;
  por_defecto?: any;
  multiple?: boolean;
  campos?: string[];
  calidad?: Record<string, string>;
  genero_gramatical?: "m" | "f";
  notificar?: "correo" | "personal";
  titulo_notificacion?: string;
  destinatario?: string;
  al?: string;
  opciones?: { valor: string; etiqueta: string }[];
  mostrar_si?: { id: string; valor: any };
}

export interface Variante { clave: string; nombre: string; descripcion?: string; rubro?: string; plantilla: string }

export interface Machote {
  id: string;
  clave: string;
  nombre: string;
  descripcion: string;
  preguntas: Pregunta[];
  variantes: Variante[];
  activo: boolean;
  version: number;
}

export interface Hallazgo { nivel: "error" | "aviso"; codigo: string; mensaje: string }

export interface BorradorGenerado { variante: string; nombre: string; texto: string; faltantes: string[]; hallazgos: Hallazgo[] }
