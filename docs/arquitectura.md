# Arquitectura de Redactor P17

© 2026 Emiliano Rascón (P17). Todos los derechos reservados. Ver [LICENSE](../LICENSE).

## Piezas

| Carpeta | Qué es |
|---|---|
| `app/` | El programa que instala cada usuario: Electron + React + TypeScript. También genera la demo de un solo HTML. |
| `app/src/motor/` | Motor de redacción en TypeScript: `letras`, `plantillas`, `contexto` (concordancia y notificaciones), `generar`, `revision`, `comparar`, `extraccion`, `diseno` y `documento` (Word). |
| `app/src/datos/` | El **puerto de datos**: la interfaz `Repositorio` y sus dos conectores, `local.ts` (SQLite) y `servidor.ts` (API central). |
| `app/electron/` | Proceso principal y *preload*. La página no tiene acceso a Node; solo a 7 funciones (leer y guardar la base, guardar y abrir archivos, abrir la carpeta de datos). |
| `backend/` | Servidor central opcional: FastAPI + PostgreSQL, con el mismo motor en Python (`app/redaccion/`). |
| `data/machotes.json` | Los machotes base, generados desde `backend/app/redaccion/base.py`. |
| `data/paridad.json` | Casos de prueba que los dos motores deben resolver igual. |

## Un acuerdo, paso a paso

1. **Extracción** (opcional): del escrito pegado salen causa, NUC, oficio, delito, nombres, fecha y el tipo de acuerdo sugerido.
2. **Cuestionario**: las preguntas vienen del machote. Cada una tiene tipo (texto, fecha, hora, número, sí/no, opción, personas, correo o firmante), grupo, si es obligatoria y una condición para mostrarse (`mostrar_si`).
3. **Contexto**: las respuestas se convierten en datos de concordancia (`imputados_del` = «de las imputadas», `imputados_cc` = «CC.», `juez` = «Jueza»…), en notificaciones numeradas y en cálculos (término medio aritmético y fecha de prescripción).
4. **Plantillas**: cada variante del machote se llena con ese contexto. Los bloques comunes (encabezado, notificaciones, estrados, firma) son del juzgado y se editan una sola vez.
5. **Revisión**: reglas sobre el texto final y el contexto. Los *errores* impiden terminar el acuerdo; los *avisos* requieren confirmación.
6. **Word**: el texto (con `**negritas**`, `__cursivas__` y correos) se convierte en .docx con el diseño efectivo: el del acuerdo si se eligió uno, si no el del juez, si no el del juzgado.

## Puerto de datos

```ts
interface Repositorio {
  juzgado(), firmantes(), machotes(), parciales(),
  proyectos(), proyecto(id), crearProyecto(), cambiarProyecto(), editarBorrador(), elegir(),
  enviar(), aprobar(), devolver(), comentar(), eliminar(), historial(), bitacora(), …
}
```

- **Local** (`RepositorioLocal`): tablas `ajustes`, `firmantes`, `machotes`, `proyectos`, `borradores`, `comentarios` y `bitacora`. Un *trigger* impide modificar la bitácora. Aplica las mismas reglas que el servidor: estados, versiones y revisión antes de aprobar.
- **Servidor** (`RepositorioServidor`): habla con `/api/v1` del backend. Hace login con 2FA opcional, renueva el token y traduce los errores del servidor a mensajes para la persona.

Para conectar otra base de datos mayor basta con escribir otro conector que cumpla la interfaz. El resto del programa no cambia.

## Seguridad

- **Programa:** `contextIsolation`, `sandbox`, sin `nodeIntegration` y una CSP estricta. Las ligas externas se abren en el navegador. Hay una sola instancia del programa a la vez. La base se escribe de forma atómica y se respalda a diario (se conservan 14 respaldos).
- **Servidor:** JWT de 15 minutos con refresh rotativo en cookie httpOnly, 2FA TOTP, bloqueo por intentos, aislamiento por juzgado (un ID ajeno responde 404), concurrencia optimista (`version`) y respuestas, escritos y borradores cifrados con Fernet. La bitácora es de solo inserción, garantizado por un trigger de PostgreSQL.
