"""Revisión automática de un borrador: los errores que se cachaban a mano en el juzgado.
Copia idéntica en frontend/src/motor/revision.ts.

Cada hallazgo es {nivel: "error" | "aviso", codigo, mensaje}. Un error impide aprobar; un aviso
se puede aceptar."""

import re
from datetime import date

from app.redaccion import letras
from app.redaccion.plantillas import verdadero

# Artículos que existen (al último texto vigente): sirve para cachar un número mal tecleado.
MAXIMOS = {
    "Código Nacional de Procedimientos Penales": 490,
    "Constitución Política de los Estados Unidos Mexicanos": 136,
    "Constitución Federal": 136,
    "Código Penal del Estado": 400,
}
CORREO = re.compile(r"^[^@\s\[\]]+@[^@\s\[\]]+\.[a-z]{2,}$", re.I)
FECHAS_ANTERIORES = {  # campo → cómo se llama en el mensaje
    "fecha_recepcion": "la recepción del escrito",
    "fecha_proveido_plazo": "el proveído que dio el plazo",
    "fecha_hechos": "los hechos",
    "fecha_sustraccion": "la declaratoria de sustracción",
    "fecha_orden": "la orden de aprehensión",
    "fecha_interrupcion": "la última actuación interruptora",
    "fecha_resolucion": "la resolución que cita",
}


def _f(v) -> date | None:
    try:
        return date.fromisoformat(str(v)[:10]) if v else None
    except ValueError:
        return None


def _h(nivel: str, codigo: str, mensaje: str) -> dict:
    return {"nivel": nivel, "codigo": codigo, "mensaje": mensaje}


def revisar(texto: str, ctx: dict, escrito: str | None = None) -> list[dict]:
    hallazgos: list[dict] = []
    plano = texto.replace("**", "").replace("__", "")
    # Las notificaciones van persona por persona: ahí el singular es correcto.
    cuerpo = plano.split("NOTIFÍQUESE")[0]

    # 1. Datos sin llenar
    for m in sorted(set(re.findall(r"\[([A-ZÁÉÍÓÚÑ ()]{3,})\]", plano))):
        hallazgos.append(_h("error", "falta_dato", f"Falta un dato: {m.capitalize()}."))
    if "____" in plano and not re.search(r"^\*\*____\.-", texto):
        hallazgos.append(
            _h("aviso", "espacio_en_blanco", "Quedó un espacio en blanco (____) en el cuerpo del acuerdo.")
        )

    # 2. Fechas imposibles
    acuerdo = _f(ctx.get("fecha_acuerdo"))
    if acuerdo:
        for campo, nombre in FECHAS_ANTERIORES.items():
            f = _f(ctx.get(campo))
            if f and f > acuerdo:
                hallazgos.append(
                    _h(
                        "error",
                        "fecha_posterior",
                        f"El acuerdo tiene fecha {letras.fecha(acuerdo)}, anterior a {nombre} ({letras.fecha(f)}).",
                    )
                )
        audiencia = _f(ctx.get("audiencia_fecha"))
        if audiencia and audiencia <= acuerdo and ctx.get("audiencia_pendiente", True):
            hallazgos.append(
                _h(
                    "aviso",
                    "audiencia_pasada",
                    f"La audiencia del {letras.fecha(audiencia)} no es posterior a la fecha del acuerdo.",
                )
            )
        prescripcion = _f(ctx.get("fecha_prescripcion"))
        if prescripcion and prescripcion > acuerdo:
            hallazgos.append(
                _h(
                    "error",
                    "no_prescrito",
                    f"Con esos datos, la prescripción operaría hasta el {letras.fecha(prescripcion)}: "
                    "todavía no ha transcurrido el término medio aritmético.",
                )
            )
    hechos, rec = _f(ctx.get("fecha_hechos")), _f(ctx.get("fecha_recepcion"))
    if hechos and rec and hechos > rec:
        hallazgos.append(
            _h("error", "hechos_posteriores", "La fecha de los hechos es posterior a la recepción del escrito.")
        )

    # 3. Concordancia de género y número
    genero = ctx.get("firmante_genero") or ("f" if ctx.get("juez") == "Jueza" else "m" if ctx.get("juez") else None)
    if genero == "f" and re.search(r"\bJuez\b(?! de Distrito)", plano):
        hallazgos.append(_h("error", "genero_juez", 'Firma una jueza, pero el texto dice "Juez".'))
    if genero == "m" and re.search(r"\bJueza\b", plano):
        hallazgos.append(_h("error", "genero_juez", 'Firma un juez, pero el texto dice "Jueza".'))
    for grupo, sing, plur in (
        ("imputados", r"\b(el|del|al) imputado\b|\bla imputada\b", r"\b(los|las) imputad[oa]s\b"),
        ("victimas", r"\bla víctima\b", r"\blas víctimas\b"),
    ):
        n = ctx.get(f"{grupo}_n") or 0
        if n > 1 and re.search(sing, cuerpo, re.I):
            hallazgos.append(_h("aviso", "numero", f"Hay {n} {grupo}, pero el texto habla en singular en algún punto."))
        if n == 1 and re.search(plur, cuerpo, re.I):
            hallazgos.append(
                _h("aviso", "numero", f"Hay una sola persona en {grupo}, pero el texto habla en plural en algún punto.")
            )
    if re.search(r"\bC\. [^.,;]+? y [^.,;]+", plano) and (ctx.get("imputados_n") or 0) > 1:
        hallazgos.append(_h("aviso", "cc", 'Antes de varios nombres va "CC.", no "C.".'))

    # 4. Redacción
    if re.search(r"\bproceso penal\b", plano, re.I) and re.search(r"\bcausa penal\b", plano, re.I):
        hallazgos.append(
            _h("aviso", "terminologia", 'Se usan "causa penal" y "proceso penal": conviene un solo término.')
        )
    if re.search(r"\b(?:el|la) licenciad[oa] Lic\.", plano):
        hallazgos.append(_h("aviso", "titulo_doble", 'Dice "licenciado Lic.": quita "Lic." del nombre.'))
    for m in re.finditer(r"(?<!\w)(\w{2,}) \1(?!\w)", plano, re.I):
        if m.group(1).lower() not in ("que", "ii", "iii"):
            hallazgos.append(_h("aviso", "palabra_repetida", f'Palabra repetida: "{m.group(0)}".'))

    # 5. Artículos que no existen
    for m in re.finditer(
        r"art[íi]culos? ([^.;]*?) del? (Código Nacional de Procedimientos Penales|Constitución Política de los Estados Unidos "
        r"Mexicanos|Constitución Federal|Código Penal del Estado)",
        plano,
    ):
        segmento = re.sub(r"(fracci[óo]n(es)?|inciso|párrafo|apartado)\s+[\w,)( ]+?(?=,|\sy\s|$)", "", m.group(1))
        for n in re.findall(r"\b(\d{1,4})\b", segmento):
            if int(n) > MAXIMOS[m.group(2)] or int(n) == 0:
                hallazgos.append(_h("error", "articulo_inexistente", f"El artículo {n} no existe en el {m.group(2)}."))

    # 6. Correos
    for c in re.findall(r"\[([^\]\s]*@[^\]\s]*)\]", plano):
        if not CORREO.match(c):
            hallazgos.append(_h("error", "correo", f"Correo con formato inválido: {c}"))

    # 7. Nombres distintos a los del escrito
    if escrito:
        base = re.sub(r"\s+", " ", escrito.upper())
        for grupo in ("imputados", "victimas", "defensor", "mp"):
            for p in ctx.get(grupo) or []:
                nombre = (p.get("NOMBRE") or "").strip()
                partes = nombre.split()
                if len(partes) < 3 or nombre in base:
                    continue
                inicio = " ".join(partes[:-1])
                m = re.search(re.escape(inicio) + r" ([A-ZÁÉÍÓÚÑ]+)", base)
                if m and m.group(1) != partes[-1]:
                    hallazgos.append(
                        _h(
                            "aviso",
                            "nombre_distinto",
                            f'En el escrito dice "{inicio} {m.group(1)}" y en el acuerdo "{nombre}".',
                        )
                    )

    vistos, unicos = set(), []
    for h in hallazgos:
        if h["mensaje"] not in vistos:
            vistos.add(h["mensaje"])
            unicos.append(h)
    return sorted(unicos, key=lambda h: h["nivel"] != "error")


def aprobable(hallazgos: list[dict]) -> bool:
    return not any(h["nivel"] == "error" for h in hallazgos)


_ = verdadero
