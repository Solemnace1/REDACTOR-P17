"""Comandos de operación del servidor central.

python -m app.cli seed        juzgado y usuarios de demostración, con machotes base y datos ficticios
python -m app.cli machotes    escribe ../data/machotes.json (lo usa el programa de escritorio y la demo)
"""

import asyncio
import json
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data"


def exportar_machotes(destino: Path = DATA / "machotes.json") -> dict:
    from app.redaccion import base
    from app.redaccion.diseno import PREDETERMINADOS

    datos = {
        "version": 1,
        "parciales": base.PARCIALES,
        "machotes": [base.con_comunes(m) for m in base.MACHOTES],
        "disenos": {k: v.model_dump() for k, v in PREDETERMINADOS.items()},
    }
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(datos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return datos


def main() -> None:
    orden = sys.argv[1] if len(sys.argv) > 1 else ""
    if orden == "seed":
        from seed import main as seed

        asyncio.run(seed())
    elif orden == "machotes":
        d = exportar_machotes()
        print(f"{len(d['machotes'])} machotes → {DATA / 'machotes.json'}")
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
