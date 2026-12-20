"""Diagnóstico tras el cierre, sólo en 119. Cambiar exclusivamente la entrada óptica del 122."""

from bancos120 import ROOT, folder, read, write, load_np
from aprender123 import meta
from sello124 import check
from lector123 import predict_stage
from verificar125 import stats, score
from pathlib import Path


def main():
    check()
    dest = folder("119")
    rr = [r for r in read(dest / "rows.json") if r["idx"] is not None]
    policies = read(ROOT / "r124/Politica.json")
    p = load_np(dest / "prev.npz")
    result = {}
    for mode in ["baseline", "common", "opposite", "center"]:
        u = load_np(
            dest / ("122.npz" if mode == "baseline" else "perturb-" + mode + ".npz")
        )
        events = predict_stage(*meta(rr), p, u, policies)[0]
        for r, e in zip(rr, events):
            r[mode] = e
        prior = [score(r, r["baseline"]) for r in rr]
        after = [score(r, r[mode]) for r in rr]
        result[mode] = dict(
            all=stats(rr, mode),
            slow=stats([r for r in rr if (r["T"] or 0) >= 6], mode),
            newFalse=sum(b["fp"] and not a["fp"] for a, b in zip(prior, after)),
            lostHits=sum(a["hit"] and not b["hit"] for a, b in zip(prior, after)),
            gainedHits=sum(not a["hit"] and b["hit"] for a, b in zip(prior, after)),
            changed=sum(a["emitted"] != b["emitted"] for a, b in zip(prior, after)),
        )
        print(
            mode,
            result[mode]["changed"],
            result[mode]["newFalse"],
            result[mode]["lostHits"],
        )
    write(ROOT / "r124/Sensibilidad.json", result)


if __name__ == "__main__":
    main()
