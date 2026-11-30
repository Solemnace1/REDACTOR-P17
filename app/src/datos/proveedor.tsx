/** Elige el conector según Ajustes → Conexión y lo comparte con toda la app. */
import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from "react";
import { guardado } from "./almacen";
import { RepositorioLocal } from "./local";
import { RepositorioServidor, type Conexion } from "./servidor";
import type { Repositorio } from "./tipos";

export type ConfigConexion = { tipo: "local" } | ({ tipo: "servidor" } & Conexion);
const CLAVE = "redactor.conexion";

export function leerConexion(): ConfigConexion {
  try {
    const c = JSON.parse(guardado.leer(CLAVE) ?? "");
    if (c?.tipo === "servidor" && c.url && c.correo) return c;
  } catch { /* sin configurar */ }
  return { tipo: "local" };
}

interface Valor {
  repo: Repositorio | null;
  local: RepositorioLocal | null;
  conexion: ConfigConexion;
  error: string | null;
  /** Cambia de conector. Para el servidor hace falta entrar con contraseña. */
  conectar(c: ConfigConexion, contrasena?: string, totp?: string): Promise<void>;
  /** Avisa que algo cambió para que las vistas recarguen. */
  version: number;
  refrescar(): void;
}

const Ctx = createContext<Valor | null>(null);

export function ProveedorDatos({ children, inicial }: { children: ReactNode; inicial?: Repositorio }) {
  const [conexion, setConexion] = useState<ConfigConexion>(leerConexion);
  const [local, setLocal] = useState<RepositorioLocal | null>(null);
  const [repo, setRepo] = useState<Repositorio | null>(inicial ?? null);
  const [error, setError] = useState<string | null>(null);
  const [version, setVersion] = useState(0);

  useEffect(() => {
    if (inicial) return;
    let vivo = true;
    RepositorioLocal.abrir().then(async (r) => {
      // En la demo arranca con un juez ficticio para poder probar de inmediato.
      if (import.meta.env.MODE === "web" && !(await r.firmantes()).length) {
        await r.guardarFirmante({ nombre: "Lizbeth Chávez Jurado", genero: "f", cargo: "Jueza de Control del Sistema Penal Acusatorio del Distrito Judicial Morelos",
          diseno: (await import("@/motor/diseno")).DISENO_BASE });
        await r.guardarPerfil({ nombre: "Usuario de prueba", iniciales: "up" });
      }
      if (!vivo) return;
      setLocal(r);
      // Si estaba configurado el servidor, arranca en local y pide entrar desde Ajustes.
      setRepo(r);
    }).catch((e) => setError(`No se pudo abrir la base de datos local: ${e?.message ?? e}`));
    return () => { vivo = false; };
  }, [inicial]);

  const conectar = useCallback(async (c: ConfigConexion, contrasena?: string, totp?: string) => {
    if (c.tipo === "local") {
      guardado.poner(CLAVE, JSON.stringify(c));
      setConexion(c);
      if (local) setRepo(local);
    } else {
      const s = new RepositorioServidor(c);
      await s.entrar(contrasena ?? "", totp);
      guardado.poner(CLAVE, JSON.stringify({ tipo: "servidor", url: c.url, correo: c.correo }));
      setConexion(c);
      setRepo(s);
    }
    setVersion((v) => v + 1);
  }, [local]);

  const refrescar = useCallback(() => setVersion((v) => v + 1), []);

  return <Ctx.Provider value={{ repo, local: local ?? (inicial instanceof RepositorioLocal ? inicial : null), conexion, error, conectar, version, refrescar }}>
    {children}
  </Ctx.Provider>;
}

export function useDatos(): Valor {
  const v = useContext(Ctx);
  if (!v) throw new Error("useDatos fuera de ProveedorDatos");
  return v;
}

/** Carga asíncrona simple atada al repositorio y a `version`. */
export function useCarga<T>(f: (r: Repositorio) => Promise<T>, deps: unknown[] = []): { datos: T | undefined; error: string | null; cargando: boolean;
  recargar(): void } {
  const { repo, version } = useDatos();
  const [estado, setEstado] = useState<{ datos?: T; error: string | null; cargando: boolean }>({ error: null, cargando: true });
  const [n, setN] = useState(0);
  useEffect(() => {
    if (!repo) return;
    let vivo = true;
    setEstado((e) => ({ ...e, cargando: true }));
    f(repo).then((datos) => vivo && setEstado({ datos, error: null, cargando: false }))
      .catch((e) => vivo && setEstado({ error: e?.message ?? String(e), cargando: false }));
    return () => { vivo = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [repo, version, n, ...deps]);
  return { datos: estado.datos, error: estado.error, cargando: estado.cargando, recargar: () => setN((x) => x + 1) };
}
