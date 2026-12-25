"""Panel autocontenido con un ejemplo prefijado del simulador."""

from pathlib import Path
import json

HERE = Path(__file__).resolve().parent


def build():
    def read(path):
        return json.loads((HERE / path).read_text())

    payload = dict(
        eg=read("Ejemplo545.json"),
        metrics=read("Resultados545.json"),
        rep=read("Confirmacion545.json"),
    )
    template = (HERE / "panel545.html.in").read_text()
    (HERE / "Capilar545.html").write_text(
        template.replace("__PAYLOAD__", json.dumps(payload, ensure_ascii=False))
    )


if __name__ == "__main__":
    build()
