"""Números, fechas y horas en letras, como se escriben en los acuerdos:
"veintinueve de septiembre de dos mil veintiséis", "trece horas con cinco minutos",
"3107 (tres mil ciento siete)". Hay una copia idéntica en frontend/src/motor/letras.ts."""

from datetime import date

UNIDADES = [
    "cero",
    "uno",
    "dos",
    "tres",
    "cuatro",
    "cinco",
    "seis",
    "siete",
    "ocho",
    "nueve",
    "diez",
    "once",
    "doce",
    "trece",
    "catorce",
    "quince",
    "dieciséis",
    "diecisiete",
    "dieciocho",
    "diecinueve",
    "veinte",
    "veintiuno",
    "veintidós",
    "veintitrés",
    "veinticuatro",
    "veinticinco",
    "veintiséis",
    "veintisiete",
    "veintiocho",
    "veintinueve",
]
DECENAS = ["", "", "", "treinta", "cuarenta", "cincuenta", "sesenta", "setenta", "ochenta", "noventa"]
CENTENAS = [
    "",
    "ciento",
    "doscientos",
    "trescientos",
    "cuatrocientos",
    "quinientos",
    "seiscientos",
    "setecientos",
    "ochocientos",
    "novecientos",
]
MESES = [
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
]


def _menor_mil(n: int) -> str:
    if n < 30:
        return UNIDADES[n]
    if n < 100:
        d, u = divmod(n, 10)
        return DECENAS[d] + (f" y {UNIDADES[u]}" if u else "")
    if n == 100:
        return "cien"
    c, r = divmod(n, 100)
    return CENTENAS[c] + (f" {_menor_mil(r)}" if r else "")


def numero(n: int, apocope: bool = False) -> str:
    """En letras. `apocope` = "un"/"veintiún" (antes de sustantivo: "un año", "veintiún días")."""
    if n < 0:
        return "menos " + numero(-n, apocope)
    if n < 1000:
        t = _menor_mil(n)
    elif n < 1_000_000:
        m, r = divmod(n, 1000)
        t = ("mil" if m == 1 else f"{_apocopar(_menor_mil(m))} mil") + (f" {_menor_mil(r)}" if r else "")
    else:
        mi, r = divmod(n, 1_000_000)
        t = ("un millón" if mi == 1 else f"{_apocopar(numero(mi))} millones") + (f" {numero(r)}" if r else "")
    return _apocopar(t) if apocope else t


def _apocopar(t: str) -> str:
    if t.endswith("veintiuno"):
        return t[:-9] + "veintiún"
    if t.endswith("uno"):
        return t[:-3] + "un"
    return t


def _femenino(t: str) -> str:
    return t[:-3] + "una" if t.endswith("uno") else t


def fecha(f: date) -> str:
    """'29 de septiembre de 2026' en letras. El primero del mes se escribe "primero"."""
    dia = "primero" if f.day == 1 else numero(f.day)
    return f"{dia} de {MESES[f.month - 1]} de {numero(f.year)}"


def hora(h: int, m: int) -> str:
    """'13:05' → 'trece horas con cinco minutos'; '1:00' → 'una hora'."""
    hh = "una hora" if h == 1 else f"{_femenino(numero(h))} horas"
    if not m:
        return hh
    mm = "un minuto" if m == 1 else f"{numero(m, apocope=True)} minutos"
    return f"{hh} con {mm}"


def cifra(n: int) -> str:
    """'3107 (tres mil ciento siete)': la forma en que se escriben los números de domicilio."""
    return f"{n} ({numero(n)})"


def duracion(meses: int) -> str:
    """54 → 'cuatro años seis meses'."""
    a, m = divmod(meses, 12)
    partes = []
    if a:
        partes.append(f"{numero(a, apocope=True)} año{'s' if a != 1 else ''}")
    if m:
        partes.append(f"{numero(m, apocope=True)} mes{'es' if m != 1 else ''}")
    return " ".join(partes) or "cero meses"
