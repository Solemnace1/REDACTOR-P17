<p align="center">
  <img src="app/public/icono.svg" width="72" alt="Redactor P17 icon" />
</p>

<h1 align="center">Redactor P17</h1>
<p align="center"><b>Criminal-court orders from a short questionnaire: several drafts, automatic review, and a Word file in each judge's layout.</b><br/>
A <b>P17</b> product · Emiliano Rascón · <a href="mailto:emilianorascon177@gmail.com">emilianorascon177@gmail.com</a></p>

<p align="center">
  <a href="https://solemnace1.github.io/REDACTOR-P17/"><b>▶ Live demo</b></a> ·
  <a href="#español">Español</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="docs/arquitectura.md">Architecture</a> ·
  <a href="#license">License</a>
</p>

<p align="center">
  <img src="docs/capturas/recorrido.gif" width="92%" alt="Walkthrough: choosing the type of order, filling in the questionnaire with a live preview, three drafts with their review, comparing them, adjusting the Word layout and finishing the order" />
</p>

> **Proprietary software. All rights reserved.** The code is visible, but **no one is authorized to use, install, copy or adapt it** without a written license from the author. The demo is for evaluation only. See [License](#license).

## Why I built it

I study law and have worked at the Judiciary of the State of Chihuahua, including the criminal courts. There I saw that a routine court order (*acuerdo*) — appointing a public defender, a dismissal, a referral to the Alternative Justice Institute — is put together by copying the last template and changing the details by hand. And the mistakes are always the same: "Juez" when a female judge signs, "el imputado" when there are two female defendants, "C." instead of "CC.", an order dated before the filing it answers, a surname that doesn't match the filing, the wrong code cited. Redactor P17 fills the template from a questionnaire and checks for those mistakes before the order reaches the judge for signature.

## What it does

1. **Choose what you're ruling on.** It ships with thirteen types of order from the Juzgado de Control, based on real orders (no names or dates):
   - **Defense:** public defender appointment, revocation of private counsel, and counsel's withdrawal with a deadline.
   - **Procedural stages:** referral to the Alternative Justice Institute (IJA), initial hearing when the IJA mediation fails, and filing of the indictment (intermediate hearing, with the victim's and defendants' rights).
   - **Termination:** dismissal because the statute of limitations ran, and dismissal after an unchallenged prosecutor's decision (art. 258 CNPP).
   - **Pretrial Services (ISPJ):** answering their inquiries and reviewing a conditional suspension of the proceedings.
   - **Procedure:** copies of audio and video records, change of notification email, and a request to clarify a filing.

   Paste the text of the filing and the program **suggests the type** and **fills in what it finds**: case number, NUC, official letter number, offense, defendant, victim, filer and date.
2. **Answer a short questionnaire**, one section at a time, **with a live preview of the order beside it**. Questions that don't apply are hidden. When you type a name, the program suggests male or female, and you can always change it.
3. **Get several drafts of the same order**, e.g. "Standard", "Short" and "With requirement", or "With case law" and "Without". Each one includes:
   - **automatic agreement** in gender and number: el/la/los/las, licenciado/licenciada, Juez/Jueza, C./CC., AMBAS/TODOS;
   - **notifications built for you**: by email to the prosecutor, defense and institutions; in person to defendants and victims, with address and phone fallback; plus the court-bulletin (*estrados*) paragraph;
   - **dates, times and numbers written out in words**, as Mexican court orders require;
   - **calculations**: the midpoint of the sentence range and the date the statute of limitations ran.
4. **The automatic review flags errors** before signature:
   - **Block finishing the order:** missing data, an order dated before the filing or the events, a limitation period that hasn't run yet, "Juez" when a female judge signs (or vice versa), articles that don't exist (CNPP > 490, Constitution > 136) and malformed emails.
   - **Warnings that don't block:** singular when there are several defendants, "C." instead of "CC.", mixing "causa penal" with "proceso penal", repeated words, a name that differs from the filing, and hearings set in the past.
5. **Compare, edit and choose.** Compare two drafts word by word, edit by hand (every change is saved as a version you can restore), pick the one to use and mark it as finished.
6. **Download the Word file** (.docx) in **the signing judge's layout**: font, size, line spacing, margins, letter or legal paper, indentation, underlined heading, blue emails, letterhead and page number. Unfinished orders carry a "BORRADOR" (draft) mark. **Each judge has a saved layout**, and an order can use a different one without changing the judge's.

Also: an append-only audit log, a template editor for texts and questions, backup and restore of everything in a single file, and an automatic daily backup in the desktop app (the last 14 are kept).

## How it works

```
                     ┌────────────────────────── Installed app (Electron) ──────────────────────────┐
                     │                                                                               │
  Pasted filing ───► │  Extraction ──► Questionnaire ──► Template engine ──► Drafts ──► Review        │ ──► Word (.docx)
                     │                      ▲                   ▲                                     │      in the judge's
                     │                      │          Agreement, numbers in words,                  │      layout
                     │                      │          notifications, calculations                   │
                     │                      ▼                                                         │
                     │              Data port  (one interface: Repositorio)                           │
                     │               ├── "This computer" connector → SQLite in the user's folder      │
                     │               └── "P17 Server" connector    → court API ──► PostgreSQL         │
                     └───────────────────────────────────────────────────────────────────────────────┘
```

- **It's a program each user installs** (Windows, macOS, Linux) and **it works offline**. Data lives in a SQLite file in each user's data folder, written atomically (temp file, then rename) so a power cut can't corrupt it.
- **The template engine** turns answers into legal text. A template is text with fields (`{{causa}}`), conditions (`{{#si plazo_vencido}}…{{/si}}`), loops (`{{#cada imputados}}…{{/cada}}`), filters (`{{fecha_recepcion|letra}}`) and the court's shared blocks (`{{>notificaciones}}`, `{{>firma}}`). Missing data shows up **[IN RED]** and the review won't let you finish the order.
- **The engine exists twice, identical:** in Python (server) and TypeScript (app). `data/paridad.json` holds 66 cases (every template, every draft, with different defendants, genders and missing data), and the tests require both engines to produce **exactly the same text, the same missing fields and the same review**.
- **A connection port for a larger database is ready.** The whole app talks to one interface (`Repositorio`). Today it uses the local connector. In *Settings → Where orders are saved* it switches to the **court's central server**: the server in this repository (`backend/`), with PostgreSQL, role-based accounts (a titular who approves, a drafter who writes), a *draft → in review → approved or returned* workflow, version control (it warns if two people edit at once) and encrypted sensitive fields. It isn't connected to anything yet, but the connector is tested and ready.
- **The demo** is **a single HTML file** with everything inside (engine, SQLite in WebAssembly and fonts). It runs in the browser and saves in the browser. **Nothing can be downloaded from the demo**: the Word export and backups are only in the installed app.

## Screens

| Questionnaire with live preview | Drafts and review |
|---|---|
| ![Questionnaire](docs/capturas/04-cuestionario.png) | ![Drafts](docs/capturas/07-acuerdo.png) |
| **Comparing drafts** | **Word layout per judge** |
| ![Compare](docs/capturas/08-comparar.png) | ![Layout](docs/capturas/11-diseno.png) |

## Stack

| Layer | Technology |
|---|---|
| App | Electron (isolated window: `contextIsolation`, `sandbox`, no Node in the page) · React 18 · TypeScript · Vite · Tailwind · Atkinson Hyperlegible font |
| Local data | SQLite via sql.js (WebAssembly), one file per user · automatic daily backup |
| Word | `docx` (app) and `python-docx` (server), same layout |
| Central server (optional) | Python 3.12 · FastAPI · SQLAlchemy 2 async · Alembic · PostgreSQL 16 · JWT with rotating refresh · TOTP 2FA · Fernet for sensitive fields · trigger-protected audit log |
| Tests | pytest: **44 tests, 95% coverage** · Vitest: Python/TypeScript parity, local database and server connector · full Playwright walkthrough in the browser and in the packaged app |

## Development (licensees only)

```bash
# App
cd app && npm install
npm run dev                 # in the browser
npm run escritorio          # as a desktop app
npm test                    # engine parity and local database
npm run instalador          # installers in app/instaladores/

# Optional central server
docker compose up -d --build
docker compose exec api python -m app.cli seed
```

Installers are **not published for download**; they are provided only to licensees.

## License

**Proprietary. All rights reserved © 2026 Luis Emiliano Rascón de la Mora (P17).**
No one is authorized to use, install, copy, modify, distribute or integrate this program, in whole or in part, without a written license signed by me. The code being visible on GitHub grants no rights: it is published as a portfolio. Full text in [LICENSE](LICENSE).

Licensing, institutional installation and support: **emilianorascon177@gmail.com**

### Note for institutions and companies

Redactor P17 is an independent project: it is neither a donation nor work commissioned by any institution. I designed and built it on my own, drawing on my experience in the day-to-day work of the criminal courts. Using it, replicating it or basing your own development on its code requires a commercial license negotiated with me. The price reflects what it solves, the time it saves and the support each implementation needs. To discuss it: emilianorascon177@gmail.com.

---

## Español

> **Programa propietario. Todos los derechos reservados.** El código se puede ver, pero **nadie está autorizado a usarlo, instalarlo, copiarlo ni adaptarlo** sin una licencia escrita del autor. La demo es solo para conocerlo. Ver [Licencia](#licencia).

### Por qué lo construí

Estudio Derecho y trabajé en el Poder Judicial del Estado de Chihuahua, incluidas las salas penales. Ahí vi que un acuerdo de trámite (una designación de defensor, un sobreseimiento, una remisión al Instituto de Justicia Alternativa) se arma copiando el machote anterior y cambiando datos a mano. Y los errores siempre son los mismos: «Juez» cuando firma una jueza, «el imputado» cuando son dos imputadas, «C.» en vez de «CC.», un acuerdo fechado antes que el escrito que acuerda, un apellido distinto al del escrito, el código equivocado. Redactor P17 hace que el machote se llene solo a partir de un cuestionario y revisa esos errores antes de que el acuerdo llegue a firma.

### Qué hace

1. **Eliges qué vas a acordar.** Trae trece tipos de acuerdo del Juzgado de Control, tomados de acuerdos reales (sin nombres ni fechas):
   - **Defensa:** designación de defensor público, revocación de defensor particular y renuncia de defensa con plazo.
   - **Etapas del proceso:** remisión al Instituto de Justicia Alternativa, audiencia inicial cuando el IJA no logra acuerdo y formulación de la acusación (audiencia intermedia, con los derechos de la víctima y de los acusados).
   - **Terminación:** sobreseimiento por prescripción y sobreseimiento por determinación del MP no impugnada (art. 258).
   - **Servicios Previos al Juicio:** contestación de oficio y revisión de la suspensión condicional.
   - **Trámite:** copia de registros de audio y video, cambio de correo para notificaciones y prevención para aclarar una solicitud.

   Si pegas el texto del escrito u oficio, el programa **sugiere el tipo** y **llena lo que encuentra**: causa, NUC, oficio, delito, imputado, víctima, promovente y fecha.
2. **Contestas un cuestionario corto**, una sección a la vez, **con la vista previa del acuerdo al lado**. Las preguntas que no aplican no aparecen (por ejemplo, la fecha del proveído solo se pide si venció el plazo). Al escribir un nombre, el programa propone si es hombre o mujer, y siempre se puede cambiar.
3. **Recibes varios borradores del mismo acuerdo**, por ejemplo «Estándar», «Breve» y «Con requerimiento», o «Con tesis» y «Sin tesis». Cada uno trae:
   - **concordancia automática**: el/la/los/las, licenciado/licenciada, Juez/Jueza, C./CC., AMBAS/TODOS;
   - **notificaciones armadas solas**: por correo a MP, defensa e instituciones; en persona a imputados y víctimas, con domicilio y teléfono de respaldo; y el párrafo de estrados;
   - **fechas, horas y números en letras** («trece horas con cinco minutos», «veintinueve de septiembre de dos mil veintiséis»);
   - **cálculos**: término medio aritmético de la pena y fecha en que operó la prescripción.
4. **La revisión automática marca los errores** antes de firmar:
   - **Bloquean la firma:** datos faltantes, un acuerdo fechado antes que el escrito o que los hechos, una prescripción que todavía no opera, «Juez» cuando firma una jueza (o al revés), artículos que no existen (CNPP > 490, Constitución > 136) y correos mal escritos.
   - **Se avisan, sin bloquear:** singular cuando hay varios imputados, «C.» en vez de «CC.», mezclar «causa penal» con «proceso penal», «licenciado Lic.», palabras repetidas, un nombre distinto al del escrito y audiencias en fechas ya pasadas.
5. **Comparas, editas y eliges.** Puedes comparar dos borradores palabra por palabra, editar el texto a mano (cada cambio se guarda como versión y se puede restaurar), elegir el que se usará y marcarlo como terminado.
6. **Descargas el Word** (.docx) con el **diseño del juez que firma**: letra, tamaño, interlineado, márgenes, papel carta u oficio, sangría, rubro subrayado, correos en azul, membrete y número de página. Si el acuerdo no está terminado, el Word sale con la marca «BORRADOR». **Cada juez tiene su diseño guardado**, y un acuerdo puede usar otro sin cambiar el del juez.

Además: bitácora de solo inserción (no se puede modificar), editor de machotes para cambiar textos y preguntas, respaldo y restauración de toda la información en un solo archivo, y un respaldo automático diario en el programa de escritorio (se conservan los últimos 14).

### Cómo funciona

```
                     ┌─────────────────────── Programa instalado (Electron) ───────────────────────┐
                     │                                                                               │
  Escrito pegado ──► │  Extracción ──► Cuestionario ──► Motor de machotes ──► Borradores ──► Revisión │ ──► Word (.docx)
                     │                     ▲                   ▲                                      │      con el diseño
                     │                     │            Concordancia, letras,                         │      del juez
                     │                     │            notificaciones, cálculos                      │
                     │                     ▼                                                          │
                     │            Puerto de datos  (una sola interfaz: Repositorio)                   │
                     │             ├── Conector «Este equipo»  → SQLite en la carpeta del usuario     │
                     │             └── Conector «Servidor P17» → API del juzgado ──► PostgreSQL       │
                     └───────────────────────────────────────────────────────────────────────────────┘
```

- **Es un programa que se instala por usuario** (Windows, macOS, Linux) y **funciona sin internet**. Los datos viven en un archivo SQLite en la carpeta de datos de cada usuario. Se escribe de forma atómica (archivo temporal y luego renombrado) para que un apagón no lo corrompa.
- **El motor de machotes** convierte las respuestas en texto jurídico. Un machote es texto con campos (`{{causa}}`), condiciones (`{{#si plazo_vencido}}…{{/si}}`), listas (`{{#cada imputados}}…{{/cada}}`), filtros (`{{fecha_recepcion|letra}}`) y bloques comunes del juzgado (`{{>notificaciones}}`, `{{>firma}}`). Si falta un dato, en su lugar queda **[EN ROJO]** y la revisión no deja terminar el acuerdo.
- **El motor existe dos veces, idéntico:** en Python (servidor) y en TypeScript (programa). `data/paridad.json` guarda 66 casos (cada machote, cada borrador, con distintos imputados, géneros y datos faltantes). Las pruebas exigen que los dos motores produzcan **exactamente el mismo texto, los mismos faltantes y la misma revisión**.
- **Hay un puerto de conexión listo para una base de datos mayor.** Toda la app habla con una sola interfaz (`Repositorio`). Hoy usa el conector local. En *Ajustes → Dónde se guardan los acuerdos* se cambia al **servidor central del juzgado**: el servidor de este repositorio (`backend/`), con PostgreSQL, cuentas con rol (titular que aprueba, proyectista que redacta), flujo *borrador → en revisión → aprobado o devuelto*, control de versiones (si dos personas editan a la vez, se avisa) y campos sensibles cifrados. Aunque por ahora no se conecte a nada, el conector ya está probado y listo.
- **La demo** es **un solo archivo HTML** con todo dentro (motor, SQLite en WebAssembly y letra). Corre en el navegador y guarda en el propio navegador. En la demo **no se descarga nada**: el Word y los respaldos son del programa instalado.

### Pantallas

| Cuestionario con vista previa | Borradores y revisión |
|---|---|
| ![Cuestionario](docs/capturas/04-cuestionario.png) | ![Borradores](docs/capturas/07-acuerdo.png) |
| **Comparar borradores** | **Diseño del Word por juez** |
| ![Comparar](docs/capturas/08-comparar.png) | ![Diseño](docs/capturas/11-diseno.png) |

### Tecnología

| Capa | Tecnología |
|---|---|
| Programa | Electron (ventana aislada: `contextIsolation`, `sandbox`, sin Node en la página) · React 18 · TypeScript · Vite · Tailwind · letra Atkinson Hyperlegible |
| Datos locales | SQLite vía sql.js (WebAssembly), un archivo por usuario · respaldo diario automático |
| Word | `docx` (programa) y `python-docx` (servidor), con el mismo diseño |
| Servidor central (opcional) | Python 3.12 · FastAPI · SQLAlchemy 2 async · Alembic · PostgreSQL 16 · JWT con refresh rotativo · 2FA TOTP · Fernet para campos sensibles · bitácora protegida con trigger |
| Pruebas | pytest: **44 pruebas, 95 % de cobertura** · Vitest: paridad Python/TypeScript, base local y conector al servidor · recorrido completo con Playwright en el navegador y en el programa empaquetado |

### Para desarrollo (solo con licencia)

```bash
# Programa
cd app && npm install
npm run dev                 # en el navegador
npm run escritorio          # como programa de escritorio
npm test                    # paridad del motor y base local
npm run instalador          # instaladores en app/instaladores/

# Servidor central opcional
docker compose up -d --build
docker compose exec api python -m app.cli seed
```

Los instaladores **no se publican para descarga**. Se entregan solo a quien tenga licencia.

### Licencia

**Propietaria. Todos los derechos reservados © 2026 Luis Emiliano Rascón de la Mora (P17).**
No autorizo que nadie use, instale, copie, modifique, distribuya ni integre este programa, completo o en parte, sin una licencia escrita y firmada por mí. Que el código sea visible en GitHub no da ningún permiso: está publicado como portafolio. Texto completo en [LICENSE](LICENSE).

Licencias, instalación institucional y soporte: **emilianorascon177@gmail.com**

#### Nota para instituciones y empresas

Redactor P17 es un desarrollo independiente: no es una donación ni un trabajo encargado por ninguna institución. Lo diseñé y programé por mi cuenta, a partir de mi experiencia en el trabajo diario de los juzgados penales. Usarlo, replicarlo o tomar su código como base para un desarrollo propio requiere una licencia comercial negociada conmigo. El precio corresponde a lo que resuelve, al tiempo que ahorra y al soporte que requiere cada implementación. Para hablarlo: emilianorascon177@gmail.com.
