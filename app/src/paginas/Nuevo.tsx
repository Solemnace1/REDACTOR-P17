/** Nuevo acuerdo: 1) qué se va a acordar (o pegar el escrito y que se detecte), 2) cuestionario. */
import { ChevronRight, ClipboardPaste, Wand2 } from "lucide-react";
import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { Cuestionario } from "@/componentes/Cuestionario";
import { Boton, Cargando, Encabezado, Mensaje } from "@/componentes/ui";
import { guardado } from "@/datos/almacen";
import { useCarga, useDatos } from "@/datos/proveedor";
import { hoyISO } from "@/motor/contexto";
import { extraer } from "@/motor/extraccion";
import type { Machote } from "@/motor/tipos";

const PRELLENADO = "redactor.prellenado";

/** Convierte lo que se detectó en el escrito en respuestas para este machote. */
export function sugerencias(m: Machote, x: Record<string, any>): Record<string, any> {
  const ids = new Set(m.preguntas.map((p) => p.id));
  const r: Record<string, any> = {};
  for (const k of ["causa", "nuc", "oficio", "delito", "victima_nombre"]) if (x[k] && ids.has(k)) r[k] = x[k];
  if (x.imputados && ids.has("imputados")) r.imputados = x.imputados.map((p: any) => ({ ...p, genero: "m" }));
  if (x.fecha_documento && ids.has("fecha_recepcion")) r.fecha_recepcion = x.fecha_documento;
  if (x.promovente) for (const k of ["defensor", "defensor_revocado", "defensor_renuncia"]) if (ids.has(k)) { r[k] = [{ nombre: x.promovente, genero: "m" }]; break; }
  return r;
}

export default function Nuevo() {
  const { id } = useParams();
  const ir = useNavigate();
  const { repo } = useDatos();
  const datos = useCarga(async (r) => ({ machotes: await r.machotes(), firmantes: await r.firmantes(), juzgado: await r.juzgado(),
    parciales: (await r.parciales()).bloques, perfil: await r.perfil() }));
  const [escrito, setEscrito] = useState<string>(() => guardado.leer(PRELLENADO, true) ?? "");
  const [pegar, setPegar] = useState(false);
  const [ocupado, setOcupado] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (datos.error) return <Mensaje tipo="error">{datos.error}</Mensaje>;
  if (!datos.datos) return <Cargando />;
  const { machotes, firmantes, juzgado, parciales, perfil } = datos.datos;
  const detectado = escrito.trim() ? extraer(escrito) : {};

  if (!id) {
    const sugerido = machotes.find((m) => m.clave === detectado.tipo_sugerido);
    return <div className="mx-auto max-w-3xl">
      <Encabezado titulo="¿Qué vas a acordar?" detalle="Elige el tipo de acuerdo. Después contestas unas preguntas y obtienes varios borradores." />
      <div className="mb-6">
        {!pegar && !escrito ? <Boton variante="fantasma" icono={<ClipboardPaste size={18} />} onClick={() => setPegar(true)}>
          ¿Tienes el escrito u oficio en texto? Pégalo y lleno lo que pueda</Boton>
          : <div className="rounded-lg border border-linea bg-hoja p-4">
            <label htmlFor="escrito" className="etiqueta">Texto del escrito u oficio</label>
            <textarea id="escrito" className="campo min-h-32 text-sm" value={escrito} autoFocus placeholder="Pega aquí el texto completo…"
              onChange={(e) => { setEscrito(e.target.value); guardado.poner(PRELLENADO, e.target.value, true); }} />
            {escrito.trim() && <p className="ayuda flex items-center gap-1.5"><Wand2 size={14} aria-hidden />
              {Object.keys(detectado).length ? `Encontré: ${[detectado.causa && `causa ${detectado.causa}`, detectado.delito, detectado.imputados?.[0]?.nombre,
                detectado.oficio && `oficio ${detectado.oficio}`].filter(Boolean).join(" · ") || "algunos datos"}.` : "No encontré datos en ese texto; puedes seguir sin él."}
              {" "}También lo uso para comparar los nombres.</p>}
          </div>}
      </div>
      <ul className="space-y-2">
        {[...machotes].sort((a, b) => (a.id === sugerido?.id ? -1 : b.id === sugerido?.id ? 1 : 0)).map((m) => <li key={m.id}>
          <button type="button" onClick={() => ir(`/nuevo/${m.id}`)}
            className="group flex w-full items-center gap-4 rounded-lg border border-linea bg-hoja px-5 py-4 text-left hover:border-acento">
            <span className="min-w-0 flex-1">
              <span className="flex items-center gap-2 font-bold">{m.nombre}
                {m.id === sugerido?.id && <span className="rounded-full bg-acento-claro px-2 py-0.5 text-xs text-acento-hondo">Sugerido por el escrito</span>}</span>
              <span className="mt-0.5 block text-sm text-mudo">{m.descripcion}</span>
              <span className="mt-1 block text-xs text-mudo">{m.variantes.length === 1 ? "1 borrador" : `${m.variantes.length} borradores: ${m.variantes.map((v) => v.nombre).join(", ")}`}</span>
            </span>
            <ChevronRight className="shrink-0 text-mudo group-hover:text-acento" aria-hidden />
          </button>
        </li>)}
      </ul>
    </div>;
  }

  const m = machotes.find((x) => x.id === id);
  if (!m) return <Mensaje tipo="error">Ese tipo de acuerdo no existe.</Mensaje>;
  const activos = firmantes.filter((f) => f.activo);
  const inicial = { fecha_acuerdo: hoyISO(), iniciales: perfil.iniciales || "", firmante: activos.length === 1 ? activos[0].id : null,
    ...sugerencias(m, detectado) };

  return <div>
    <Encabezado titulo={m.nombre} detalle={m.descripcion} />
    {!activos.length && <div className="mb-5"><Mensaje tipo="aviso" titulo="Aún no hay jueces registrados">
      Puedes llenar el cuestionario, pero para descargar el acuerdo terminado agrega al juez en «Jueces y diseño».</Mensaje></div>}
    <Cuestionario machote={m} parciales={parciales} firmantes={firmantes} juzgado={juzgado} inicial={inicial} escrito={escrito || null}
      textoTerminar="Crear borradores" ocupado={ocupado} error={error}
      onTerminar={async (respuestas) => {
        if (!repo) return;
        setOcupado(true); setError(null);
        try {
          const p = await repo.crearProyecto({ machote_id: m.id, firmante_id: respuestas.firmante || null, respuestas, escrito: escrito || null });
          guardado.quitar(PRELLENADO, true);
          ir(`/acuerdo/${p.id}`);
        } catch (e: any) { setError(e.message); } finally { setOcupado(false); }
      }} />
  </div>;
}
