/** Una pregunta del cuestionario, del tipo que sea. */
import { Plus, Trash2 } from "lucide-react";
import type { Firmante } from "@/datos/tipos";
import type { Pregunta } from "@/motor/tipos";
import { Boton, cx } from "./ui";

const CAMPOS: Record<string, { etiqueta: string; tipo?: string; ph?: string }> = {
  nombre: { etiqueta: "Nombre completo", ph: "Como aparece en el escrito" },
  domicilio: { etiqueta: "Domicilio", ph: "Calle, número y colonia" },
  telefono: { etiqueta: "Teléfono", tipo: "tel" },
  correo: { etiqueta: "Correo", tipo: "email", ph: "nombre@ejemplo.gob.mx" },
};

function Genero({ valor, onCambio, id }: { valor: string; onCambio(v: string): void; id: string }) {
  return <div role="radiogroup" aria-label="Género" className="flex overflow-hidden rounded border border-linea">
    {[["m", "Hombre"], ["f", "Mujer"]].map(([v, t]) => <button key={v} type="button" role="radio" aria-checked={valor === v} id={`${id}-${v}`}
      onClick={() => onCambio(v)} className={cx("px-3 py-2 text-sm", valor === v ? "bg-acento text-white" : "bg-hoja text-tinta-suave hover:bg-fondo")}>{t}</button>)}
  </div>;
}

/** Propone "Mujer" u "Hombre" a partir del primer nombre; la persona siempre puede cambiarlo. */
const FEMENINOS = new Set(["isabel", "carmen", "raquel", "beatriz", "ruth", "ester", "esther", "luz", "mercedes", "ines", "inés", "pilar", "rocio", "rocío",
  "consuelo", "dolores", "lourdes", "soledad", "belen", "belén", "abigail", "itzel", "miriam", "myriam", "liz", "lizbeth", "elizabeth", "ivet", "ivette",
  "noemi", "noemí", "edith", "judith", "karen", "jazmin", "jazmín", "yazmin", "yazmín", "maribel", "mabel", "nicole", "michelle", "jennifer", "araceli",
  "guadalupe", "rosario", "trinidad", "montserrat", "estefany", "nayeli", "yuridia", "zulema", "maricel", "flor", "yolanda", "concepcion", "concepción"]);
const MASCULINOS_A = new Set(["bautista", "joshua", "luca", "elias", "elías", "jeremias", "jeremías", "matias", "matías", "tobias", "tobías", "isaias", "isaías", "garcia"]);
export function generoProbable(nombre: string): "m" | "f" | null {
  const n = nombre.trim().split(/\s+/)[0]?.toLowerCase().replace(/[.,]/g, "") ?? "";
  if (n.length < 2 || ["lic", "licda", "licenciado", "licenciada", "c", "dr", "dra"].includes(n)) return null;
  if (FEMENINOS.has(n) || n === "maria" || n === "maría") return "f";
  if (MASCULINOS_A.has(n)) return "m";
  return n.endsWith("a") ? "f" : "m";
}

function Personas({ p, valor, onCambio }: { p: Pregunta; valor: any[]; onCambio(v: any[]): void }) {
  const lista = valor?.length ? valor : [{ genero: "m" }];
  const campos = p.campos ?? ["nombre", "genero"];
  const poner = (i: number, k: string, v: string) => onCambio(lista.map((x, j) => {
    if (j !== i) return x;
    const n = { ...x, [k]: v };
    if (k === "genero") n.genero_elegido = true;
    if (k === "nombre" && !x.genero_elegido) n.genero = generoProbable(v) ?? x.genero ?? "m";
    return n;
  }));
  return <div className="space-y-3">
    {lista.map((x, i) => <div key={i} className="rounded-md border border-linea bg-hoja p-3">
      <div className="flex flex-wrap items-end gap-3">
        <label className="min-w-[14rem] flex-1">
          <span className="sr-only">{p.etiqueta} {i + 1}: nombre</span>
          <input className="campo" value={x.nombre ?? ""} placeholder={CAMPOS.nombre.ph} onChange={(e) => poner(i, "nombre", e.target.value)}
            aria-label={`${p.etiqueta}${lista.length > 1 ? ` ${i + 1}` : ""}: nombre completo`} />
        </label>
        <Genero id={`${p.id}-${i}`} valor={x.genero ?? "m"} onCambio={(v) => poner(i, "genero", v)} />
        {lista.length > 1 && <button type="button" onClick={() => onCambio(lista.filter((_, j) => j !== i))} className="rounded p-2 text-mudo hover:text-error"
          aria-label={`Quitar a ${x.nombre || "esta persona"}`}><Trash2 size={18} /></button>}
      </div>
      {campos.filter((c) => !["nombre", "genero"].includes(c)).length > 0 && <div className="mt-3 grid gap-3 sm:grid-cols-2">
        {campos.filter((c) => !["nombre", "genero"].includes(c)).map((c) => <label key={c} className={c === "domicilio" ? "sm:col-span-2" : ""}>
          <span className="text-xs text-mudo">{CAMPOS[c]?.etiqueta ?? c}</span>
          <input className="campo mt-0.5" type={CAMPOS[c]?.tipo ?? "text"} value={x[c] ?? ""} placeholder={CAMPOS[c]?.ph}
            onChange={(e) => poner(i, c, e.target.value)} />
        </label>)}
      </div>}
    </div>)}
    {p.multiple && <Boton variante="fantasma" icono={<Plus size={16} />} onClick={() => onCambio([...lista, { genero: "m" }])}>Agregar otra persona</Boton>}
  </div>;
}

export function CampoPregunta({ p, valor, onCambio, firmantes }: { p: Pregunta; valor: any; onCambio(v: any): void; firmantes: Firmante[] }) {
  const id = `p-${p.id}`;
  const v = valor ?? p.por_defecto ?? "";
  const titulo = <span className="etiqueta">{p.etiqueta}{p.requerido && <span className="text-error" aria-hidden> *</span>}</span>;
  const ayuda = p.ayuda && <p className="ayuda" id={`${id}-ayuda`}>{p.ayuda}</p>;
  let control;
  switch (p.tipo) {
    case "personas":
      return <fieldset><legend className="etiqueta">{p.etiqueta}{p.requerido && <span className="text-error" aria-hidden> *</span>}</legend>
        <Personas p={p} valor={valor} onCambio={onCambio} />{ayuda}</fieldset>;
    case "sino":
      return <fieldset><legend className="etiqueta">{p.etiqueta}</legend>
        <div role="radiogroup" className="flex gap-2">
          {[[true, "Sí"], [false, "No"]].map(([b, t]) => <button key={String(b)} type="button" role="radio" aria-checked={valor === b}
            onClick={() => onCambio(b)} className={cx("min-w-20 rounded border px-4 py-2", valor === b ? "border-acento bg-acento-claro font-bold text-acento-hondo"
              : "border-linea bg-hoja hover:border-acento")}>{t as string}</button>)}
        </div>{ayuda}</fieldset>;
    case "select":
      control = <select id={id} className="campo" value={v} onChange={(e) => onCambio(e.target.value)}>
        {p.opciones?.map((o) => <option key={o.valor} value={o.valor}>{o.etiqueta}</option>)}</select>;
      break;
    case "firmante":
      control = <select id={id} className="campo" value={valor ?? ""} onChange={(e) => onCambio(e.target.value || null)}>
        <option value="">— Elige al juez —</option>
        {firmantes.filter((f) => f.activo).map((f) => <option key={f.id} value={f.id}>{f.nombre}</option>)}</select>;
      break;
    case "parrafo":
      control = <textarea id={id} className="campo min-h-28" value={v} onChange={(e) => onCambio(e.target.value)} />;
      break;
    default: {
      const tipo = { fecha: "date", hora: "time", numero: "number", correo: "email" }[p.tipo as string] ?? "text";
      control = <input id={id} className={cx("campo", ["fecha", "hora", "numero"].includes(p.tipo) && "max-w-xs")} type={tipo} value={v}
        inputMode={p.tipo === "numero" ? "numeric" : undefined} aria-describedby={p.ayuda ? `${id}-ayuda` : undefined}
        onChange={(e) => onCambio(p.tipo === "numero" ? (e.target.value === "" ? "" : e.target.value) : e.target.value)} />;
    }
  }
  return <div><label htmlFor={id}>{titulo}</label>{control}{ayuda}</div>;
}
