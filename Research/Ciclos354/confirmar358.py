"""Abrir la repetición adicional y reproducir 358R en los casos previos."""

import csv
import json

import auditar354
import banco354
import preparar355
from banco354 import HERE
from lector358r import revision, verify
from puntuacion358 import MODES, read
from reserva358 import REPEAT, REPLAY, activate


def audit():
    prior = {r["seed"] for tag in banco354.SETS for r in banco354.records(tag)}
    old = {r["sha"] for tag in banco354.SETS for r in banco354.records(tag)}
    assert len(prior) == 120 and len(old) == 1920
    auditar354.B = REPLAY
    unique = set()
    counts = {}
    for tag, seeds in REPEAT.items():
        assert prior.isdisjoint(seeds)
        prior.update(seeds)
        for s in seeds:
            preparar355.ready(REPLAY / f"meta/{s}.json")
            prefix, rows = auditar354.audit(s)
            assert prefix.isdisjoint(unique)
            unique.update(prefix)
            assert old.isdisjoint(r["sha"] for r in rows)
            old.update(r["sha"] for r in rows)
        counts[tag] = len(seeds)
    print("Auditoría", counts, len(old), flush=True)
    return len(old)


def revise(rr):
    for r in rr:
        predictions = {
            k: (
                {
                    "side": int(r[k + "_side"]),
                    "t": float(r[k + "_t"]),
                    "at": float(r[k + "_at"]),
                }
                if r[k + "_t"]
                else None
            )
            for k in MODES
        }
        m = {k[4:]: float(v) for k, v in r.items() if k.startswith("obs_") and v}
        m["valid"] = r["valid"] == "True"
        p = revision(predictions, m)
        for k in ("t", "side", "at"):
            r["revision_" + k] = p[k] if p else ""
    return rr


def write(tag, src):
    rr = revise(read(src))
    with (HERE / (tag + "358R.csv")).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rr[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rr)
    print(tag, len(rr), flush=True)


def main():
    import examinar358
    import medir355

    verify()
    for group in ("Examen", "Replica", "Regresion", "Adicional"):
        write(group, group + "358.csv")
    unique = audit()
    activate()
    preparar355.B = REPLAY
    medir355.B = REPLAY
    examinar358.B = REPLAY
    examinar358.HERE = REPLAY
    for key, label in (("examen", "Control"), ("replica", "Transferencia")):
        preparar355.capture(key)
        examinar358.run(key)
        write(label, REPLAY / (key.capitalize() + "358.csv"))
    verify()
    (HERE / "Auditoria358R.json").write_text(
        json.dumps(
            {
                "videosTotal": 2560,
                "hashes": unique,
                "sets": {k: list(v) for k, v in REPEAT.items()},
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
