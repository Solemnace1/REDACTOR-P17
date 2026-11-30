import { FilePlus2, Gavel, Home, Settings2, Database, Server } from "lucide-react";
import type { ReactNode } from "react";
import { NavLink } from "react-router-dom";
import { useDatos } from "@/datos/proveedor";
import { DEMO } from "@/demo";
import { cx } from "./ui";

const NAV = [
  { a: "/", t: "Inicio", i: Home, fin: true },
  { a: "/nuevo", t: "Nuevo acuerdo", i: FilePlus2 },
  { a: "/jueces", t: "Jueces y diseño", i: Gavel },
  { a: "/ajustes", t: "Ajustes", i: Settings2 },
];

export function Marco({ children }: { children: ReactNode }) {
  const { repo, local } = useDatos();
  return <div className="min-h-screen md:flex">
    <a href="#contenido" className="sr-only focus:not-sr-only focus:absolute focus:left-2 focus:top-2 focus:z-50 focus:bg-hoja focus:p-2">Saltar al contenido</a>
    <nav aria-label="Principal" className="no-imprimir flex shrink-0 flex-col border-b border-linea bg-hoja md:sticky md:top-0 md:h-screen md:w-60 md:border-b-0 md:border-r">
      <div className="flex items-center gap-2.5 px-5 py-4">
        <svg viewBox="0 0 64 64" className="h-8 w-8" aria-hidden><rect width="64" height="64" rx="14" fill="#0E5E57" /><path d="M19 14h20l8 8v28H19z" fill="#fff" />
          <path d="M39 14v8h8" fill="#CFE5E2" /><path d="M24 30h17M24 36h17M24 42h11" stroke="#0E5E57" strokeWidth="3" strokeLinecap="round" /></svg>
        <div className="leading-tight"><p className="font-bold">Redactor</p><p className="text-xs text-mudo">P17</p></div>
      </div>
      <ul className="flex gap-1 overflow-x-auto px-3 pb-3 md:flex-col md:pb-0">
        {NAV.map(({ a, t, i: I, fin }) => <li key={a}>
          <NavLink to={a} end={fin} className={({ isActive }) => cx("flex items-center gap-3 whitespace-nowrap rounded px-3 py-2.5 text-[15px]",
            isActive ? "bg-acento-claro font-bold text-acento-hondo" : "text-tinta-suave hover:bg-fondo")}>
            <I size={19} aria-hidden />{t}
          </NavLink>
        </li>)}
      </ul>
      <div className="mt-auto hidden px-5 py-4 text-xs text-mudo md:block">
        <p className="flex items-center gap-1.5">{repo?.tipo === "servidor" ? <Server size={14} /> : <Database size={14} />}
          Guardando en: <span className="font-bold text-tinta-suave">{repo?.descripcion ?? "…"}</span></p>
      </div>
    </nav>
    <main id="contenido" className="min-w-0 flex-1 px-5 py-7 md:px-10">
      {DEMO && <p className="mb-6 rounded-md bg-aviso-claro px-4 py-2.5 text-sm text-aviso"><b>Demo.</b> Puedes probar todo, pero las descargas (Word y respaldos) solo están en el programa instalado. Los datos se quedan en este navegador.</p>}
      {local?.soloMemoria && repo?.tipo === "local" && <p role="status" className="mb-6 rounded-md bg-aviso-claro px-4 py-2.5 text-sm text-aviso">
        Este navegador no permite guardar datos, así que todo funciona pero <b>se borrará al cerrar</b>. Para conservarlo, ábrelo en Chrome, Edge,
        Firefox o Safari normal (no en modo incógnito ni en una vista previa).</p>}
      {children}
    </main>
  </div>;
}
