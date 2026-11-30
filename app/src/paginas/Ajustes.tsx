/** Ajustes: tus datos, el juzgado, dónde se guarda (este equipo o el servidor del juzgado) y respaldos. */
import { Database, FolderOpen, HardDriveDownload, HardDriveUpload, ListChecks, ScrollText, Server } from "lucide-react";
import { useEffect, useState, type ReactNode } from "react";
import { Link } from "react-router-dom";
import { Boton, Cargando, Encabezado, Mensaje, cx } from "@/componentes/ui";
import { descargar, escritorio } from "@/datos/almacen";
import { useCarga, useDatos } from "@/datos/proveedor";
import { RepositorioServidor } from "@/datos/servidor";
import { DEMO } from "@/demo";
import type { Juzgado, Perfil } from "@/datos/tipos";

function Tarjeta({ titulo, detalle, children }: { titulo: string; detalle?: string; children: ReactNode }) {
  return <section className="rounded-lg border border-linea bg-hoja p-6" aria-label={titulo}>
    <h2>{titulo}</h2>{detalle && <p className="mt-1 text-sm text-mudo">{detalle}</p>}<div className="mt-4">{children}</div>
  </section>;
}

function Resultado({ r }: { r: { tipo: "bien" | "error"; t: string } | null }) {
  return r ? <div className="mt-3"><Mensaje tipo={r.tipo}>{r.t}</Mensaje></div> : null;
}

export default function Ajustes() {
  const { repo, local, conexion, conectar, refrescar } = useDatos();
  const carga = useCarga(async (r) => ({ perfil: await r.perfil(), juzgado: await r.juzgado() }));
  const [perfil, setPerfil] = useState<Perfil | null>(null);
  const [juzgado, setJuzgado] = useState<Juzgado | null>(null);
  const [res, setRes] = useState<Record<string, { tipo: "bien" | "error"; t: string } | null>>({});
  const [srv, setSrv] = useState({ url: conexion.tipo === "servidor" ? conexion.url : "", correo: conexion.tipo === "servidor" ? conexion.correo : "", contrasena: "", totp: "" });
  const [ruta, setRuta] = useState<string | null>(null);
  useEffect(() => { if (carga.datos) { setPerfil(carga.datos.perfil); setJuzgado(carga.datos.juzgado); } }, [carga.datos]);
  useEffect(() => { escritorio()?.rutaBD().then(setRuta); }, []);
  const poner = (k: string, tipo: "bien" | "error", t: string) => setRes((r) => ({ ...r, [k]: { tipo, t } }));
  const intentar = async (k: string, f: () => Promise<string>) => { try { poner(k, "bien", await f()); } catch (e: any) { poner(k, "error", e.message); } };

  if (carga.error) return <Mensaje tipo="error">{carga.error}</Mensaje>;
  if (!perfil || !juzgado) return <Cargando />;
  const enServidor = repo?.tipo === "servidor";

  return <div className="mx-auto max-w-3xl space-y-6">
    <Encabezado titulo="Ajustes" />

    <Tarjeta titulo="Tus datos" detalle={enServidor ? "Vienen de tu cuenta en el servidor del juzgado." : "Tus iniciales van al pie de cada acuerdo."}>
      <div className="grid gap-4 sm:grid-cols-[1fr_10rem]">
        <label><span className="etiqueta">Nombre</span><input className="campo" disabled={enServidor} value={perfil.nombre} onChange={(e) => setPerfil({ ...perfil, nombre: e.target.value })} /></label>
        <label><span className="etiqueta">Iniciales</span><input className="campo" disabled={enServidor} value={perfil.iniciales} maxLength={12}
          onChange={(e) => setPerfil({ ...perfil, iniciales: e.target.value })} /></label>
      </div>
      {!enServidor && local && <Boton className="mt-4" variante="principal" onClick={() => intentar("perfil", async () => { await local.guardarPerfil(perfil); refrescar(); return "Guardado."; })}>
        Guardar</Boton>}
      <Resultado r={res.perfil ?? null} />
    </Tarjeta>

    <Tarjeta titulo="Juzgado" detalle="La ciudad va en el encabezado de cada acuerdo; el domicilio, donde se cita a audiencia.">
      <div className="grid gap-4">
        <label><span className="etiqueta">Nombre del juzgado</span><input className="campo" value={juzgado.nombre} onChange={(e) => setJuzgado({ ...juzgado, nombre: e.target.value })} /></label>
        <label><span className="etiqueta">Ciudad (así sale en el encabezado)</span><input className="campo" value={juzgado.ciudad}
          onChange={(e) => setJuzgado({ ...juzgado, ciudad: e.target.value.toUpperCase() })} /></label>
        <label><span className="etiqueta">Domicilio del tribunal</span><input className="campo" value={juzgado.domicilio ?? ""}
          onChange={(e) => setJuzgado({ ...juzgado, domicilio: e.target.value || null })} /></label>
      </div>
      <Boton className="mt-4" variante="principal" onClick={() => intentar("juzgado", async () => { await repo!.guardarJuzgado(juzgado); refrescar(); return "Guardado."; })}>Guardar</Boton>
      <Resultado r={res.juzgado ?? null} />
    </Tarjeta>

    <Tarjeta titulo="Dónde se guardan los acuerdos" detalle="Por defecto, en este equipo. Si el juzgado instala el servidor central, aquí se conecta para compartir acuerdos y machotes con todos.">
      <div role="radiogroup" className="grid gap-2 sm:grid-cols-2">
        {([["local", "Este equipo", "Sin internet. Solo tú ves tus acuerdos.", Database], ["servidor", "Servidor del juzgado", "Base de datos central (PostgreSQL). Requiere cuenta.", Server]] as const)
          .map(([k, t, d, I]) => <button key={k} type="button" role="radio" aria-checked={(repo?.tipo ?? "local") === k}
            onClick={() => k === "local" ? conectar({ tipo: "local" }).then(() => poner("conexion", "bien", "Ahora se guarda en este equipo.")) : setSrv({ ...srv })}
            className={cx("flex gap-3 rounded-md border p-4 text-left", (repo?.tipo ?? "local") === k ? "border-acento bg-acento-claro" : "border-linea hover:border-acento")}>
            <I className="mt-0.5 shrink-0 text-acento" aria-hidden /><span><span className="block font-bold">{t}</span><span className="text-sm text-mudo">{d}</span></span>
          </button>)}
      </div>
      <details className="mt-4 rounded-md border border-linea p-4" open={conexion.tipo === "servidor" || !!srv.url}>
        <summary className="cursor-pointer font-bold">Conectar al servidor del juzgado</summary>
        <div className="mt-4 grid gap-3">
          <label><span className="etiqueta">Dirección del servidor</span><input className="campo" placeholder="https://redactor.juzgado.gob.mx" value={srv.url}
            onChange={(e) => setSrv({ ...srv, url: e.target.value.trim() })} /></label>
          <div className="grid gap-3 sm:grid-cols-2">
            <label><span className="etiqueta">Correo</span><input className="campo" type="email" value={srv.correo} onChange={(e) => setSrv({ ...srv, correo: e.target.value.trim() })} /></label>
            <label><span className="etiqueta">Contraseña</span><input className="campo" type="password" autoComplete="current-password" value={srv.contrasena}
              onChange={(e) => setSrv({ ...srv, contrasena: e.target.value })} /></label>
          </div>
          <label className="max-w-xs"><span className="etiqueta">Código de verificación (si tu cuenta lo pide)</span><input className="campo" inputMode="numeric" value={srv.totp}
            onChange={(e) => setSrv({ ...srv, totp: e.target.value })} /></label>
          <div className="flex flex-wrap gap-2">
            <Boton disabled={!/^https?:\/\//.test(srv.url)} onClick={() => intentar("conexion", () => RepositorioServidor.probar(srv.url))}>Probar dirección</Boton>
            <Boton variante="principal" disabled={!/^https?:\/\//.test(srv.url) || !srv.correo || !srv.contrasena}
              onClick={() => intentar("conexion", async () => { await conectar({ tipo: "servidor", url: srv.url, correo: srv.correo }, srv.contrasena, srv.totp);
                setSrv({ ...srv, contrasena: "", totp: "" }); return "Conectado. Desde ahora se guarda en el servidor del juzgado."; })}>Conectar</Boton>
          </div>
          <p className="ayuda">Lo que ya tienes en este equipo no se borra: puedes volver a «Este equipo» cuando quieras.</p>
        </div>
      </details>
      <Resultado r={res.conexion ?? null} />
    </Tarjeta>

    {local && !DEMO && <Tarjeta titulo="Copia de seguridad" detalle="Un solo archivo con todos tus acuerdos, jueces y machotes de este equipo.">
      {ruta && <p className="mb-3 break-all text-sm text-mudo">Archivo de datos: <span className="font-mono text-xs">{ruta}</span></p>}
      <div className="flex flex-wrap gap-2">
        <Boton icono={<HardDriveDownload size={16} />} onClick={() => intentar("respaldo", async () => {
          const r = await descargar(`Redactor P17 respaldo ${new Date().toISOString().slice(0, 10)}.sqlite`, await local.exportar(), "application/x-sqlite3",
            { nombre: "Respaldo de Redactor P17", extensiones: ["sqlite"] });
          return r ? `Respaldo guardado: ${r}` : "Cancelado.";
        })}>Guardar respaldo</Boton>
        <label className="inline-flex cursor-pointer items-center gap-2 rounded border border-linea bg-hoja px-3.5 py-2 text-sm font-bold hover:border-acento">
          <HardDriveUpload size={16} aria-hidden />Restaurar respaldo
          <input type="file" accept=".sqlite,application/x-sqlite3" className="sr-only" onChange={async (e) => {
            const f = e.target.files?.[0];
            if (!f) return;
            if (!confirm("Se reemplazarán los datos de este equipo por los del respaldo. ¿Continuar?")) return;
            await intentar("respaldo", async () => { await local.importar(new Uint8Array(await f.arrayBuffer())); refrescar(); return "Respaldo restaurado."; });
            e.target.value = "";
          }} />
        </label>
        {escritorio() && <Boton variante="fantasma" icono={<FolderOpen size={16} />} onClick={() => escritorio()!.abrirCarpetaDatos()}>Abrir carpeta de datos</Boton>}
      </div>
      <Resultado r={res.respaldo ?? null} />
    </Tarjeta>}

    <Tarjeta titulo="Avanzado">
      <div className="flex flex-wrap gap-2">
        <Link to="/machotes" className="inline-flex items-center gap-2 rounded border border-linea px-3.5 py-2 text-sm font-bold hover:border-acento">
          <ListChecks size={16} aria-hidden />Tipos de acuerdo (machotes)</Link>
        <Link to="/bitacora" className="inline-flex items-center gap-2 rounded border border-linea px-3.5 py-2 text-sm font-bold hover:border-acento">
          <ScrollText size={16} aria-hidden />Bitácora de cambios</Link>
      </div>
      <p className="mt-4 text-xs text-mudo">Redactor P17 {escritorio()?.version ?? "web"} · Un producto de P17 · Emiliano Rascón</p>
    </Tarjeta>
  </div>;
}
