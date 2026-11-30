import { FilePlus2, Search } from "lucide-react";
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useCarga } from "@/datos/proveedor";
import type { Estado } from "@/datos/tipos";
import { Boton, Cargando, ChipEstado, Encabezado, Mensaje, cx, fechaCorta } from "@/componentes/ui";

const FILTROS: [Estado | "", string][] = [["", "Todos"], ["borrador", "En borrador"], ["devuelto", "Por corregir"], ["en_revision", "En revisión"], ["aprobado", "Terminados"]];

export default function Inicio() {
  const ir = useNavigate();
  const [q, setQ] = useState("");
  const [estado, setEstado] = useState<Estado | "">("");
  const perfil = useCarga((r) => r.perfil());
  const lista = useCarga((r) => r.proyectos({ estado: estado || undefined, q: q || undefined }), [q, estado]);
  const nombre = perfil.datos?.nombre?.split(" ")[0];
  return <div className="mx-auto max-w-4xl">
    <Encabezado titulo={nombre ? `Hola, ${nombre}` : "Acuerdos"} detalle="Llena un cuestionario y obtén el acuerdo en varios borradores, revisado y listo en Word."
      acciones={<Boton variante="principal" grande icono={<FilePlus2 size={20} />} onClick={() => ir("/nuevo")}>Nuevo acuerdo</Boton>} />

    <div className="mb-4 flex flex-wrap items-center gap-3">
      <label className="relative min-w-[16rem] flex-1">
        <span className="sr-only">Buscar por causa o nombre</span>
        <Search size={18} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-mudo" aria-hidden />
        <input className="campo pl-10" placeholder="Buscar por causa o nombre" value={q} onChange={(e) => setQ(e.target.value)} />
      </label>
      <div className="flex flex-wrap gap-1" role="group" aria-label="Filtrar por estado">
        {FILTROS.map(([v, t]) => <button key={v} type="button" aria-pressed={estado === v} onClick={() => setEstado(v)}
          className={cx("rounded-full px-3 py-1.5 text-sm", estado === v ? "bg-tinta text-white" : "text-tinta-suave hover:bg-hoja")}>{t}</button>)}
      </div>
    </div>

    {lista.error && <Mensaje tipo="error">{lista.error}</Mensaje>}
    {lista.cargando && !lista.datos ? <Cargando /> : lista.datos?.length ? <ul className="divide-y divide-linea overflow-hidden rounded-lg border border-linea bg-hoja">
      {lista.datos.map((p) => <li key={p.id}>
        <Link to={`/acuerdo/${p.id}`} className="flex flex-wrap items-center gap-x-4 gap-y-1 px-5 py-4 hover:bg-fondo">
          <span className="w-24 shrink-0 font-bold tabular-nums">{p.causa}</span>
          <span className="min-w-0 flex-1"><span className="block truncate">{p.titulo}</span>
            <span className="text-xs text-mudo">{p.firmante_nombre ? `Firma: ${p.firmante_nombre} · ` : ""}{fechaCorta(p.actualizado_en)}</span></span>
          <ChipEstado estado={p.estado} />
        </Link>
      </li>)}
    </ul> : <div className="rounded-lg border border-dashed border-linea bg-hoja px-6 py-14 text-center">
      <p className="text-lg font-bold">{q || estado ? "No hay acuerdos con ese filtro" : "Aún no hay acuerdos"}</p>
      <p className="mt-1 text-mudo">{q || estado ? "Prueba con otra búsqueda." : "Empieza uno: elige el tipo, contesta las preguntas y descarga el Word."}</p>
      {!q && !estado && <Boton className="mt-5" variante="principal" onClick={() => ir("/nuevo")}>Crear el primero</Boton>}
    </div>}
  </div>;
}
