"""Repetir sin cambios de admisión ni reloj en 96 manos exclusivamente lentas."""

from auditoria import pares82 as old
from auditoria.revisar import merge


def analyze(rows):
    assert len(rows) == 576
    for i in range(96):
        h = rows[6 * i : 6 * i + 6]
        assert {r["seed"] for r in h} == {3740001 + i}
        assert [r["slot"] for r in h] == list(range(6))
        assert 6 <= h[0]["T"] == h[2]["T"] <= 9.5 and not any(
            h[j]["T"] for j in (1, 3, 4, 5)
        )

    def compare(key):
        a = [
            {**r, "81": old.score(r, r["base"]), "82": old.score(r, r[key])}
            for r in rows
        ]
        return dict(
            all=old.clips(a),
            paired=old.paired(list(zip(a[::6], a[2::6]))),
            clean=old.clips(a[::6]),
            rebound=old.clips(a[2::6]),
        )

    data = merge(compare("event"), compare("online"))
    a, b = data["all"]["82B"], data["all"]["83"]
    data["newFPs"] = sorted(set(b["fpKeys"]) - set(a["fpKeys"]))
    data["passes"] = (
        not data["newFPs"]
        and b["valid"] > a["valid"]
        and b["hit"] > a["hit"]
        and None not in [a["mae"], b["mae"]]
        and b["mae"] <= a["mae"]
        and b["precision"] >= a["precision"]
        and data["paired"]["83"]["bothHit"] > data["paired"]["82B"]["bothHit"]
    )
    return data


if __name__ == "__main__":
    import torch
    from sellar83 import verify
    from datos83 import clips
    from lector83 import measure
    from inferir83 import load
    from evaluar83 import save, table

    verify()
    torch.set_num_threads(3)
    rr, x, v = clips({"lentos83": range(3740001, 3740097)})
    measure(rr, x, v, load())
    save("Lentos", rr)
    table(rr, "Lentos")
    data = analyze(rr)
    save("Replica", data)
    print(data["passes"], data["all"]["83"])
