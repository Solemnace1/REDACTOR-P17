"""Convierte las respuestas del cuestionario en los datos que usa el machote: concuerda género y
número ("el imputado" / "las imputadas", "Juez" / "Jueza", "C." / "CC."), arma la lista de
notificaciones y calcula lo que se puede calcular (término medio de la pena, fecha de
prescripción). Copia idéntica en frontend/src/motor/contexto.ts."""

from datetime import date

from app.redaccion import letras
from app.redaccion.plantillas import unir, verdadero

ART = {
    "m": ("el", "del", "al", "licenciado"),
    "f": ("la", "de la", "a la", "licenciada"),
    "mp": ("los", "de los", "a los", "licenciados"),
    "fp": ("las", "de las", "a las", "licenciadas"),
}


def _clave(genero: str, plural: bool) -> str:
    return ("f" if genero == "f" else "m") + ("p" if plural else "")


def _sumar_meses(f: date, meses: int) -> date:
    m = f.month - 1 + meses
    y, m = f.year + m // 12, m % 12 + 1
    dias = [31, 29 if y % 4 == 0 and (y % 100 or y % 400 == 0) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]
    return date(y, m, min(f.day, dias))


def calidad(p: dict, genero: str, plural: bool) -> str:
    c = p.get("calidad") or {}
    return c.get(_clave(genero, plural)) or c.get("m") or p.get("etiqueta", "")


def personas(p: dict, items: list[dict]) -> dict:
    """Datos de concordancia de un grupo de personas (imputados, víctimas, defensor…)."""
    items = [i for i in items if (i.get("nombre") or "").strip()]
    plural = len(items) > 1
    genero = "f" if items and all(i.get("genero") == "f" for i in items) else "m"
    # Algunas calidades tienen género gramatical fijo: "la víctima" aunque sea un hombre.
    fijo = p.get("genero_gramatical")
    el, de, al, _ = ART[_clave(fijo or genero, plural)]
    lic = ART[_clave(genero, plural)][3]
    salida = []
    for i in items:
        g = "f" if i.get("genero") == "f" else "m"
        e1, d1, a1, _ = ART[fijo or g]
        l1 = ART[g][3]
        salida.append(
            {
                **i,
                "nombre": i["nombre"].strip(),
                "NOMBRE": i["nombre"].strip().upper(),
                "lic": f"{e1} {l1}",
                "el": e1,
                "del": d1,
                "al": a1,
                "calidad": calidad(p, g, False),
            }
        )
    pid = p["id"]
    cal = calidad(p, genero, plural)
    return {
        pid: salida,
        f"{pid}_n": len(salida),
        f"{pid}_plural": plural,
        f"{pid}_nombres": unir([f"**{x['NOMBRE']}**" for x in salida]),
        f"{pid}_nombre": salida[0]["nombre"] if salida else None,
        f"{pid}_NOMBRE": salida[0]["NOMBRE"] if salida else None,
        f"{pid}_lic": f"{el} {lic}",
        f"{pid}_calidad": cal,
        f"{pid}_el": f"{el} {cal}",
        f"{pid}_del": f"{de} {cal}",
        f"{pid}_al": f"{al} {cal}",
        f"{pid}_cc": "CC." if plural else "C.",
        f"{pid}_ambos": ("AMBAS" if genero == "f" else "AMBOS")
        if len(salida) == 2
        else ("TODAS" if genero == "f" else "TODOS")
        if plural
        else "",
        f"{pid}_correo": salida[0].get("correo") if salida else None,
    }


def notificacion_correo(p: dict, x: dict) -> str:
    titulo = p.get("titulo_notificacion") or x["calidad"]
    return f"{x['al'].capitalize()} {titulo}, {x['lic']} {x['nombre']} [{x.get('correo') or 'CORREO'}]"


def notificacion_personal(p: dict, x: dict) -> str:
    t = f"{x['al'].capitalize()} {x['calidad']} **{x['NOMBRE']}**"
    dom, tel = (x.get("domicilio") or "").strip(), (x.get("telefono") or "").strip()
    if dom:
        t += f", de manera personal en el domicilio ubicado en {dom}"
        if tel:
            t += f", y de no ser posible por tal medio, al número telefónico {tel}"
    elif tel:
        t += f", al número telefónico {tel}"
    else:
        t += ", de manera personal en el domicilio [DOMICILIO]"
    return t + "."


def construir(
    preguntas: list[dict],
    respuestas: dict,
    firmante: dict | None = None,
    juzgado: dict | None = None,
    hoy: date | None = None,
) -> dict:
    ctx: dict = {"ciudad": "CHIHUAHUA, CHIHUAHUA", **(juzgado or {})}
    notif_correo, notif_personal = [], []
    for p in preguntas:
        pid, tipo = p["id"], p.get("tipo", "texto")
        v = respuestas.get(pid, p.get("por_defecto"))
        if tipo == "personas":
            datos = personas(p, v or [])
            ctx.update(datos)
            for x in datos[pid]:
                if p.get("notificar") == "correo":
                    notif_correo.append({"texto": notificacion_correo(p, x)})
                elif p.get("notificar") == "personal":
                    notif_personal.append({"texto": notificacion_personal(p, x)})
        elif tipo == "correo" and p.get("notificar") == "correo":
            ctx[pid] = v
            if v:
                notif_correo.append({"texto": f"{p.get('al', 'Al')} {p['destinatario']} [{v}]"})
        elif tipo == "sino":
            ctx[pid] = verdadero(v) and v not in (False, "no")
        else:
            ctx[pid] = v.strip() if isinstance(v, str) else v
    for x in notif_correo + notif_personal:
        x["texto_min"] = x["texto"][:1].lower() + x["texto"][1:]
    ctx["notif_correo"], ctx["notif_personal"] = notif_correo, notif_personal
    ctx["hay_notif_correo"], ctx["hay_notif_personal"] = bool(notif_correo), bool(notif_personal)

    if firmante:
        f = firmante.get("genero") == "f"
        ctx.update(
            {
                "firmante_nombre": firmante.get("nombre"),
                "firmante_NOMBRE": (firmante.get("nombre") or "").upper(),
                "firmante_cargo": firmante.get("cargo"),
                "firmante_lic": "la licenciada" if f else "el licenciado",
                "juez": "Jueza" if f else "Juez",
                "el_juez": "la Jueza" if f else "el Juez",
            }
        )
    ctx["fecha_acuerdo"] = ctx.get("fecha_acuerdo") or (hoy or date.today()).isoformat()

    # Prescripción: término medio aritmético de la pena (arts. 105 a 108 del Código Penal del Estado)
    try:
        pmin, pmax = int(ctx.get("pena_min_meses") or 0), int(ctx.get("pena_max_meses") or 0)
    except ValueError:
        pmin = pmax = 0
    if pmax:
        medio = (pmin + pmax) // 2
        ctx["termino_medio"] = letras.duracion(medio)
        ctx["pena_min_texto"], ctx["pena_max_texto"] = letras.duracion(pmin), letras.duracion(pmax)
        if ctx.get("fecha_interrupcion"):
            try:
                ctx["fecha_prescripcion"] = _sumar_meses(
                    date.fromisoformat(ctx["fecha_interrupcion"]), medio
                ).isoformat()
            except ValueError:
                pass
    return ctx
