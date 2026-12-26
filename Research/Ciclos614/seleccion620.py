"""Selección congelada en Criterio620.md. No necesita las señales individuales."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def choose(report):
    worlds = ("normal", "adaptada")

    def safe(key):
        return all(
            report[w]["modelos"][key]["fpNuevo"]
            == report[w]["modelos"][key]["anticipaNueva"]
            == 0
            for w in worlds
        )

    def balance(key):
        return sum(report[w]["modelos"][key]["u2"] for w in worlds) / 2

    def change(bank):
        info = report[bank]["cambio620"]
        return info["maeComun"] - info["maeComun618"]

    choice = "618"
    if not safe(choice):
        choice = max(
            (key for key in ("612R", "617T", "617S") if safe(key)), key=balance
        )
    if (
        safe("620")
        and change("tono620") < 0
        and change("normal") <= 0.005
        and balance("620") > balance("618")
    ):
        choice = "620"
    return {
        "lector": choice,
        "seguridad": {k: safe(k) for k in ("618", "620")},
        "cambioErrorOrdinario_s": change("normal"),
        "cambioErrorTono_s": change("tono620"),
        "balance": {
            k: balance(k) for k in ("612R", "617S", "617T", "618", "619", "620")
        },
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "resultado", type=Path, nargs="?", default=HERE / "Resultados620.json"
    )
    print(
        json.dumps(
            choose(json.loads(parser.parse_args().resultado.read_text())), indent=2
        )
    )
