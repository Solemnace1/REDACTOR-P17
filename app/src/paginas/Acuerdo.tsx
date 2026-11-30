/** Un acuerdo: sus borradores lado a lado, la revisión automática, el diseño y el Word. */
import { AlertTriangle, CheckCircle2, CircleAlert, Download, FileCheck2, GitCompare, History, Palette, PencilLine, RotateCcw, Send, Trash2,
  Undo2 } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { Cuestionario } from "@/componentes/Cuestionario";
import { DisenoEditor } from "@/componentes/DisenoEditor";
import { Hoja } from "@/componentes/Hoja";
import { Boton, Cargando, ChipEstado, Dialogo, Mensaje, cx, fechaCorta } from "@/componentes/ui";
import { descargar } from "@/datos/almacen";
import { useCarga, useDatos } from "@/datos/proveedor";
import { ErrorDatos, type Proyecto } from "@/datos/tipos";
import { diferencias, resumen } from "@/motor/comparar";
import { PREDETERMINADOS, normalizar, type Diseno } from "@/motor/diseno";
import { wordBlob } from "@/motor/documento";
import { DEMO, MENSAJE_DEMO } from "@/demo";
import type { Hallazgo } from "@/motor/tipos";

const DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document";

function Revision({ hallazgos }: { hallazgos: Hallazgo[] }) {
  if (!hallazgos.length) return <p className="flex items-center gap-2 text-sm text-bien"><CheckCircle2 size={18} aria-hidden />Sin errores detectados.</p>;
  return <ul className="space-y-2">
    {hallazgos.map((h, i) => <li key={i} className={cx("flex gap-2 rounded px-3 py-2 text-sm", h.nivel === "error" ? "bg-error-claro text-error" : "bg-aviso-claro text-aviso")}>
      {h.nivel === "error" ? <CircleAlert size={17} className="mt-0.5 shrink-0" aria-label="Error" /> : <AlertTriangle size={17} className="mt-0.5 shrink-0" aria-label="Aviso" />}
      <span>{h.mensaje}</span>
    </li>)}
  </ul>;
}

const cuenta = (hs: Hallazgo[]) => {
  const e = hs.filter((h) => h.nivel === "error").length, a = hs.length - e;
  return e ? `${e} error${e > 1 ? "es" : ""}` : a ? `${a} aviso${a > 1 ? "s" : ""}` : "Sin errores";
};

export default function Acuerdo() {
  const { id = "" } = useParams();
  const ir = useNavigate();
  const { repo } = useDatos();
  const carga = useCarga(async (r) => ({ p: await r.proyecto(id), firmantes: await r.firmantes(), perfil: await r.perfil() }), [id]);
  const [p, setP] = useState<Proyecto | null>(null);
  const [sel, setSel] = useState<string | null>(null);
  const [modo, setModo] = useState<"ver" | "editar" | "comparar">("ver");
  const [texto, setTexto] = useState("");
  const [contra, setContra] = useState<string>("");
  const [error, setError] = useState<string | null>(null);
  const [aviso, setAviso] = useState<string | null>(null);
  const [dialogo, setDialogo] = useState<null | "diseno" | "avisos" | "devolver" | "eliminar" | "historial">(null);
  const [avisosPend, setAvisosPend] = useState<Hallazgo[]>([]);
  const [comentario, setComentario] = useState("");
  const [disenoTmp, setDisenoTmp] = useState<Diseno | null>(null);
  const [guardarEnJuez, setGuardarEnJuez] = useState(false);
  const [historial, setHistorial] = useState<{ numero: number; texto: string; origen: string; creado_en?: string }[]>([]);

  useEffect(() => { if (carga.datos) { setP(carga.datos.p); setSel((s) => s ?? carga.datos!.p.variante_elegida ?? carga.datos!.p.borradores[0]?.variante ?? null); } },
    [carga.datos]);

  const b = p?.borradores.find((x) => x.variante === sel) ?? p?.borradores[0];
  const otro = p?.borradores.find((x) => x.variante === contra);
  const diff = useMemo(() => (modo === "comparar" && b && otro ? diferencias(otro.texto, b.texto) : undefined), [modo, b, otro]);

  if (carga.error) return <Mensaje tipo="error">{carga.error}</Mensaje>;
  if (!p || !b || !carga.datos) return <Cargando />;
  const { firmantes, perfil } = carga.datos;
  const firmante = firmantes.find((f) => f.id === p.firmante_id);
  const bloqueado = p.estado === "aprobado" || p.estado === "en_revision";
  const esTitular = perfil.rol === "titular";
  const terminado = p.estado === "aprobado";

  async function hacer(f: () => Promise<Proyecto>, ok?: string) {
    setError(null); setAviso(null);
    try { const n = await f(); setP(n); if (ok) setAviso(ok); return n; }
    catch (e) {
      if (e instanceof ErrorDatos && e.codigo === "revision_con_avisos") { setAvisosPend(e.detalle ?? []); setDialogo("avisos"); return; }
      if (e instanceof ErrorDatos && e.codigo === "conflicto_version") carga.recargar();
      setError((e as Error).message);
    }
  }

  async function word() {
    if (DEMO) { setError(null); setAviso(MENSAJE_DEMO); return; }
    const final = terminado && b!.variante === p!.variante_elegida;
    const blob = await wordBlob(final ? p!.texto_final! : b!.texto, normalizar(p!.diseno_efectivo), !final, p!.titulo);
    const nombre = `${p!.causa.replace(/\//g, "-")} ${b!.nombre}${final ? "" : " (borrador)"}.docx`;
    const r = await descargar(nombre, blob, DOCX, { nombre: "Documento de Word", extensiones: ["docx"] });
    if (r) setAviso(`Word guardado: ${r}`);
  }

  const opcionesDiseno: [string, string, Diseno | null][] = [
    ["juez", firmante ? `El de ${firmante.nombre}` : "El del juez", null],
    ...Object.entries(PREDETERMINADOS).map(([k, v]) => [k, v.nombre, v.diseno] as [string, string, Diseno]),
  ];
  const disenoActual = p.diseno ? (Object.entries(PREDETERMINADOS).find(([, v]) => JSON.stringify(normalizar(v.diseno)) === JSON.stringify(normalizar(p.diseno)))?.[0]
    ?? "propio") : "juez";

  return <div className="mx-auto max-w-7xl">
    <header className="mb-6 flex flex-wrap items-start justify-between gap-4">
      <div className="min-w-0">
        <p className="text-sm text-mudo"><Link to="/" className="hover:underline">Inicio</Link> / Causa {p.causa}</p>
        <h1 className="mt-1 flex flex-wrap items-center gap-3">{p.machote_nombre} <ChipEstado estado={p.estado} /></h1>
        <p className="mt-1 text-mudo">{p.titulo.split(" — ")[1] ?? ""}{firmante ? ` · Firma: ${firmante.nombre}` : " · Sin juez asignado"}</p>
      </div>
      <div className="flex flex-wrap gap-2">
        <Boton variante="principal" grande icono={<Download size={18} />} onClick={word}>Descargar Word</Boton>
        {!bloqueado && esTitular && <Boton grande icono={<FileCheck2 size={18} />} disabled={!p.variante_elegida}
          title={p.variante_elegida ? "" : "Primero elige el borrador"} onClick={() => hacer(() => repo!.aprobar(p.id, p.version), "Acuerdo terminado.")}>Terminar</Boton>}
        {!bloqueado && !esTitular && <Boton grande icono={<Send size={18} />} disabled={!p.variante_elegida}
          onClick={() => hacer(() => repo!.enviar(p.id, p.version), "Enviado a revisión.")}>Enviar a revisión</Boton>}
        {p.estado === "en_revision" && esTitular && <>
          <Boton grande icono={<FileCheck2 size={18} />} onClick={() => hacer(() => repo!.aprobar(p.id, p.version), "Acuerdo aprobado.")}>Aprobar</Boton>
          <Boton grande icono={<Undo2 size={18} />} onClick={() => setDialogo("devolver")}>Devolver</Boton></>}
        {terminado && esTitular && <Boton grande icono={<RotateCcw size={18} />} onClick={() => setDialogo("devolver")}>Reabrir</Boton>}
      </div>
    </header>

    <div className="mb-5 space-y-2">
      {error && <Mensaje tipo="error">{error}</Mensaje>}
      {aviso && <Mensaje tipo="bien">{aviso}</Mensaje>}
      {p.estado === "devuelto" && p.comentarios.length > 0 && <Mensaje tipo="aviso" titulo="Por corregir">{p.comentarios[p.comentarios.length - 1].texto}</Mensaje>}
    </div>

    <div className="grid gap-8 lg:grid-cols-[22rem_minmax(0,1fr)]">
      <aside className="space-y-6">
        <section aria-labelledby="t-borradores">
          <h2 id="t-borradores" className="mb-2">Borradores</h2>
          <p className="mb-3 text-sm text-mudo">Revisa cada uno y elige el que vas a usar.</p>
          <ul className="space-y-2">
            {p.borradores.map((x) => {
              const elegido = p.variante_elegida === x.variante;
              return <li key={x.variante}>
                <div className={cx("rounded-lg border bg-hoja p-3", x.variante === b.variante ? "border-acento ring-2 ring-acento/20" : "border-linea")}>
                  <button type="button" className="w-full text-left" onClick={() => { setSel(x.variante); setModo("ver"); }} aria-pressed={x.variante === b.variante}>
                    <span className="flex items-center justify-between gap-2">
                      <span className="font-bold">{x.nombre}</span>
                      <span className={cx("text-xs", x.hallazgos.some((h) => h.nivel === "error") ? "text-error" : x.hallazgos.length ? "text-aviso" : "text-bien")}>
                        {cuenta(x.hallazgos)}</span>
                    </span>
                    <span className="text-xs text-mudo">{x.texto.split(/\s+/).length} palabras{x.origen === "editado" ? " · editado a mano" : ""}</span>
                  </button>
                  {elegido ? <p className="mt-2 flex items-center gap-1.5 text-sm font-bold text-acento-hondo"><CheckCircle2 size={16} aria-hidden />Es el que se usará</p>
                    : !bloqueado && <Boton variante="fantasma" className="-ml-2 mt-1" onClick={() => { setSel(x.variante); hacer(() => repo!.elegir(p.id, x.variante, p.version)); }}>
                      Usar este</Boton>}
                </div>
              </li>;
            })}
          </ul>
        </section>

        <section aria-labelledby="t-revision">
          <h2 id="t-revision" className="mb-2">Revisión de «{b.nombre}»</h2>
          <Revision hallazgos={b.hallazgos} />
        </section>

        <section aria-labelledby="t-diseno">
          <h2 id="t-diseno" className="mb-2">Diseño del Word</h2>
          <select aria-label="Diseño del Word" className="campo" value={disenoActual} onChange={(e) => {
            const o = opcionesDiseno.find(([k]) => k === e.target.value);
            if (o) hacer(() => repo!.cambiarProyecto(p.id, { diseno: o[2] }, p.version));
          }}>
            {opcionesDiseno.map(([k, t]) => <option key={k} value={k}>{t}</option>)}
            {disenoActual === "propio" && <option value="propio">Personalizado para este acuerdo</option>}
          </select>
          <Boton variante="fantasma" className="-ml-2 mt-1" icono={<Palette size={16} />}
            onClick={() => { setDisenoTmp(normalizar(p.diseno_efectivo)); setGuardarEnJuez(false); setDialogo("diseno"); }}>Ajustar letra, márgenes…</Boton>
        </section>

        <section className="space-y-1 border-t border-linea pt-4">
          {!bloqueado && <Boton variante="fantasma" className="-ml-2 w-full !justify-start" icono={<PencilLine size={16} />} onClick={() => ir(`/acuerdo/${p.id}/respuestas`)}>
            Corregir respuestas del cuestionario</Boton>}
          <Boton variante="fantasma" className="-ml-2 w-full !justify-start" icono={<History size={16} />} onClick={async () => {
            setHistorial(await repo!.historial(p.id, b.variante)); setDialogo("historial");
          }}>Versiones de este borrador</Boton>
          {esTitular && <Boton variante="fantasma" className="-ml-2 w-full !justify-start !text-error" icono={<Trash2 size={16} />} onClick={() => setDialogo("eliminar")}>
            Eliminar acuerdo</Boton>}
        </section>

        {p.comentarios.length > 0 && <section aria-labelledby="t-notas">
          <h2 id="t-notas" className="mb-2">Notas</h2>
          <ul className="space-y-2 text-sm">{p.comentarios.map((c) => <li key={c.id} className="rounded bg-hoja p-3">
            <p>{c.texto}</p><p className="mt-1 text-xs text-mudo">{c.autor_nombre} · {fechaCorta(c.creado_en)}</p></li>)}</ul>
        </section>}
      </aside>

      <section aria-label="Documento" className="min-w-0">
        <div className="mb-3 flex flex-wrap items-center gap-2">
          <div role="tablist" className="flex rounded-md border border-linea bg-hoja p-0.5">
            {([["ver", "Ver"], ["editar", "Editar texto"], ["comparar", "Comparar"]] as const).map(([k, t]) =>
              <button key={k} role="tab" type="button" aria-selected={modo === k} disabled={k === "editar" && bloqueado}
                onClick={() => { setModo(k); if (k === "editar") setTexto(b.texto); if (k === "comparar" && !contra) setContra(p.borradores.find((x) => x.variante !== b.variante)?.variante ?? ""); }}
                className={cx("rounded px-3 py-1.5 text-sm disabled:opacity-40", modo === k ? "bg-tinta text-white" : "text-tinta-suave hover:bg-fondo")}>{t}</button>)}
          </div>
          {modo === "comparar" && <label className="flex items-center gap-2 text-sm"><GitCompare size={16} aria-hidden />contra
            <select className="campo w-auto py-1.5 text-sm" value={contra} onChange={(e) => setContra(e.target.value)}>
              {p.borradores.filter((x) => x.variante !== b.variante).map((x) => <option key={x.variante} value={x.variante}>{x.nombre}</option>)}
            </select>
            {diff && <span className="text-mudo">+{resumen(diff).agregadas} / −{resumen(diff).quitadas} palabras</span>}</label>}
        </div>
        {modo === "editar" ? <div>
          <p className="mb-2 text-sm text-mudo">Escribe libremente. <b>**así**</b> queda en negritas y <i>__así__</i> en cursivas. Se guarda como una nueva versión.</p>
          <textarea aria-label="Texto del borrador" className="campo min-h-[60vh] font-mono text-sm leading-relaxed" value={texto} onChange={(e) => setTexto(e.target.value)} />
          <div className="mt-3 flex gap-2">
            <Boton variante="principal" disabled={texto === b.texto} onClick={async () => {
              const n = await hacer(() => repo!.editarBorrador(p.id, b.variante, texto, p.version), "Versión guardada.");
              if (n) setModo("ver");
            }}>Guardar cambios</Boton>
            <Boton onClick={() => setModo("ver")}>Cancelar</Boton>
          </div>
        </div> : <div className="overflow-auto rounded-lg bg-linea/50 p-4 sm:p-6">
          <Hoja texto={b.texto} diseno={normalizar(p.diseno_efectivo)} borrador={!(terminado && b.variante === p.variante_elegida)} escala={0.8} diff={diff} />
        </div>}
      </section>
    </div>

    <Dialogo abierto={dialogo === "diseno"} titulo="Diseño del Word" ancho="max-w-5xl" onCerrar={() => setDialogo(null)}>
      {disenoTmp && <DisenoEditor valor={disenoTmp} onCambio={setDisenoTmp} muestra={b.texto} />}
      <div className="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-linea pt-4">
        {firmante ? <label className="flex items-center gap-2 text-sm"><input type="checkbox" className="h-4 w-4 accent-acento" checked={guardarEnJuez}
          onChange={(e) => setGuardarEnJuez(e.target.checked)} />Guardarlo también como el diseño de {firmante.nombre}</label> : <span />}
        <div className="flex gap-2">
          <Boton onClick={() => setDialogo(null)}>Cancelar</Boton>
          <Boton variante="principal" onClick={async () => {
            if (guardarEnJuez && firmante) {
              await repo!.guardarFirmante({ ...firmante, diseno: disenoTmp! });
              await hacer(() => repo!.cambiarProyecto(p.id, { diseno: null }, p.version), `Diseño guardado para ${firmante.nombre}.`);
            } else await hacer(() => repo!.cambiarProyecto(p.id, { diseno: disenoTmp }, p.version), "Diseño aplicado a este acuerdo.");
            setDialogo(null);
          }}>Aplicar</Boton>
        </div>
      </div>
    </Dialogo>

    <Dialogo abierto={dialogo === "avisos"} titulo="Antes de terminar, revisa estos avisos" onCerrar={() => setDialogo(null)}>
      <Revision hallazgos={avisosPend} />
      <p className="mt-4 text-sm text-mudo">Son avisos, no errores: si ya los revisaste, puedes terminar el acuerdo.</p>
      <div className="mt-5 flex justify-end gap-2">
        <Boton onClick={() => setDialogo(null)}>Volver a revisar</Boton>
        <Boton variante="principal" onClick={async () => { setDialogo(null); await hacer(() => repo!.aprobar(p.id, p.version, true), "Acuerdo terminado."); }}>
          Terminar de todos modos</Boton>
      </div>
    </Dialogo>

    <Dialogo abierto={dialogo === "devolver"} titulo={terminado ? "Reabrir para corregir" : "Devolver para corregir"} onCerrar={() => setDialogo(null)}>
      <label htmlFor="coment" className="etiqueta">¿Qué hay que corregir?</label>
      <textarea id="coment" className="campo min-h-24" value={comentario} onChange={(e) => setComentario(e.target.value)} />
      <div className="mt-5 flex justify-end gap-2">
        <Boton onClick={() => setDialogo(null)}>Cancelar</Boton>
        <Boton variante="principal" disabled={!comentario.trim()} onClick={async () => {
          setDialogo(null); await hacer(() => repo!.devolver(p.id, p.version, comentario), "Listo para corregir."); setComentario("");
        }}>{terminado ? "Reabrir" : "Devolver"}</Boton>
      </div>
    </Dialogo>

    <Dialogo abierto={dialogo === "eliminar"} titulo="¿Eliminar este acuerdo?" onCerrar={() => setDialogo(null)}>
      <p>Se quitará de la lista. Queda registrado en la bitácora.</p>
      <div className="mt-5 flex justify-end gap-2">
        <Boton onClick={() => setDialogo(null)}>Cancelar</Boton>
        <Boton variante="peligro" onClick={async () => { await repo!.eliminar(p.id); ir("/"); }}>Eliminar</Boton>
      </div>
    </Dialogo>

    <Dialogo abierto={dialogo === "historial"} titulo={`Versiones de «${b.nombre}»`} ancho="max-w-3xl" onCerrar={() => setDialogo(null)}>
      <ul className="max-h-[60vh] space-y-3 overflow-auto">
        {historial.map((h) => <li key={h.numero} className="rounded border border-linea p-3">
          <p className="text-sm font-bold">Versión {h.numero} · {h.origen === "editado" ? "editada a mano" : "generada"} {h.creado_en && `· ${fechaCorta(h.creado_en)}`}</p>
          <p className="mt-1 line-clamp-3 text-sm text-mudo">{h.texto.replace(/\*\*|__/g, "").slice(0, 400)}</p>
          {!bloqueado && h.texto !== b.texto && <Boton variante="fantasma" className="-ml-2 mt-1" onClick={async () => {
            setDialogo(null); await hacer(() => repo!.editarBorrador(p.id, b.variante, h.texto, p.version), `Se restauró la versión ${h.numero}.`);
          }}>Restaurar esta versión</Boton>}
        </li>)}
      </ul>
    </Dialogo>
  </div>;
}

export function CorregirRespuestas() {
  const { id = "" } = useParams();
  const ir = useNavigate();
  const { repo } = useDatos();
  const carga = useCarga(async (r) => {
    const p = await r.proyecto(id);
    return { p, m: (await r.machotes(true)).find((x) => x.id === p.machote_id)!, firmantes: await r.firmantes(), juzgado: await r.juzgado(),
      parciales: (await r.parciales()).bloques };
  }, [id]);
  const [error, setError] = useState<string | null>(null);
  const [ocupado, setOcupado] = useState(false);
  if (carga.error) return <Mensaje tipo="error">{carga.error}</Mensaje>;
  if (!carga.datos) return <Cargando />;
  const { p, m, firmantes, juzgado, parciales } = carga.datos;
  return <div>
    <p className="text-sm text-mudo"><Link to={`/acuerdo/${p.id}`} className="hover:underline">← Volver al acuerdo</Link></p>
    <h1 className="mb-6 mt-1">Corregir respuestas · {p.causa}</h1>
    <Cuestionario machote={m} parciales={parciales} firmantes={firmantes} juzgado={juzgado} inicial={{ ...p.respuestas, firmante: p.firmante_id }}
      escrito={p.escrito} textoTerminar="Volver a generar borradores" ocupado={ocupado} error={error} onTerminar={async (respuestas) => {
        setOcupado(true);
        try { await repo!.cambiarProyecto(p.id, { respuestas, firmante_id: respuestas.firmante || null }, p.version); ir(`/acuerdo/${p.id}`); }
        catch (e: any) { setError(e.message); } finally { setOcupado(false); }
      }} />
  </div>;
}

