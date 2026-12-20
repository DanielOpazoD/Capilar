"""Cambiar la fecha que recibe el viejo selector mientras se fija toda la evidencia."""

from bancos126 import *


def test(k):
    rr, p, u, (events, why, z, g) = historical(k)
    rule = old_policy()
    eligible = np.array([r["prev"] is None for r in rr]) & g["credible"]
    t = np.array([r["T"] or -1 for r in rr])
    pos = t >= 0

    def stats(group):
        delta = z["when"][group & pos] - t[group & pos]
        return dict(
            n=int(group.sum()),
            positive=len(delta),
            controls=int((group & ~pos).sum()),
            mae=float(abs(delta).mean()) if len(delta) else None,
            bias=float(delta.mean()) if len(delta) else None,
        )

    contrasts = []
    for edge in [4, 5.8, 7.7]:
        lo, hi = np.digitize([edge - 0.001, edge + 0.001], [4.0, 5.8, 7.7])
        before = eligible & (g["rank"] > rule["cuts"][lo])
        after = eligible & (g["rank"] > rule["cuts"][hi])
        contrasts.append(
            dict(
                edge=edge,
                changed=stats(before ^ after),
                gained=stats(after & ~before),
                lost=stats(before & ~after),
            )
        )
    actual = np.array([e == "cruce adicional" for e in why])
    assert np.array_equal(
        actual, eligible & (g["rank"] > np.array(rule["cuts"])[g["tier"]])
    )
    target = (t >= 6) & (t < 8)
    local = eligible & (abs(z["when"] - 7.7) <= 0.25)
    switched = (g["rank"] > rule["cuts"][3]) & (g["rank"] <= rule["cuts"][2])
    return dict(
        profiles=len(rr),
        eligible=stats(eligible),
        counterfactual=contrasts,
        neighborhood=stats(local),
        changedNear=stats(local & switched),
        actual=stats(actual),
        middle=stats(actual & target),
    )


if __name__ == "__main__":
    data = {k: test(k) for k in PAST}
    write(ROOT / "r126/Discontinuidad.json", data)
    for group in [PAST, prior.NEW]:
        s = [data[k] for k in group]
        print(
            "n",
            sum(x["profiles"] for x in s),
            "eligible",
            sum(x["eligible"]["n"] for x in s),
            "flips",
            [sum(x["counterfactual"][j]["changed"]["n"] for x in s) for j in range(3)],
            "near",
            sum(x["changedNear"]["n"] for x in s),
            sum(x["neighborhood"]["n"] for x in s),
        )
