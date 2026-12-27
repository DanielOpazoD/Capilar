import csv
import sys

import numpy as np
from concordancia import Lector80C, agree
from validar import (
    HOME,
    ROOT,
    appearance,
    data,
    device,
    first,
    load,
    predict,
    score,
    signal,
    stats,
    verify,
    write,
)


def run(fresh):
    verify()
    if fresh:
        rr, x = data()
        p = predict(load(device()), x)
        name = "Nueva"
    else:
        rr, x = first.data()
        p = np.load(HOME / "auditoria.npz")["p"]
        name = "Inicial"
    z = signal(p, appearance(x))
    details = []
    for r in rr:
        v = None if r["idx"] is None else z[r["idx"]]
        e = agree(r["old"], r["onset"], v)
        r["79"] = score(r, r["old"])
        r["80"] = score(r, e)
        details.append(
            dict(
                key=r["key"],
                group=r["group"],
                seconds=e and e["t90"],
                at=e and e["at"],
                changed=e != r["old"],
            )
        )

    def report(group):
        a, b = [stats([(r, r[k]) for r in group]) for k in ("79", "80")]
        return {
            "79": a,
            "80C": b,
            "newfp": sum(r["80"]["fp"] and not r["79"]["fp"] for r in group),
        }

    main = [r for r in rr if not r.get("paired")]
    slow = [r for r in main if (r["T"] or 0) >= 6]
    info = dict(
        total=report(main),
        all=report(rr),
        slow=report(slow),
        ci=first.bootstrap(main),
        ciSlow=first.bootstrap(slow),
    )
    info["pass"] = (
        all(
            first.passes(dict(t, **{"80": t["80C"]}))
            for t in (info["total"], info["slow"])
        )
        and not info["all"]["newfp"]
    )
    write("Concordancia" + name + ".json", info)
    with (ROOT / ("Concordancia" + name + ".csv")).open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(details[0]))
        w.writeheader()
        w.writerows(details)
    print(
        name,
        info["total"]["80C"],
        info["slow"]["80C"],
        info["all"]["newfp"],
        flush=True,
    )
    if fresh:
        reader = Lector80C()
        for d in details:
            if d["changed"]:
                e = reader.analizar(HOME / d["group"] / "clips" / (d["key"] + ".mp4"))
                assert (
                    abs(e["t90"] - d["seconds"]) <= 1 / 30
                    and abs(e["at"] - d["at"]) <= 1 / 30
                )
        print("Relectura OK")


if __name__ == "__main__":
    run("--nueva" in sys.argv)
