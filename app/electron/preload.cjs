/* Puente mínimo y seguro entre la página y el sistema: solo estas funciones, nada de Node. */
const { contextBridge, ipcRenderer } = require("electron");
// El preload corre en sandbox (sin require de archivos): la versión llega como argumento.
const version = (process.argv.find((a) => a.startsWith("--p17-version=")) || "").split("=")[1] || "";

const bytes = (b) => (b ? new Uint8Array(b) : null);

contextBridge.exposeInMainWorld("p17", {
  leerBD: async () => bytes(await ipcRenderer.invoke("bd:leer")),
  guardarBD: (datos) => ipcRenderer.invoke("bd:guardar", datos),
  rutaBD: () => ipcRenderer.invoke("bd:ruta"),
  guardarArchivo: (nombre, datos, filtro) => ipcRenderer.invoke("archivo:guardar", nombre, datos, filtro),
  abrirArchivo: async (filtro) => bytes(await ipcRenderer.invoke("archivo:abrir", filtro)),
  abrirCarpetaDatos: () => ipcRenderer.invoke("datos:abrir"),
  version,
});
