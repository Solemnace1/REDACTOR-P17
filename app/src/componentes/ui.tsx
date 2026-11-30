import { forwardRef, useEffect, useRef, type ButtonHTMLAttributes, type ReactNode } from "react";
import type { Estado } from "@/datos/tipos";

const cx = (...c: (string | false | null | undefined)[]) => c.filter(Boolean).join(" ");
export { cx };

type Variante = "principal" | "secundario" | "fantasma" | "peligro";
const VAR: Record<Variante, string> = {
  principal: "bg-acento text-white hover:bg-acento-hondo disabled:bg-acento/40",
  secundario: "bg-hoja text-tinta border border-linea hover:border-acento hover:text-acento-hondo disabled:text-mudo",
  fantasma: "text-acento-hondo hover:bg-acento-claro disabled:text-mudo",
  peligro: "bg-hoja text-error border border-error/40 hover:bg-error-claro",
};

export const Boton = forwardRef<HTMLButtonElement, ButtonHTMLAttributes<HTMLButtonElement> & { variante?: Variante; grande?: boolean; icono?: ReactNode }>(
  ({ variante = "secundario", grande, icono, className, children, ...p }, ref) => (
    <button ref={ref} type="button" {...p}
      className={cx("inline-flex items-center justify-center gap-2 rounded font-bold transition-colors disabled:cursor-not-allowed",
        grande ? "px-5 py-3 text-base" : "px-3.5 py-2 text-sm", VAR[variante], className)}>
      {icono}{children}
    </button>
  ));

const ESTADOS: Record<Estado, [string, string]> = {
  borrador: ["En borrador", "bg-fondo text-tinta-suave border-linea"],
  en_revision: ["En revisión", "bg-aviso-claro text-aviso border-aviso/20"],
  devuelto: ["Por corregir", "bg-error-claro text-error border-error/20"],
  aprobado: ["Terminado", "bg-bien-claro text-bien border-bien/20"],
};
export const nombreEstado = (e: Estado) => ESTADOS[e][0];

export function ChipEstado({ estado }: { estado: Estado }) {
  return <span className={cx("inline-block whitespace-nowrap rounded-full border px-2.5 py-0.5 text-xs font-bold", ESTADOS[estado][1])}>
    {ESTADOS[estado][0]}</span>;
}

export function Mensaje({ tipo = "info", children, titulo }: { tipo?: "info" | "error" | "aviso" | "bien"; titulo?: string; children?: ReactNode }) {
  const c = { info: "bg-acento-claro text-acento-hondo", error: "bg-error-claro text-error", aviso: "bg-aviso-claro text-aviso", bien: "bg-bien-claro text-bien" }[tipo];
  return <div role={tipo === "error" ? "alert" : "status"} className={cx("rounded-md px-4 py-3 text-sm", c)}>
    {titulo && <p className="font-bold">{titulo}</p>}{children}</div>;
}

export function Dialogo({ abierto, titulo, onCerrar, children, ancho = "max-w-lg" }: { abierto: boolean; titulo: string; onCerrar(): void;
  children: ReactNode; ancho?: string }) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const d = ref.current;
    if (!d) return;
    if (abierto && !d.open) (d.showModal ? d.showModal() : d.setAttribute("open", ""));
    if (!abierto && d.open) (d.close ? d.close() : d.removeAttribute("open"));
  }, [abierto]);
  return <dialog ref={ref} onClose={onCerrar} onCancel={onCerrar} aria-label={titulo}
    className={cx("w-[calc(100%-2rem)] rounded-lg bg-hoja p-0 text-tinta shadow-hoja backdrop:bg-tinta/30", ancho)}>
    {abierto && <div className="p-6">
      <div className="mb-4 flex items-start justify-between gap-4">
        <h2>{titulo}</h2>
        <button type="button" onClick={onCerrar} className="-m-1 rounded p-1 text-mudo hover:text-tinta" aria-label="Cerrar">✕</button>
      </div>
      {children}
    </div>}
  </dialog>;
}

export function Cargando({ texto = "Cargando…" }: { texto?: string }) {
  return <p className="py-10 text-center text-mudo" aria-live="polite">{texto}</p>;
}

export function Encabezado({ titulo, detalle, acciones }: { titulo: string; detalle?: ReactNode; acciones?: ReactNode }) {
  return <header className="mb-6 flex flex-wrap items-end justify-between gap-4">
    <div><h1>{titulo}</h1>{detalle && <p className="mt-1 text-mudo">{detalle}</p>}</div>
    {acciones && <div className="flex flex-wrap gap-2">{acciones}</div>}
  </header>;
}

export function fechaCorta(iso?: string | null): string {
  if (!iso) return "";
  const d = new Date(iso);
  return d.toLocaleDateString("es-MX", { day: "numeric", month: "short", year: "numeric" }) + ", " +
    d.toLocaleTimeString("es-MX", { hour: "2-digit", minute: "2-digit" });
}
