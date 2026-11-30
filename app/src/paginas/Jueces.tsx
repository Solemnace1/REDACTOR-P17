/** Jueces que firman, cada uno con su diseño de Word guardado. */
import { Plus, UserRound } from "lucide-react";
import { useState } from "react";
import { DisenoEditor } from "@/componentes/DisenoEditor";
import { Boton, Cargando, Encabezado, Mensaje, cx } from "@/componentes/ui";
import { useCarga, useDatos } from "@/datos/proveedor";
import type { Firmante } from "@/datos/tipos";
import { DISENO_BASE } from "@/motor/diseno";

type Edicion = Omit<Firmante, "id" | "version" | "activo"> & { id?: string; version?: number; activo?: boolean };
const NUEVO: Edicion = { nombre: "", genero: "f", cargo: "Jueza de Control del Sistema Penal Acusatorio del Distrito Judicial Morelos", diseno: DISENO_BASE };

export default function Jueces() {
  const { repo, refrescar } = useDatos();
  const lista = useCarga((r) => r.firmantes());
  const [ed, setEd] = useState<Edicion | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [ok, setOk] = useState<string | null>(null);

  if (lista.error) return <Mensaje tipo="error">{lista.error}</Mensaje>;
  if (!lista.datos) return <Cargando />;

  const cambiarGenero = (g: "m" | "f") => setEd((e) => e && ({ ...e, genero: g,
    cargo: g === "f" ? e.cargo.replace(/^Juez\b(?!a)/, "Jueza") : e.cargo.replace(/^Jueza\b/, "Juez") }));

  return <div className="mx-auto max-w-6xl">
    <Encabezado titulo="Jueces y diseño" detalle="Quién firma los acuerdos y cómo quiere que se vea su Word. El diseño se usa solo al descargar."
      acciones={!ed && <Boton variante="principal" icono={<Plus size={18} />} onClick={() => { setEd(NUEVO); setError(null); setOk(null); }}>Agregar juez</Boton>} />
    {ok && <div className="mb-4"><Mensaje tipo="bien">{ok}</Mensaje></div>}

    {ed ? <section className="rounded-lg border border-linea bg-hoja p-6" aria-label={ed.id ? `Editar a ${ed.nombre}` : "Nuevo juez"}>
      <div className="grid gap-4 md:grid-cols-[1fr_auto]">
        <label className="block"><span className="etiqueta">Nombre completo</span>
          <input className="campo" value={ed.nombre} placeholder="Como firma" onChange={(e) => setEd({ ...ed, nombre: e.target.value })} /></label>
        <fieldset><legend className="etiqueta">Se dice</legend>
          <div className="flex overflow-hidden rounded border border-linea">
            {([["f", "Jueza"], ["m", "Juez"]] as const).map(([g, t]) => <button key={g} type="button" aria-pressed={ed.genero === g} onClick={() => cambiarGenero(g)}
              className={cx("px-4 py-2.5", ed.genero === g ? "bg-acento text-white" : "bg-hoja hover:bg-fondo")}>{t}</button>)}
          </div></fieldset>
        <label className="block md:col-span-2"><span className="etiqueta">Cargo (como va en la firma)</span>
          <input className="campo" value={ed.cargo} onChange={(e) => setEd({ ...ed, cargo: e.target.value })} /></label>
      </div>
      <h2 className="mb-3 mt-8">Diseño de su Word</h2>
      <DisenoEditor valor={ed.diseno} onCambio={(d) => setEd({ ...ed, diseno: d })} />
      {error && <div className="mt-4"><Mensaje tipo="error">{error}</Mensaje></div>}
      <div className="mt-6 flex flex-wrap justify-between gap-2 border-t border-linea pt-4">
        {ed.id ? <Boton variante="fantasma" onClick={async () => {
          await repo!.guardarFirmante({ ...ed, activo: !ed.activo }); setEd(null); lista.recargar(); refrescar();
        }}>{ed.activo ? "Ya no firma (ocultar)" : "Volver a mostrar"}</Boton> : <span />}
        <div className="flex gap-2">
          <Boton onClick={() => setEd(null)}>Cancelar</Boton>
          <Boton variante="principal" onClick={async () => {
            try { const f = await repo!.guardarFirmante(ed); setEd(null); setOk(`Guardado. Los acuerdos que firme ${f.nombre} saldrán con este diseño.`); lista.recargar(); refrescar(); }
            catch (e: any) { setError(e.message); }
          }}>Guardar</Boton>
        </div>
      </div>
    </section> : lista.datos.length ? <ul className="grid gap-3 sm:grid-cols-2">
      {lista.datos.map((f) => <li key={f.id}>
        <button type="button" onClick={() => { setEd(f); setError(null); setOk(null); }}
          className={cx("flex w-full items-start gap-3 rounded-lg border border-linea bg-hoja p-4 text-left hover:border-acento", !f.activo && "opacity-60")}>
          <UserRound className="mt-0.5 shrink-0 text-acento" aria-hidden />
          <span className="min-w-0">
            <span className="block font-bold">{f.nombre}{!f.activo && " (oculto)"}</span>
            <span className="block text-sm text-mudo">{f.cargo}</span>
            <span className="mt-1 block text-xs text-mudo">Word: {f.diseno.fuente} {f.diseno.tamano} pt · interlineado {f.diseno.interlineado} · papel {f.diseno.papel}</span>
          </span>
        </button>
      </li>)}
    </ul> : <div className="rounded-lg border border-dashed border-linea bg-hoja px-6 py-14 text-center">
      <p className="text-lg font-bold">Agrega al juez o jueza que firma</p>
      <p className="mt-1 text-mudo">Con su nombre y si se dice «Juez» o «Jueza», el acuerdo concuerda solo. Aquí también eliges su letra y márgenes.</p>
      <Boton className="mt-5" variante="principal" onClick={() => setEd(NUEVO)}>Agregar juez</Boton>
    </div>}
  </div>;
}
