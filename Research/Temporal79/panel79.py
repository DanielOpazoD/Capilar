"""Informe autónomo. No incluye videos ni datos del usuario."""

from pathlib import Path
import csv, json

root = Path(__file__).resolve().parent


def build(folder=root):
    def read(k):
        return json.loads((folder / (k + ".json")).read_text())

    sets = {}
    for source, name in [("Resultados", "Comparacion"), ("Replica", "Replica")]:
        records = []
        with (folder / (name + ".csv")).open() as f:
            for r in csv.DictReader(f):
                if r["T"] or r["79_fp"] == "True":
                    records.append(
                        [
                            float(r["T"]) if r["T"] else None,
                            *[
                                float(r[n + "_seconds"]) if r[n + "_seconds"] else None
                                for n in ("77C", "78", "79")
                            ],
                            r["mode"],
                            r["reason"],
                            r["glove"],
                            r["79_hit"] == "True",
                            r["79_fp"] == "True",
                        ]
                    )
        sets[source] = records
    sets["Conjunto"] = sets["Resultados"] + sets["Replica"]
    model = {k: read(k) for k in (*sets, "Ventanas", "ContrasteCamara", "Ejemplo")}
    model["rows"] = sets
    template = (root / "vista79.html").read_text()
    (folder / "Panel.html").write_text(
        template.replace(
            "__MODEL__",
            json.dumps(model, ensure_ascii=False, separators=(",", ":")).replace(
                "</", "<\\/"
            ),
        )
    )


if __name__ == "__main__":
    build()
