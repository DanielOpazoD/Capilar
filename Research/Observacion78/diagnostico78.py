"""Desglose descriptivo posterior. No cambia la regla y no calibra parámetros."""
from collections import Counter
import csv
import json
import numpy as np
from inferir78 import HOME, HERE
from referencia78 import EXAM, get, entrada
from puerta78 import proposals, eligible, quality

def main():
    policy = json.loads((HERE / "Politica.json").read_text())
    with np.load(HOME / f"{EXAM}-78.npz") as data:
        candidates = dict(zip(entrada(EXAM)["key"], proposals(data["a"], data["p"]), strict=True))
    results = {r["key"]: r for r in csv.DictReader((HERE/"Comparacion.csv").open())}
    groups = {}
    for r in get(EXAM):
        v, q = candidates.get(r["key"]), r["q"]
        i = results[r["key"]]
        if v is None:
            reason = "sin perfil"
        elif not quality(q):
            reason = "calidad"
        elif not eligible(q, v):
            reason = "consenso"
        elif v[1] <= policy[str(int(bool(r["z"])))]["cut"]:
            reason = "puntuación"
        else:
            reason = "pasa"
        if reason == "consenso" and not r["prior"]:
            t, score, lower, peak, gap, mass, reg = v
            failed = [key for key, bad in (("masa",lower<=0.42),("pico",peak<=0.30),("discrepancia",gap>=0.9),("rango",not 1<=t<=9.55)) if bad]
            assert failed
            group = "control" if not r["T"] else "rápido" if r["T"]<6 else "lento"
            groups.setdefault("motivos",{}).setdefault(group,Counter())["+".join(failed)] += 1
        if not r["prior"]:
            assert (reason == "pasa") == bool(i["78_seconds"])
        groups.setdefault("cruces" if r["T"] else "controles", Counter())[reason if not r["prior"] else "heredado"] += 1
        if r["prior"]:
            groups.setdefault("heredados", {}).setdefault(
                "falso" if i["77C_fp"] == "True" else "válido", Counter()
            )[reason] += 1
        if r["T"] and r["T"] >= 6:
            groups.setdefault("lentos",Counter())[reason if not r["prior"] else "heredado"] += 1
    (HERE/"Diagnostico.json").write_text(json.dumps(groups, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
