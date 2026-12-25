from pathlib import Path
import json, csv

HERE = Path(__file__).resolve().parent


def build():
    def read(k):
        return json.loads((HERE / k).read_text())

    cases = read("Muestras550.json")
    with (HERE / "Tomas550.csv").open() as f:
        records = {
            (int(row["mano"]), row["caso"]): row
            for row in csv.DictReader(f)
            if row["crf"] == "18"
        }
    for v in cases.values():
        v["decisions"] = [
            records[(v["seed"], k)]["T550"] for k in ("llega", "detenida")
        ]
    payload = dict(
        cases=cases,
        stats=read("Resultados550.json"),
        delays=read("Demora550.json")["frames"],
    )
    (HERE / "Capilar550.html").write_text(
        (HERE / "panel550.html.in")
        .read_text()
        .replace(
            "__DATA__", json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        )
    )


if __name__ == "__main__":
    build()
