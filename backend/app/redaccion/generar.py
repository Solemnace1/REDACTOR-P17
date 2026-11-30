"""Del cuestionario a los borradores: arma el contexto, genera cada variante del machote y la revisa."""

from app.redaccion import contexto as ctx_mod
from app.redaccion import plantillas, revision


def visible(p: dict, respuestas: dict) -> bool:
    cond = p.get("mostrar_si")
    if not cond:
        return True
    v = respuestas.get(cond["id"])
    if isinstance(cond.get("valor"), bool):
        return plantillas.verdadero(v) == cond["valor"] and (v not in (False, "no") or not cond["valor"])
    return str(v) == str(cond.get("valor"))


def faltan_requeridas(preguntas: list[dict], respuestas: dict) -> list[str]:
    salida = []
    for p in preguntas:
        if not p.get("requerido") or not visible(p, respuestas):
            continue
        v = respuestas.get(p["id"], p.get("por_defecto"))
        if p.get("tipo") == "personas":
            ok = any((x.get("nombre") or "").strip() for x in (v or []))
        else:
            ok = v not in (None, "", [])
        if not ok:
            salida.append(p["etiqueta"])
    return salida


def etiquetas(preguntas: list[dict]) -> dict:
    e = {p["id"]: p["etiqueta"] for p in preguntas}
    for p in preguntas:
        if p.get("tipo") == "personas":
            for suf in ("nombre", "NOMBRE", "nombres", "correo"):
                e[f"{p['id']}_{suf}"] = f"{p['etiqueta']}{' (correo)' if suf == 'correo' else ''}"
    e.update(
        {
            "termino_medio": "pena mínima y máxima",
            "fecha_prescripcion": "fecha de prescripción",
            "pena_min_texto": "pena mínima",
            "pena_max_texto": "pena máxima",
            "firmante_NOMBRE": "quién firma",
            "firmante_cargo": "cargo de quien firma",
            "firmante_lic": "quién firma",
            "iniciales": "iniciales",
        }
    )
    return e


def generar(
    machote: dict,
    parciales: dict,
    respuestas: dict,
    firmante: dict | None,
    juzgado: dict | None = None,
    escrito: str | None = None,
    solo: str | None = None,
) -> list[dict]:
    """Un borrador por variante: {variante, nombre, texto, faltantes, hallazgos}."""
    preguntas = machote["preguntas"]
    resp = {p["id"]: respuestas.get(p["id"]) for p in preguntas if visible(p, respuestas)}
    resp = {k: v for k, v in resp.items() if v is not None}
    ctx = ctx_mod.construir(preguntas, resp, firmante, juzgado)
    if firmante:
        ctx["firmante_genero"] = firmante.get("genero")
    et = etiquetas(preguntas)
    salida = []
    for v in machote["variantes"]:
        if solo and v["clave"] != solo:
            continue
        local = dict(ctx)
        local["rubro"] = plantillas.render(v.get("rubro", machote["nombre"].upper()), local, parciales, et)[0].strip()
        texto, faltantes = plantillas.render(v["plantilla"], local, parciales, et)
        salida.append(
            {
                "variante": v["clave"],
                "nombre": v["nombre"],
                "texto": texto,
                "faltantes": faltantes,
                "hallazgos": revision.revisar(texto, local, escrito),
            }
        )
    return salida


def revisar_texto(
    machote: dict, respuestas: dict, firmante: dict | None, texto: str, escrito: str | None = None
) -> list[dict]:
    """Revisión de un texto editado a mano, con el contexto de las respuestas."""
    preguntas = machote["preguntas"]
    resp = {
        p["id"]: respuestas.get(p["id"])
        for p in preguntas
        if visible(p, respuestas) and respuestas.get(p["id"]) is not None
    }
    ctx = ctx_mod.construir(preguntas, resp, firmante)
    if firmante:
        ctx["firmante_genero"] = firmante.get("genero")
    return revision.revisar(texto, ctx, escrito)
