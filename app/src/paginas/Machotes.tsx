/** Editor de machotes (avanzado): textos de cada borrador, preguntas y bloques comunes. */
import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { Hoja } from "@/componentes/Hoja";
import { Boton, Cargando, Encabezado, Mensaje, cx } from "@/componentes/ui";
import { useCarga, useDatos } from "@/datos/proveedor";
import { DISENO_BASE } from "@/motor/diseno";
import { generar } from "@/motor/generar";
import { validar } from "@/motor/plantillas";
import type { Machote } from "@/motor/tipos";

const AYUDA = "{{campo}} pone una respuesta · {{campo|letra}} fecha o número en letras · {{campo|hora}} · {{campo|mayus}} · {{campo|capital}} · {{#si campo}}…{{/si}} · "
  + "{{#no campo}}…{{/no}} · {{#cada lista}}…{{/cada}} · {{>notificaciones}} bloque común · **negritas** · __cursivas__";

/** Respuestas de ejemplo para ver el machote mientras se edita. */
function ejemplo(m: Machote): Record<string, any> {
  const r: Record<string, any> = {};
  for (const p of m.preguntas) {
    if (p.por_defecto !== undefined) r[p.id] = p.por_defecto;
    else if (p.tipo === "personas") r[p.id] = [{ nombre: `${p.etiqueta} Ejemplo`, genero: "m", domicilio: "calle Ejemplo 1", correo: "ejemplo@ejemplo.mx" }];
    else if (p.tipo === "fecha") r[p.id] = "2026-11-20";
    else if (p.tipo === "hora") r[p.id] = "10:30";
    else if (p.tipo === "numero") r[p.id] = "12";
    else if (p.tipo === "sino") r[p.id] = true;
    else if (p.tipo === "select") r[p.id] = p.opciones?.[0]?.valor;
    else if (p.tipo !== "firmante") r[p.id] = p.id === "causa" ? "1/2026" : `[${p.etiqueta}]`.toLowerCase();
  }
  return r;
}

export default function Machotes() {
  const { repo, refrescar } = useDatos();
  const carga = useCarga(async (r) => ({ machotes: await r.machotes(true), parciales: await r.parciales() }));
  const [selId, setSelId] = useState<string | null>(null);
  const [m, setM] = useState<Machote | null>(null);
  const [vi, setVi] = useState(0);
  const [preguntasTxt, setPreguntasTxt] = useState("");
  const [bloques, setBloques] = useState<Record<string, string> | null>(null);
  const [res, setRes] = useState<{ tipo: "bien" | "error"; t: string } | null>(null);

  useEffect(() => {
    if (!carga.datos) return;
    const x = carga.datos.machotes.find((y) => y.id === selId) ?? carga.datos.machotes[0];
    if (x) { setSelId(x.id); setM(structuredClone(x)); setPreguntasTxt(JSON.stringify(x.preguntas, null, 1)); setVi(0); }
    setBloques(carga.datos.parciales.bloques);
  }, [carga.datos, selId]);

  const v = m?.variantes[vi];
  const problema = useMemo(() => {
    if (!m || !v || !bloques) return null;
    try { validar(v.plantilla, bloques); validar(v.rubro ?? "", bloques); JSON.parse(preguntasTxt); return null; }
    catch (e: any) { return e.message as string; }
  }, [m, v, bloques, preguntasTxt]);
  const vista = useMemo(() => {
    if (!m || !v || !bloques || problema) return null;
    try { return generar({ ...m, preguntas: JSON.parse(preguntasTxt) }, bloques, ejemplo({ ...m, preguntas: JSON.parse(preguntasTxt) }), null, null, null, v.clave)[0]; }
    catch { return null; }
  }, [m, v, bloques, preguntasTxt, problema]);

  if (carga.error) return <Mensaje tipo="error">{carga.error}</Mensaje>;
  if (!carga.datos || !m || !bloques) return <Cargando />;
  const poner = (c: Partial<typeof m.variantes[number]>) => setM({ ...m, variantes: m.variantes.map((x, i) => (i === vi ? { ...x, ...c } : x)) });

  return <div className="mx-auto max-w-7xl">
    <p className="text-sm text-mudo"><Link to="/ajustes" className="hover:underline">← Ajustes</Link></p>
    <Encabezado titulo="Tipos de acuerdo" detalle="Cambia los textos de cada borrador. Los cambios aplican a los acuerdos nuevos." />
    <div className="mb-5 flex flex-wrap gap-1.5">
      {carga.datos.machotes.map((x) => <button key={x.id} type="button" onClick={() => setSelId(x.id)} aria-pressed={x.id === selId}
        className={cx("rounded-full px-3 py-1.5 text-sm", x.id === selId ? "bg-tinta text-white" : "bg-hoja text-tinta-suave hover:bg-linea", !x.activo && "line-through")}>{x.nombre}</button>)}
    </div>

    <div className="grid gap-6 xl:grid-cols-2">
      <div className="space-y-4">
        <div className="grid gap-3 sm:grid-cols-[1fr_auto]">
          <label><span className="etiqueta">Nombre</span><input className="campo" value={m.nombre} onChange={(e) => setM({ ...m, nombre: e.target.value })} /></label>
          <label className="flex items-end gap-2 pb-2.5"><input type="checkbox" className="h-4 w-4 accent-acento" checked={m.activo}
            onChange={(e) => setM({ ...m, activo: e.target.checked })} />Disponible</label>
          <label className="sm:col-span-2"><span className="etiqueta">Descripción</span><input className="campo" value={m.descripcion}
            onChange={(e) => setM({ ...m, descripcion: e.target.value })} /></label>
        </div>
        <div role="tablist" className="flex flex-wrap gap-1 border-b border-linea">
          {m.variantes.map((x, i) => <button key={x.clave} role="tab" type="button" aria-selected={i === vi} onClick={() => setVi(i)}
            className={cx("-mb-px border-b-2 px-3 py-2 text-sm", i === vi ? "border-acento font-bold text-acento-hondo" : "border-transparent text-mudo")}>{x.nombre}</button>)}
        </div>
        {v && <>
          <div className="grid gap-3 sm:grid-cols-2">
            <label><span className="etiqueta">Nombre del borrador</span><input className="campo" value={v.nombre} onChange={(e) => poner({ nombre: e.target.value })} /></label>
            <label><span className="etiqueta">Rubro</span><input className="campo" value={v.rubro ?? ""} onChange={(e) => poner({ rubro: e.target.value })} /></label>
          </div>
          <label className="block"><span className="etiqueta">Texto</span>
            <textarea className="campo min-h-[22rem] font-mono text-[13px] leading-relaxed" value={v.plantilla} onChange={(e) => poner({ plantilla: e.target.value })} /></label>
          <p className="ayuda">{AYUDA}</p>
        </>}
        <details className="rounded-md border border-linea bg-hoja p-4">
          <summary className="cursor-pointer font-bold">Preguntas del cuestionario (JSON)</summary>
          <textarea aria-label="Preguntas en JSON" className="campo mt-3 min-h-64 font-mono text-xs" value={preguntasTxt} onChange={(e) => setPreguntasTxt(e.target.value)} />
        </details>
        <details className="rounded-md border border-linea bg-hoja p-4">
          <summary className="cursor-pointer font-bold">Bloques comunes (encabezado, notificaciones, firma…)</summary>
          {Object.entries(bloques).map(([k, t]) => <label key={k} className="mt-3 block"><span className="etiqueta">{k}</span>
            <textarea className="campo min-h-24 font-mono text-xs" value={t} onChange={(e) => setBloques({ ...bloques, [k]: e.target.value })} /></label>)}
          <Boton className="mt-3" onClick={async () => {
            try { await repo!.guardarParciales(bloques, carga.datos!.parciales.version); setRes({ tipo: "bien", t: "Bloques guardados." }); carga.recargar(); }
            catch (e: any) { setRes({ tipo: "error", t: e.message }); }
          }}>Guardar bloques</Boton>
        </details>
        {problema && <Mensaje tipo="error">{problema}</Mensaje>}
        {res && <Mensaje tipo={res.tipo}>{res.t}</Mensaje>}
        <Boton variante="principal" disabled={!!problema} onClick={async () => {
          try { await repo!.guardarMachote({ ...m, preguntas: JSON.parse(preguntasTxt) }); setRes({ tipo: "bien", t: "Guardado." }); carga.recargar(); refrescar(); }
          catch (e: any) { setRes({ tipo: "error", t: e.message }); }
        }}>Guardar tipo de acuerdo</Boton>
      </div>
      <div className="min-w-0 overflow-auto rounded-lg bg-linea/50 p-4" aria-label="Vista con datos de ejemplo">
        <p className="mb-2 text-sm text-mudo">Vista con datos de ejemplo</p>
        {vista ? <Hoja texto={vista.texto} diseno={DISENO_BASE} escala={0.6} /> : <p className="p-6 text-mudo">Corrige el error para ver la vista.</p>}
      </div>
    </div>
  </div>;
}
