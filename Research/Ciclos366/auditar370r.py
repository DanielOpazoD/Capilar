"""Sin cambiar 370, evaluar la revisión en manos ajenas al desarrollo completo."""

import csv
import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

from replicar370 import GROUPS, ROOT, activate


def replay(item):
    from revision370 import run

    k, sha, value = item
    file = ROOT / "clips" / (k + ".mp4")
    assert sha256(file.read_bytes()).hexdigest() == sha
    result, _, _ = run(file)
    observed = result["revisada"]
    assert bool(observed) == bool(value)
    dif = 0.0
    if observed:
        assert observed["side"] == value["side"] and (observed["t"] is None) == (
            value["t"] is None
        )
        dif = max(
            abs((observed["t"] or 0) - (value["t"] or 0)),
            abs(observed["at"] - value["at"]),
        )
    assert dif < 0.0001
    return {"key": k, "error": dif}


def revised(row):
    from revision370 import refine

    initial = {}
    for k in ("candidato", "cifras", "principal", "estricta"):
        initial[k] = (
            {
                field: float(row[k + "_" + field]) if row[k + "_" + field] else None
                for field in ("side", "t", "at")
            }
            if row[k + "_side"]
            else None
        )
    e = {k: float(row[k]) for k in ("clock", "pmin", "pmax", "upper", "strong")}
    v, reason = refine(initial, e)
    row["revision"] = reason
    for k in ("side", "t", "at"):
        row["revisada_" + k] = v[k] if v else None
    if v:
        row["revisada_side"] = int(v["side"])
    return v


def main():
    activate()
    from serie342 import init

    from auditar370 import record
    from banco366 import HERE
    from controles368 import controls
    from explorar368 import render
    from intermedio368 import verify_cache
    from revision370 import verify

    verify()
    with (HERE / "Evaluacion370.csv").open() as f:
        old = list(csv.DictReader(f))
    samples = []
    curves = {}
    new = []
    with ProcessPoolExecutor(3, initializer=init) as pool:
        for tag in GROUPS:
            rr = render(tag)
            verify_cache(tag)
            aux = controls(tag)
            seen = set()
            for i, r in enumerate(rr):
                row = record(r, tag, aux[r["key"]], curves)
                v = revised(row)
                new.append(row)
                kind = (row["revision"], bool(v))
                if (
                    i % 63 == 0
                    or kind not in seen
                    or (v and (not row["base_side"] or v["side"] != row["base_side"]))
                ):
                    samples.append(pool.submit(replay, (r["key"], r["sha"], v)))
                seen.add(kind)
            print(tag, len(rr), flush=True)
        assert len(new) == 520
        for k in ("key", "seed", "sha"):
            assert not ({str(r[k]) for r in new} & {str(r[k]) for r in old})
        verify()
        with (HERE / "Confirmacion370R.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(new[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(new)
        (HERE / "Curvas370R.json").write_text(
            json.dumps(curves, allow_nan=False, separators=(",", ":")) + "\n"
        )
        checks = [s.result() for s in samples]
        print("paridad", len(checks), flush=True)
        (HERE / "Paridad370R.json").write_text(json.dumps(checks, indent=2) + "\n")


if __name__ == "__main__":
    main()
