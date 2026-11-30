<p align="center">
  <img src="app/public/icono.svg" width="72" alt="Ícono de Redactor P17" />
</p>

<h1 align="center">Redactor P17</h1>
<p align="center"><b>Acuerdos del juzgado penal a partir de un cuestionario: varios borradores, revisión automática y Word con el diseño de cada juez.</b><br/>
Un producto de <b>P17</b> · Emiliano Rascón · <a href="mailto:emilianorascon177@gmail.com">emilianorascon177@gmail.com</a></p>

<p align="center">
  <a href="https://solemnace1.github.io/REDACTOR-P17/"><b>▶ Ver la demo</b></a> ·
  <a href="#cómo-funciona">Cómo funciona</a> ·
  <a href="docs/arquitectura.md">Arquitectura</a> ·
  <a href="#licencia">Licencia</a> ·
  <a href="#english">English</a>
</p>

<p align="center">
  <img src="docs/capturas/recorrido.gif" width="92%" alt="Recorrido: se elige el tipo de acuerdo, se llena el cuestionario con la vista previa al lado, aparecen tres borradores con su revisión, se comparan, se ajusta el diseño del Word y se termina el acuerdo" />
</p>

> **Programa propietario. Todos los derechos reservados.** El código se puede ver, pero **nadie está autorizado a usarlo, instalarlo, copiarlo ni adaptarlo** sin una licencia escrita del autor. La demo es solo para conocerlo. Ver [Licencia](#licencia).

## Por qué lo construí

Estudio Derecho y trabajé en el Poder Judicial del Estado de Chihuahua, incluidas las salas penales. Ahí vi que un acuerdo de trámite (una designación de defensor, un sobreseimiento, una remisión al Instituto de Justicia Alternativa) se arma copiando el machote anterior y cambiando datos a mano. Y los errores siempre son los mismos: «Juez» cuando firma una jueza, «el imputado» cuando son dos imputadas, «C.» en vez de «CC.», un acuerdo fechado antes que el escrito que acuerda, un apellido distinto al del escrito, el código equivocado. Redactor P17 hace que el machote se llene solo a partir de un cuestionario y revisa esos errores antes de que el acuerdo llegue a firma.

## Qué hace

1. **Eliges qué vas a acordar.** Trae trece tipos de acuerdo del Juzgado de Control, tomados de acuerdos reales (sin nombres ni fechas):
   - **Defensa:** designación de defensor público, revocación de defensor particular y renuncia de defensa con plazo.
   - **Etapas del proceso:** remisión al Instituto de Justicia Alternativa, audiencia inicial cuando el IJA no logra acuerdo y formulación de la acusación (audiencia intermedia, con los derechos de la víctima y de los acusados).
   - **Terminación:** sobreseimiento por prescripción y sobreseimiento por determinación del MP no impugnada (art. 258).
   - **Servicios Previos al Juicio:** contestación de oficio y revisión de la suspensión condicional.
   - **Trámite:** copia de registros de audio y video, cambio de correo para notificaciones y prevención para aclarar una solicitud. Si pegas el texto del escrito u oficio, el programa **sugiere el tipo** y **llena lo que encuentra**: causa, NUC, oficio, delito, imputado, víctima, promovente y fecha.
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

## Cómo funciona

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

## Pantallas

| Cuestionario con vista previa | Borradores y revisión |
|---|---|
| ![Cuestionario](docs/capturas/04-cuestionario.png) | ![Borradores](docs/capturas/07-acuerdo.png) |
| **Comparar borradores** | **Diseño del Word por juez** |
| ![Comparar](docs/capturas/08-comparar.png) | ![Diseño](docs/capturas/11-diseno.png) |

## Tecnología

| Capa | Tecnología |
|---|---|
| Programa | Electron (ventana aislada: `contextIsolation`, `sandbox`, sin Node en la página) · React 18 · TypeScript · Vite · Tailwind · letra Atkinson Hyperlegible |
| Datos locales | SQLite vía sql.js (WebAssembly), un archivo por usuario · respaldo diario automático |
| Word | `docx` (programa) y `python-docx` (servidor), con el mismo diseño |
| Servidor central (opcional) | Python 3.12 · FastAPI · SQLAlchemy 2 async · Alembic · PostgreSQL 16 · JWT con refresh rotativo · 2FA TOTP · Fernet para campos sensibles · bitácora protegida con trigger |
| Pruebas | pytest: **43 pruebas, 95 % de cobertura** · Vitest: paridad Python/TypeScript, base local y conector al servidor · recorrido completo con Playwright en el navegador y en el programa empaquetado |

## Para desarrollo (solo con licencia)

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

## Licencia

**Propietaria. Todos los derechos reservados © 2026 Luis Emiliano Rascón de la Mora (P17).**
No autorizo que nadie use, instale, copie, modifique, distribuya ni integre este programa, completo o en parte, sin una licencia escrita y firmada por mí. Que el código sea visible en GitHub no da ningún permiso: está publicado como portafolio. Texto completo en [LICENSE](LICENSE).

Licencias, instalación institucional y soporte: **emilianorascon177@gmail.com**

### Nota para la Dirección de Tecnologías de la Información (DTI) del Poder Judicial

Este sistema no es una donación ni un trabajo hecho para la institución. Lo diseñé y programé por mi cuenta, con mi conocimiento del trabajo diario de las salas penales y del Juzgado de Control. Usarlo, replicarlo o «inspirarse» en su código para un desarrollo interno requiere una licencia comercial negociada conmigo. **No esperen que salga barato:** el precio corresponde a lo que resuelve, al tiempo que ahorra a cada juzgado y al soporte que requiere una implementación institucional. Para hablarlo: emilianorascon177@gmail.com.

---

## English

**Redactor P17** drafts criminal-court orders (*acuerdos*) from a short questionnaire. It produces several alternative drafts of the same order, checks them for the errors that usually slip through, and exports Word documents in each judge's saved layout. Those errors include gender and number agreement, dates that contradict each other, articles that don't exist, names that don't match the filing, and statutes of limitation that haven't run yet. It is a desktop app installed per user and works offline. Data lives in a local SQLite file. A data port is ready to switch to the court's central server (FastAPI + PostgreSQL, included). The online demo is a single HTML file, and nothing can be downloaded from it.

**Proprietary software. All rights reserved.** No one may use, install, copy or adapt it without a written license from the author: emilianorascon177@gmail.com.
