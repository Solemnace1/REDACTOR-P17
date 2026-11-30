/* Redactor P17 — proceso principal de Electron.
 * - Abre la interfaz (dist/index.html) en una ventana aislada (contextIsolation, sin Node en la página).
 * - Guarda la base SQLite del usuario en su carpeta de datos: Windows %APPDATA%\Redactor P17,
 *   macOS ~/Library/Application Support/Redactor P17, Linux ~/.config/Redactor P17.
 * - Escribe primero a un archivo temporal y luego lo renombra, para no corromper la base si se va la luz.
 * - Guarda un respaldo automático diario (se conservan los últimos 14). */
const { app, BrowserWindow, dialog, ipcMain, Menu, shell } = require("electron");
const fs = require("node:fs");
const path = require("node:path");

const DATOS = () => app.getPath("userData");
const BD = () => path.join(DATOS(), "redactor.sqlite");
const RESPALDOS = () => path.join(DATOS(), "respaldos");

if (!app.requestSingleInstanceLock()) app.quit();

function respaldoDiario() {
  try {
    if (!fs.existsSync(BD())) return;
    fs.mkdirSync(RESPALDOS(), { recursive: true });
    const d = new Date();
    const hoy = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
    const destino = path.join(RESPALDOS(), `redactor-${hoy}.sqlite`);
    if (!fs.existsSync(destino)) fs.copyFileSync(BD(), destino);
    const viejos = fs.readdirSync(RESPALDOS()).filter((f) => f.endsWith(".sqlite")).sort().reverse().slice(14);
    for (const f of viejos) fs.rmSync(path.join(RESPALDOS(), f));
  } catch (e) { console.error("respaldo", e); }
}

function filtros(f) { return f ? [{ name: f.nombre, extensions: f.extensiones }] : []; }

ipcMain.handle("bd:leer", () => (fs.existsSync(BD()) ? fs.readFileSync(BD()) : null));
ipcMain.handle("bd:guardar", (_e, bytes) => {
  fs.mkdirSync(DATOS(), { recursive: true });
  const tmp = BD() + ".tmp";
  fs.writeFileSync(tmp, Buffer.from(bytes));
  fs.renameSync(tmp, BD());
});
ipcMain.handle("bd:ruta", () => BD());
ipcMain.handle("archivo:guardar", async (e, nombre, bytes, filtro) => {
  const win = BrowserWindow.fromWebContents(e.sender);
  const r = await dialog.showSaveDialog(win, { defaultPath: path.join(app.getPath("documents"), nombre.replace(/[\\/:*?"<>|]/g, "-")), filters: filtros(filtro) });
  if (r.canceled || !r.filePath) return null;
  fs.writeFileSync(r.filePath, Buffer.from(bytes));
  if (r.filePath.endsWith(".docx")) shell.showItemInFolder(r.filePath);
  return r.filePath;
});
ipcMain.handle("archivo:abrir", async (e, filtro) => {
  const r = await dialog.showOpenDialog(BrowserWindow.fromWebContents(e.sender), { properties: ["openFile"], filters: filtros(filtro) });
  return r.canceled || !r.filePaths[0] ? null : fs.readFileSync(r.filePaths[0]);
});
ipcMain.handle("datos:abrir", () => shell.openPath(DATOS()));

function crearVentana() {
  const win = new BrowserWindow({
    width: 1360, height: 900, minWidth: 900, minHeight: 640, title: "Redactor P17", backgroundColor: "#F4F5F7", show: false,
    icon: path.join(__dirname, "..", "recursos", "icono.png"),
    webPreferences: { preload: path.join(__dirname, "preload.cjs"), additionalArguments: [`--p17-version=${app.getVersion()}`], contextIsolation: true, nodeIntegration: false, sandbox: true, spellcheck: true },
  });
  win.webContents.session.setSpellCheckerLanguages?.(["es-MX", "es"]);
  win.once("ready-to-show", () => win.show());
  // Las ligas externas se abren en el navegador, nunca dentro del programa.
  win.webContents.setWindowOpenHandler(({ url }) => { if (/^https?:/.test(url)) shell.openExternal(url); return { action: "deny" }; });
  win.webContents.on("will-navigate", (ev, url) => { if (!url.startsWith("file://")) { ev.preventDefault(); shell.openExternal(url); } });
  win.webContents.on("context-menu", (_e, p) => {
    const menu = [];
    for (const s of p.dictionarySuggestions.slice(0, 5)) menu.push({ label: s, click: () => win.webContents.replaceMisspelling(s) });
    if (p.misspelledWord) menu.push({ label: "Agregar al diccionario", click: () => win.webContents.session.addWordToSpellCheckerDictionary(p.misspelledWord) },
      { type: "separator" });
    if (p.isEditable) menu.push({ role: "cut", label: "Cortar" }, { role: "copy", label: "Copiar" }, { role: "paste", label: "Pegar" });
    else if (p.selectionText) menu.push({ role: "copy", label: "Copiar" });
    if (menu.length) Menu.buildFromTemplate(menu).popup();
  });
  win.loadFile(path.join(__dirname, "..", "dist", "index.html"));
  return win;
}

const MENU = [
  ...(process.platform === "darwin" ? [{ role: "appMenu" }] : []),
  { label: "Archivo", submenu: [{ label: "Abrir carpeta de datos", click: () => shell.openPath(DATOS()) }, { type: "separator" },
    process.platform === "darwin" ? { role: "close", label: "Cerrar" } : { role: "quit", label: "Salir" }] },
  { label: "Edición", submenu: [{ role: "undo", label: "Deshacer" }, { role: "redo", label: "Rehacer" }, { type: "separator" }, { role: "cut", label: "Cortar" },
    { role: "copy", label: "Copiar" }, { role: "paste", label: "Pegar" }, { role: "selectAll", label: "Seleccionar todo" }] },
  { label: "Ver", submenu: [{ role: "reload", label: "Recargar" }, { role: "zoomIn", label: "Más grande" }, { role: "zoomOut", label: "Más chico" },
    { role: "resetZoom", label: "Tamaño normal" }, { type: "separator" }, { role: "togglefullscreen", label: "Pantalla completa" },
    ...(app.isPackaged ? [] : [{ role: "toggleDevTools" }])] },
  { label: "Ayuda", submenu: [{ label: "Sitio del proyecto", click: () => shell.openExternal("https://github.com/Solemnace1/REDACTOR-P17") }] },
];

app.whenReady().then(() => {
  respaldoDiario();
  Menu.setApplicationMenu(Menu.buildFromTemplate(MENU));
  crearVentana();
  app.on("activate", () => { if (BrowserWindow.getAllWindows().length === 0) crearVentana(); });
});
app.on("second-instance", () => { const w = BrowserWindow.getAllWindows()[0]; if (w) { if (w.isMinimized()) w.restore(); w.focus(); } });
app.on("window-all-closed", () => { if (process.platform !== "darwin") app.quit(); });
