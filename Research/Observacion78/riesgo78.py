"""Event-level failures are clustered at hand, not frame or intervention."""

from pathlib import Path
import csv, json
from scipy.stats import beta

HERE = Path(__file__).resolve().parent


def detail(rows):
    def stat(key):
        errors = [r for r in rows if r[key + "_fp"] == "True"]
        hands = len(set(r["seed"] for r in rows))
        old = {r["key"] for r in rows if r["77C_fp"] == "True"}
        excess = [r for r in errors if r["key"] not in old]
        m = len(set(r["seed"] for r in excess))
        upper = float(beta.ppf(0.95, m + 1, hands - m)) if m < hands else 1.0
        return dict(
            rows=len(rows),
            hands=hands,
            controls=sum(not r["T"] for r in rows),
            fp=len(errors),
            handsFP=len(set(r["seed"] for r in errors)),
            new=len(excess),
            handsNew=m,
            upper95=upper,
        )

    return {k: stat(k) for k in ("77C", "78")}


if __name__ == "__main__":
    rows = list(csv.DictReader((HERE / "Comparacion.csv").open()))
    allResults = {"all": detail(rows)}
    for key in ("mode", "stage", "name", "glove"):
        allResults[key] = {
            value: detail([r for r in rows if r[key] == value])
            for value in sorted(set(r[key] for r in rows))
        }
    (HERE / "Riesgo.json").write_text(json.dumps(allResults, indent=1))
