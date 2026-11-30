/** Controles del diseño del Word, con muestra en vivo. */
import { FUENTES, PREDETERMINADOS, normalizar, type Diseno } from "@/motor/diseno";
import { Hoja } from "./Hoja";
import { cx } from "./ui";

export const MUESTRA = `**____.- DESIGNACIÓN DE DEFENSORA PÚBLICA PENAL:**

**CHIHUAHUA, CHIHUAHUA, A VEINTE DE NOVIEMBRE DE DOS MIL VEINTISÉIS.**

Téngase por recibido a las diez horas con treinta y cuatro minutos del día diecinueve de noviembre de dos mil veintiséis el oficio número **CDP/0260/11/2026**, mediante el cual se informa que la licenciada **MARIANA LÓPEZ FIERRO** será quien lleve la defensa técnica del imputado C. **JUAN PÉREZ SOTO**, dentro de la causa penal número **1067/2026**.

**NOTIFÍQUESE.-**

1.1. A la Defensora Pública Penal, la licenciada Mariana López Fierro [mlopez@ejemplo.gob.mx].

__En la inteligencia de que, en caso de no lograr la notificación de manera personal, deberá realizarse a través de ESTRADOS.__

ejr
`;

function Numero({ etiqueta, valor, min, max, paso, onCambio, sufijo, ancho = "w-24" }: { etiqueta: string; valor: number; min: number; max: number; paso: number;
  onCambio(n: number): void; sufijo?: string; ancho?: string }) {
  return <label className="block">
    <span className="text-xs text-mudo">{etiqueta}</span>
    <span className="mt-0.5 flex items-center gap-1.5">
      <input type="number" className={cx("campo py-2", ancho)} value={valor} min={min} max={max} step={paso} onChange={(e) => onCambio(Number(e.target.value))} />
      {sufijo && <span className="text-sm text-mudo">{sufijo}</span>}
    </span>
  </label>;
}

function Interruptor({ etiqueta, valor, onCambio }: { etiqueta: string; valor: boolean; onCambio(b: boolean): void }) {
  return <label className="flex cursor-pointer items-center justify-between gap-3 py-1.5">
    <span className="text-sm">{etiqueta}</span>
    <button type="button" role="switch" aria-checked={valor} onClick={() => onCambio(!valor)}
      className={cx("relative h-6 w-11 shrink-0 rounded-full transition-colors", valor ? "bg-acento" : "bg-linea")}>
      <span className={cx("absolute left-0 top-0.5 h-5 w-5 rounded-full bg-white shadow transition-transform", valor ? "translate-x-[22px]" : "translate-x-0.5")} />
    </button>
  </label>;
}

export function DisenoEditor({ valor, onCambio, muestra = MUESTRA }: { valor: Diseno; onCambio(d: Diseno): void; muestra?: string }) {
  const d = normalizar(valor);
  const poner = (c: Partial<Diseno>) => onCambio(normalizar({ ...d, ...c }));
  return <div className="grid gap-6 lg:grid-cols-[20rem_minmax(0,1fr)]">
    <div className="space-y-5">
      <div>
        <p className="etiqueta">Empezar de</p>
        <div className="flex flex-wrap gap-1.5">
          {Object.entries(PREDETERMINADOS).map(([k, p]) => <button key={k} type="button" onClick={() => onCambio({ ...p.diseno, membrete: d.membrete })}
            className="rounded-full border border-linea bg-hoja px-3 py-1 text-xs hover:border-acento">{p.nombre}</button>)}
        </div>
      </div>
      <div className="grid grid-cols-2 gap-3">
        <label className="col-span-2 block">
          <span className="text-xs text-mudo">Letra</span>
          <select className="campo mt-0.5 py-2" value={d.fuente} onChange={(e) => poner({ fuente: e.target.value })}>
            {FUENTES.map((f) => <option key={f}>{f}</option>)}
          </select>
        </label>
        <Numero etiqueta="Tamaño" valor={d.tamano} min={9} max={16} paso={0.5} sufijo="pt" onCambio={(n) => poner({ tamano: n })} />
        <label className="block">
          <span className="text-xs text-mudo">Interlineado</span>
          <select className="campo mt-0.5 py-2" value={d.interlineado} onChange={(e) => poner({ interlineado: Number(e.target.value) })}>
            {[1, 1.15, 1.5, 2, 2.5].map((n) => <option key={n} value={n}>{n === 1 ? "Sencillo" : n === 2 ? "Doble" : n}</option>)}
          </select>
        </label>
        <label className="block">
          <span className="text-xs text-mudo">Alineación</span>
          <select className="campo mt-0.5 py-2" value={d.alineacion} onChange={(e) => poner({ alineacion: e.target.value as Diseno["alineacion"] })}>
            <option value="justificado">Justificado</option><option value="izquierda">Izquierda</option>
          </select>
        </label>
        <label className="block">
          <span className="text-xs text-mudo">Papel</span>
          <select className="campo mt-0.5 py-2" value={d.papel} onChange={(e) => poner({ papel: e.target.value as Diseno["papel"] })}>
            <option value="carta">Carta</option><option value="oficio">Oficio</option>
          </select>
        </label>
      </div>
      <fieldset>
        <legend className="etiqueta">Márgenes (cm)</legend>
        <div className="grid grid-cols-4 gap-2">
          {(["sup", "inf", "izq", "der"] as const).map((k) => <Numero key={k} etiqueta={{ sup: "Arriba", inf: "Abajo", izq: "Izq.", der: "Der." }[k]}
            ancho="w-full px-2" valor={d.margenes[k]} min={0.5} max={6} paso={0.25} onCambio={(n) => poner({ margenes: { ...d.margenes, [k]: n } })} />)}
        </div>
      </fieldset>
      <div className="divide-y divide-linea rounded-md border border-linea bg-hoja px-3">
        <Interruptor etiqueta="Sangría en la primera línea" valor={d.sangria} onCambio={(b) => poner({ sangria: b })} />
        <Interruptor etiqueta="Encabezado centrado" valor={d.encabezado_centrado} onCambio={(b) => poner({ encabezado_centrado: b })} />
        <Interruptor etiqueta="Rubro subrayado" valor={d.encabezado_subrayado} onCambio={(b) => poner({ encabezado_subrayado: b })} />
        <Interruptor etiqueta="Correos en azul" valor={!!d.correos_color} onCambio={(b) => poner({ correos_color: b ? "1F4E9E" : null })} />
        <Interruptor etiqueta="Número de página" valor={d.numerar_paginas} onCambio={(b) => poner({ numerar_paginas: b })} />
        <Interruptor etiqueta="Marca «BORRADOR» si no está terminado" valor={d.marca_borrador} onCambio={(b) => poner({ marca_borrador: b })} />
      </div>
      <Numero etiqueta="Espacio después de cada párrafo" valor={d.espacio_parrafos} min={0} max={24} paso={2} sufijo="pt" onCambio={(n) => poner({ espacio_parrafos: n })} />
      <label className="block">
        <span className="text-xs text-mudo">Membrete (arriba de cada hoja, opcional)</span>
        <textarea className="campo mt-0.5 min-h-16 text-sm" value={d.membrete ?? ""} placeholder={"PODER JUDICIAL DEL ESTADO DE CHIHUAHUA\nJuzgado de Control"}
          onChange={(e) => poner({ membrete: e.target.value || null })} />
      </label>
    </div>
    <div className="min-w-0 overflow-auto rounded-lg bg-linea/50 p-4" aria-label="Muestra del diseño">
      <Hoja texto={muestra} diseno={d} borrador escala={0.55} />
    </div>
  </div>;
}
