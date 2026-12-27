import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(s):
    return json.loads((ROOT / s).read_text())


def label(row, k):
    e = row[k]
    if e is None or row["T"] is None or e["at"] + 1e-7 < row["start"] + row["T"]:
        return 3
    err = abs(row["T"] - e["t90"])
    return 0 if err < 0.50 else 1 if err < 1 else 2


rows = read("Pares.json")
pairs = {
    k: [[label(u, k), label(v, k)] for u, v in zip(rows[::4], rows[2::4])]
    for k in ("178", "184")
}
db = dict(
    results=read("Resultado.json"),
    trial=read("Contraste.json"),
    arms=read("Brazos.json")["total"],
    pairs=pairs,
    ranks=read("Exploracion.json")["ranking"]["reto"],
)
(ROOT / "Panel.html").write_text(
    (ROOT / "Panel.in.html")
    .read_text()
    .replace("DATOS_AQUI", json.dumps(db, ensure_ascii=False, allow_nan=False))
)
