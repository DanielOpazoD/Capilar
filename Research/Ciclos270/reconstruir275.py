"""Autopsia del error compartido en 215. Acceso al simulador solo después de decidir."""

from pathlib import Path
import json, sys
import numpy as np

ROOT = Path(__file__).resolve().parent


def read(p):
    return json.loads(p.read_text())


DEST = ROOT / "Caso215.json"


def run():
    from rutas270 import PRIOR

    original = read(PRIOR / "Caso215.json")
    rows = read(ROOT / "lecturas/215.json")
    data = []
    for v in original:
        r = next(w for w in rows if w["key"] == v["key"])
        assert all(
            (r[k]["t90"] if r[k] else None) == v["time"][k]
            or abs(r[k]["t90"] - v["time"][k]) < 0.001
            for k in v["time"]
        )
        v["time"] = {
            k: r[k]["t90"] if r[k] else None
            for k in ["244", "256", "262", "264", "268", "274"]
        }
        v["reason"] = r["via"]
        v["evidence"] = r.get("scores")
        data.append(v)
    DEST.write_text(json.dumps(data, indent=1, allow_nan=False) + "\n")


def check():
    a, b, c, d = read(DEST)
    assert b["programmed"] == c["programmed"] == d["programmed"]
    assert max(b["programmed"]) < 0.90 < max(a["programmed"])
    assert b["time"]["268"] and d["time"]["268"] and not c["time"]["268"]
    r = read(ROOT / "lecturas/215.json")
    for v in [a, b, c, d]:
        old = next(w for w in r if v["key"] == w["key"])
        assert old["T"] == v["T"] and old["seed"] == 11300102
        assert v["time"] == {k: old[k]["t90"] if old[k] else None for k in v["time"]}
        assert old.get("scores") == v["evidence"] and old["via"] == v["reason"]
        z = np.asarray(v["zones"])
        assert z.shape == (38, 4)
        np.testing.assert_allclose(np.median(z, 1), v["estimated"])
        np.testing.assert_allclose(np.median(z[-4:].mean(0)), v["meanLate"], atol=1e-6)
        print(
            v["mode"],
            "máximo programado",
            max(v["programmed"]),
            "último segundo",
            v["meanLate"],
            "verificador",
            v["verifier"],
            "268",
            v["time"]["268"],
            "274",
            v["time"]["274"],
            v["reason"],
        )


if __name__ == "__main__":
    if "--generar" in sys.argv:
        run()
    check()
