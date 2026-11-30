import { Link } from "react-router-dom";
import { Cargando, Encabezado, Mensaje, fechaCorta } from "@/componentes/ui";
import { useCarga } from "@/datos/proveedor";

const ACCIONES: Record<string, string> = {
  crear: "Creó", editar: "Editó", editar_borrador: "Editó un borrador de", elegir_variante: "Eligió borrador en", enviar_revision: "Envió a revisión",
  aprobar: "Terminó", devolver: "Reabrió", eliminar: "Eliminó", descargar_word: "Descargó el Word de", importar_respaldo: "Restauró un respaldo de",
};
const ENTIDADES: Record<string, string> = { proyecto: "un acuerdo", firmante: "un juez", machote: "un tipo de acuerdo", parciales: "los bloques comunes",
  juzgado: "los datos del juzgado", base: "la base" };

export default function Bitacora() {
  const ev = useCarga((r) => r.bitacora());
  return <div className="mx-auto max-w-3xl">
    <p className="text-sm text-mudo"><Link to="/ajustes" className="hover:underline">← Ajustes</Link></p>
    <Encabezado titulo="Bitácora" detalle="Todo lo que se hizo, en orden. No se puede modificar." />
    {ev.error && <Mensaje tipo="error">{ev.error}</Mensaje>}
    {!ev.datos ? <Cargando /> : <ol className="divide-y divide-linea rounded-lg border border-linea bg-hoja">
      {ev.datos.map((e) => <li key={e.id} className="flex flex-wrap justify-between gap-2 px-5 py-3 text-sm">
        <span>{ACCIONES[e.accion] ?? e.accion} {ENTIDADES[e.entidad] ?? e.entidad}
          {e.detalle?.causa && <b> · causa {e.detalle.causa}</b>}{e.detalle?.nombre && <b> · {e.detalle.nombre}</b>}</span>
        <time className="text-mudo" dateTime={e.creado_en}>{fechaCorta(e.creado_en)}</time>
      </li>)}
      {!ev.datos.length && <li className="px-5 py-8 text-center text-mudo">Aún no hay movimientos.</li>}
    </ol>}
  </div>;
}
