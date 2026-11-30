"""Motor de machotes. Hay una copia idéntica en frontend/src/motor/plantillas.ts (la demo
genera los mismos borradores en el navegador; las pruebas de ambos lados usan los mismos casos).

Sintaxis de un machote:
    {{campo}}                     valor de una respuesta (o de un dato calculado)
    {{campo|letra|mayus}}         filtros: letra (fecha o número en letras), hora, cifra,
                                  mayus, minus, capital (primera letra en mayúscula), lista ("A, B y C")
    {{#si campo}}…{{/si}}         solo si hay respuesta (o si es "sí"); también {{#si campo=valor}}
    {{#no campo}}…{{/no}}         solo si NO hay respuesta
    {{#cada lista}}…{{/cada}}     repite por cada persona o elemento; dentro, {{n}} es el número
    {{>parcial}}                  inserta un bloque común (encabezado, notificaciones, firma…)
    **negritas**  __cursivas__    formato que conserva el Word

Si falta un dato, en su lugar queda "[ETIQUETA]" para que se vea y la revisión lo marque.
"""

import re
from datetime import date

from app.redaccion import letras

TOKEN = re.compile(r"\{\{(.*?)\}\}", re.S)


class ErrorPlantilla(ValueError):
    pass


def _arbol(plantilla: str) -> list:
    raiz: list = []
    pila: list[tuple[str, str, list]] = [("raiz", "", raiz)]
    pos = 0
    for m in TOKEN.finditer(plantilla):
        if m.start() > pos:
            pila[-1][2].append(plantilla[pos : m.start()])
        pos = m.end()
        t = m.group(1).strip()
        if t.startswith("#"):
            tipo, _, arg = t[1:].partition(" ")
            if tipo not in ("si", "no", "cada"):
                raise ErrorPlantilla(f"Bloque desconocido: {{{{#{tipo}}}}}")
            nodo: list = []
            pila[-1][2].append((tipo, arg.strip(), nodo))
            pila.append((tipo, arg.strip(), nodo))
        elif t.startswith("/"):
            if len(pila) == 1 or pila[-1][0] != t[1:].strip():
                raise ErrorPlantilla(f"Cierre sin abrir: {{{{{t}}}}}")
            pila.pop()
        elif t.startswith(">"):
            pila[-1][2].append(("parcial", t[1:].strip(), None))
        else:
            pila[-1][2].append(("var", t, None))
    if len(pila) > 1:
        raise ErrorPlantilla(f"Falta cerrar {{{{#{pila[-1][0]} {pila[-1][1]}}}}}")
    pila[-1][2].append(plantilla[pos:])
    return raiz


def _valor(ctx: dict, ruta: str):
    v = ctx
    for parte in ruta.split("."):
        if isinstance(v, dict) and parte in v:
            v = v[parte]
        elif isinstance(v, list) and parte.isdigit() and int(parte) < len(v):
            v = v[int(parte)]
        else:
            return None
    return v


def verdadero(v) -> bool:
    if isinstance(v, str):
        return v.strip() not in ("", "no", "false")
    return bool(v)


def _fecha(v) -> date | None:
    if isinstance(v, date):
        return v
    try:
        return date.fromisoformat(str(v)[:10])
    except ValueError:
        return None


FILTROS = {
    "mayus": lambda v: str(v).upper(),
    "minus": lambda v: str(v).lower(),
    "capital": lambda v: str(v)[:1].upper() + str(v)[1:],
    "letra": lambda v: letras.fecha(_fecha(v)) if _fecha(v) else letras.numero(int(v)) if str(v).isdigit() else str(v),
    "hora": lambda v: (
        letras.hora(*map(int, str(v).split(":")[:2])) if re.fullmatch(r"\d{1,2}:\d{2}", str(v)) else str(v)
    ),
    "cifra": lambda v: letras.cifra(int(v)) if str(v).isdigit() else str(v),
    "lista": lambda v: unir(v) if isinstance(v, list) else str(v),
}


def unir(xs: list) -> str:
    xs = [str(x) for x in xs if str(x).strip()]
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " y " + xs[-1] if xs else ""


def _render(nodos: list, ctx: dict, parciales: dict, etiquetas: dict, faltantes: list, prof: int = 0) -> str:
    if prof > 10:
        raise ErrorPlantilla("Demasiados bloques anidados")
    salida = []
    for n in nodos:
        if isinstance(n, str):
            salida.append(n)
            continue
        tipo, arg, hijos = n
        if tipo == "var":
            nombre, *filtros = [x.strip() for x in arg.split("|")]
            v = _valor(ctx, nombre)
            if v is None or v == "" or v == []:
                etiqueta = etiquetas.get(nombre, nombre.replace("_", " ").replace(".", " "))
                faltantes.append(etiqueta)
                salida.append(f"[{etiqueta.upper()}]")
                continue
            for f in filtros:
                if f not in FILTROS:
                    raise ErrorPlantilla(f"Filtro desconocido: {f}")
                v = FILTROS[f](v)
            salida.append(str(v))
        elif tipo == "parcial":
            if arg not in parciales:
                raise ErrorPlantilla(f"No existe el bloque {{{{>{arg}}}}}")
            salida.append(_render(_arbol(parciales[arg]), ctx, parciales, etiquetas, faltantes, prof + 1))
        elif tipo in ("si", "no"):
            campo, _, esperado = arg.partition("=")
            v = _valor(ctx, campo.strip())
            cumple = (str(v) == esperado.strip()) if esperado else verdadero(v)
            if cumple == (tipo == "si"):
                salida.append(_render(hijos, ctx, parciales, etiquetas, faltantes, prof + 1))
        elif tipo == "cada":
            for i, item in enumerate(_valor(ctx, arg) or [], 1):
                interno = {
                    **ctx,
                    **(item if isinstance(item, dict) else {"valor": item}),
                    "n": i,
                    "ultimo": i == len(_valor(ctx, arg)),
                }
                salida.append(_render(hijos, interno, parciales, etiquetas, faltantes, prof + 1))
    return "".join(salida)


def limpiar(texto: str) -> str:
    """Quita espacios sobrantes y deja un renglón en blanco entre párrafos."""
    texto = re.sub(r"[ \t]+\n", "\n", texto)
    texto = re.sub(r"[ \t]{2,}", " ", texto)
    texto = re.sub(r" +([,.;:])", r"\1", texto)
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    return texto.strip() + "\n"


def render(
    plantilla: str, ctx: dict, parciales: dict | None = None, etiquetas: dict | None = None
) -> tuple[str, list[str]]:
    """Devuelve (texto, campos que faltaron)."""
    faltantes: list[str] = []
    texto = _render(_arbol(plantilla), ctx, parciales or {}, etiquetas or {}, faltantes)
    return limpiar(texto), sorted(set(faltantes))


def validar(plantilla: str, parciales: dict) -> None:
    """Lanza ErrorPlantilla si el machote no se puede usar (bloques sin cerrar, parciales inexistentes…)."""

    def recorrer(nodos):
        for n in nodos:
            if isinstance(n, tuple):
                if n[0] == "parcial" and n[1] not in parciales:
                    raise ErrorPlantilla(f"No existe el bloque {{{{>{n[1]}}}}}")
                if n[0] == "var":
                    for f in [x.strip() for x in n[1].split("|")][1:]:
                        if f not in FILTROS:
                            raise ErrorPlantilla(f"Filtro desconocido: {f}")
                if n[2]:
                    recorrer(n[2])

    recorrer(_arbol(plantilla))
