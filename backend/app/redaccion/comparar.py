"""Diferencias palabra por palabra entre dos borradores (copia en frontend/src/motor/comparar.ts)."""

import re
from difflib import SequenceMatcher


def tokens(texto: str) -> list[str]:
    return re.findall(r"\s+|[^\s]+", texto)


def diferencias(a: str, b: str) -> list[dict]:
    """Lista de tramos {tipo: igual|quitado|agregado, texto}."""
    ta, tb = tokens(a), tokens(b)
    salida: list[dict] = []
    for op, i1, i2, j1, j2 in SequenceMatcher(None, ta, tb, autojunk=False).get_opcodes():
        if op == "equal":
            salida.append({"tipo": "igual", "texto": "".join(ta[i1:i2])})
        else:
            if i2 > i1:
                salida.append({"tipo": "quitado", "texto": "".join(ta[i1:i2])})
            if j2 > j1:
                salida.append({"tipo": "agregado", "texto": "".join(tb[j1:j2])})
    return salida


def resumen(d: list[dict]) -> dict:
    contar = lambda t: sum(len(re.findall(r"\S+", x["texto"])) for x in d if x["tipo"] == t)  # noqa: E731
    return {"agregadas": contar("agregado"), "quitadas": contar("quitado")}
