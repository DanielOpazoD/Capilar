import json, csv
import numpy as np
from cierre532 import signals
from rutas532 import HERE

rows = json.loads((HERE / "Evaluacion532.json").read_text())
report = json.loads((HERE / "Resultados532.json").read_text())
with np.load(HERE / "Examen532.npz") as f:
    x = f["x"]
with (HERE / "Comparacion532.csv").open("w") as f:
    w = csv.writer(f)
    keys = "key seed case T crf available onset pre signal primary backup curve ensemble reason".split()
    w.writerow(keys)
    for r in rows:
        w.writerow([r.get(k) for k in keys])
cases = []


def trace(a):
    return np.median(signals(a)[0], axis=1)[a[:, -1] > 0].round(5).tolist()


for i, r in enumerate(rows):
    if not r["T"]:
        continue
    cases.append(
        dict(
            num=i // 9 + 1,
            k=r["crf"],
            t=r["T"],
            post=r["available"],
            a=trace(x[i]),
            b=trace(x[i + 3]),
            same=np.array_equal(x[i], x[i + 3]),
            short=r["primary"],
            base=r["backup"],
            limit=rows[i + 3]["limit"],
            change=r["signal"],
        )
    )
out = (
    (HERE / "plantilla532.html")
    .read_text()
    .replace("@@DATA@@", json.dumps(cases))
    .replace("@@TABLE@@", json.dumps(report))
)
(HERE / "Capilar532.html").write_text(out)
