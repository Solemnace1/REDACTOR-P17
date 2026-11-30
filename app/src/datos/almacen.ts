/** Dónde vive el archivo de la base local: en el programa de escritorio, un archivo SQLite en la
 *  carpeta de datos del usuario (lo escribe Electron); en la versión web, IndexedDB del navegador. */

export interface PuenteEscritorio {
  leerBD(): Promise<Uint8Array | null>;
  guardarBD(bytes: Uint8Array): Promise<void>;
  guardarArchivo(nombre: string, bytes: Uint8Array, filtro?: { nombre: string; extensiones: string[] }): Promise<string | null>;
  abrirArchivo(filtro?: { nombre: string; extensiones: string[] }): Promise<Uint8Array | null>;
  abrirCarpetaDatos(): Promise<void>;
  rutaBD(): Promise<string>;
  version: string;
}

declare global {
  interface Window { p17?: PuenteEscritorio }
}

export const escritorio = (): PuenteEscritorio | undefined => (typeof window !== "undefined" ? window.p17 : undefined);

const BD = "redactor-p17", TIENDA = "archivos", CLAVE = "base.sqlite";

/** Algunos navegadores y vistas previas bloquean el almacenamiento: sin él, la app trabaja en memoria. */
function idb(): Promise<IDBDatabase> {
  return new Promise((ok, mal) => {
    const espera = setTimeout(() => mal(new Error("El navegador no respondió al abrir su almacenamiento.")), 4000);
    try {
      const r = indexedDB.open(BD, 1);
      r.onupgradeneeded = () => r.result.createObjectStore(TIENDA);
      r.onsuccess = () => { clearTimeout(espera); ok(r.result); };
      r.onerror = () => { clearTimeout(espera); mal(r.error); };
      r.onblocked = () => { clearTimeout(espera); mal(new Error("Almacenamiento bloqueado.")); };
    } catch (e) { clearTimeout(espera); mal(e); }
  });
}

/** Lectura y escritura seguras de localStorage / sessionStorage (pueden lanzar SecurityError). */
export const guardado = {
  leer(clave: string, sesion = false): string | null {
    try { return (sesion ? sessionStorage : localStorage).getItem(clave); } catch { return null; }
  },
  poner(clave: string, valor: string, sesion = false) {
    try { (sesion ? sessionStorage : localStorage).setItem(clave, valor); } catch { /* sin almacenamiento */ }
  },
  quitar(clave: string, sesion = false) {
    try { (sesion ? sessionStorage : localStorage).removeItem(clave); } catch { /* sin almacenamiento */ }
  },
};

function hayIndexedDB(): boolean {
  try { return typeof indexedDB !== "undefined" && !!indexedDB; } catch { return false; }
}

export async function leer(): Promise<Uint8Array | null> {
  const e = escritorio();
  if (e) return e.leerBD();
  if (!hayIndexedDB()) throw new Error("Este navegador no permite guardar datos.");
  const db = await idb();
  return new Promise((ok, mal) => {
    const r = db.transaction(TIENDA).objectStore(TIENDA).get(CLAVE);
    r.onsuccess = () => ok(r.result ? new Uint8Array(r.result) : null);
    r.onerror = () => mal(r.error);
  });
}

export async function guardar(bytes: Uint8Array): Promise<void> {
  const e = escritorio();
  if (e) return e.guardarBD(bytes);
  if (!hayIndexedDB()) throw new Error("Este navegador no permite guardar datos.");
  const db = await idb();
  await new Promise<void>((ok, mal) => {
    const t = db.transaction(TIENDA, "readwrite");
    t.objectStore(TIENDA).put(bytes, CLAVE);
    t.oncomplete = () => ok();
    t.onerror = () => mal(t.error);
  });
}

/** Descarga un archivo: diálogo "Guardar como" en escritorio, descarga normal en web. */
export async function descargar(nombre: string, bytes: Uint8Array | Blob, tipo: string, filtro?: { nombre: string; extensiones: string[] }) {
  if (import.meta.env.MODE === "web") throw new Error("Esta es la demo: las descargas solo están en el programa instalado.");
  const e = escritorio();
  if (e) {
    const datos = bytes instanceof Blob ? new Uint8Array(await bytes.arrayBuffer()) : bytes;
    return e.guardarArchivo(nombre, datos, filtro);
  }
  const blob = bytes instanceof Blob ? bytes : new Blob([bytes as BlobPart], { type: tipo });
  const url = URL.createObjectURL(blob);
  const a = Object.assign(document.createElement("a"), { href: url, download: nombre });
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 2000);
  return nombre;
}
