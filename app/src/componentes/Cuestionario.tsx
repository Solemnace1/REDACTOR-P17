/** El cuestionario: una sección a la vez, con la vista previa del acuerdo al lado. */
import { ArrowLeft, ArrowRight, Check } from "lucide-react";
import { useMemo, useState } from "react";
import type { Firmante, Juzgado } from "@/datos/tipos";
import { normalizar } from "@/motor/diseno";
import { faltanRequeridas, generar, visible } from "@/motor/generar";
import type { Machote } from "@/motor/tipos";
import { Hoja } from "./Hoja";
import { CampoPregunta } from "./Preguntas";
import { Boton, Mensaje, cx } from "./ui";

export function Cuestionario({ machote, parciales, firmantes, juzgado, inicial, escrito, onTerminar, textoTerminar, ocupado, error }: {
  machote: Machote; parciales: Record<string, string>; firmantes: Firmante[]; juzgado: Juzgado; inicial: Record<string, any>; escrito?: string | null;
  onTerminar(respuestas: Record<string, any>): void; textoTerminar: string; ocupado?: boolean; error?: string | null;
}) {
  const [r, setR] = useState<Record<string, any>>(inicial);
  const [paso, setPaso] = useState(0);
  const [verVariante, setVerVariante] = useState(0);
  const [intento, setIntento] = useState(false);

  const grupos = useMemo(() => {
    const orden: string[] = [];
    for (const p of machote.preguntas) if (!orden.includes(p.grupo ?? "Datos")) orden.push(p.grupo ?? "Datos");
    return orden;
  }, [machote]);
  const preguntas = machote.preguntas.filter((p) => (p.grupo ?? "Datos") === grupos[paso] && visible(p, r));
  const firmante = firmantes.find((f) => f.id === r.firmante) ?? null;
  const borradores = useMemo(() => {
    try { return generar(machote, parciales, r, firmante, { ciudad: juzgado.ciudad, domicilio_tribunal: juzgado.domicilio }, escrito); }
    catch { return []; }
  }, [machote, parciales, r, firmante, juzgado, escrito]);
  const faltan = faltanRequeridas(machote.preguntas, r);
  const faltanAqui = faltanRequeridas(preguntas, r);
  const ultimo = paso === grupos.length - 1;
  const b = borradores[Math.min(verVariante, borradores.length - 1)];

  const siguiente = () => {
    setIntento(true);
    if (faltanAqui.length) return;
    setIntento(false);
    if (ultimo) onTerminar(r);
    else { setPaso(paso + 1); window.scrollTo({ top: 0 }); }
  };

  return <div className="grid gap-8 xl:grid-cols-[minmax(0,34rem)_minmax(0,1fr)]">
    <section aria-labelledby="titulo-paso">
      <ol className="mb-5 flex flex-wrap gap-1.5" aria-label="Secciones del cuestionario">
        {grupos.map((g, i) => <li key={g}>
          <button type="button" onClick={() => setPaso(i)} aria-current={i === paso ? "step" : undefined}
            className={cx("rounded-full px-3 py-1 text-xs", i === paso ? "bg-acento text-white" : i < paso ? "bg-acento-claro text-acento-hondo" : "bg-hoja text-mudo")}>
            {i < paso && <Check size={12} className="-mt-0.5 mr-1 inline" aria-hidden />}{g}
          </button>
        </li>)}
      </ol>
      <p className="text-sm text-mudo">Paso {paso + 1} de {grupos.length}</p>
      <h2 id="titulo-paso" className="mb-5 text-xl">{grupos[paso]}</h2>
      <div className="space-y-5">
        {preguntas.map((p) => <div key={p.id}>
          <CampoPregunta p={p} valor={r[p.id]} firmantes={firmantes} onCambio={(v) => setR((x) => ({ ...x, [p.id]: v }))} />
          {intento && faltanAqui.includes(p.etiqueta) && <p className="mt-1 text-sm text-error">Este dato hace falta.</p>}
        </div>)}
        {!preguntas.length && <p className="text-mudo">No hay preguntas en esta sección con lo que contestaste.</p>}
      </div>
      {error && <div className="mt-5"><Mensaje tipo="error">{error}</Mensaje></div>}
      <div className="mt-8 flex items-center justify-between gap-3 border-t border-linea pt-5">
        <Boton variante="fantasma" disabled={paso === 0} icono={<ArrowLeft size={16} />} onClick={() => setPaso(paso - 1)}>Atrás</Boton>
        <div className="flex items-center gap-3">
          {ultimo && faltan.length > 0 && <span className="text-sm text-error">Faltan {faltan.length} dato{faltan.length > 1 ? "s" : ""} obligatorio{faltan.length > 1 ? "s" : ""}</span>}
          <Boton variante="principal" grande disabled={ocupado || (ultimo && faltan.length > 0)} onClick={siguiente}>
            {ultimo ? textoTerminar : "Siguiente"}{!ultimo && <ArrowRight size={18} />}
          </Boton>
        </div>
      </div>
    </section>

    <aside aria-label="Vista previa" className="min-w-0">
      <div className="mb-3 flex flex-wrap items-center gap-2">
        <span className="text-sm text-mudo">Vista previa:</span>
        {borradores.map((x, i) => <button key={x.variante} type="button" onClick={() => setVerVariante(i)} aria-pressed={i === verVariante}
          className={cx("rounded-full px-3 py-1 text-sm", i === verVariante ? "bg-tinta text-white" : "bg-hoja text-tinta-suave hover:bg-linea")}>{x.nombre}</button>)}
      </div>
      <div className="max-h-[78vh] overflow-auto rounded-lg bg-linea/50 p-4 xl:sticky xl:top-6">
        {b ? <Hoja texto={b.texto} diseno={normalizar(firmante?.diseno)} borrador escala={0.62} /> : <p className="p-6 text-mudo">Contesta para ver el acuerdo.</p>}
      </div>
    </aside>
  </div>;
}
