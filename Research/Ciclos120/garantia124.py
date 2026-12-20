"""Pruebas aisladas de los límites de la regla en el lector y la evaluación."""

import numpy as np
from lector123 import decide
from verificar125 import score, stats
from elegir124 import direct
from aprender123 import meta
from elegir124 import vector


def main():
    rng = np.random.default_rng(124)
    n = 400

    def old():
        return (
            dict(onset=2.0, t90=float(rng.uniform(1, 9.5)), at=11.9)
            if rng.uniform() < 0.6
            else None
        )

    rows = [
        dict(
            anchor=old(),
            origin=old(),
            prev=old(),
            onset=2.0,
            start=2.0,
            T=None,
            key=str(i),
        )
        for i in range(n)
    ]
    policy = dict(
        cuts=[2.0, 3.0, 4.0, 5.0], support=0.7, floor=0.16, blend=0.4, lateBlend=0.7
    )
    z = dict(
        when=rng.uniform(1, 9, n),
        consensus=rng.uniform(size=n),
        rank=rng.uniform(0, 7, n),
        credible=rng.uniform(size=n) > 0.3,
        tier=rng.integers(4, size=n),
    )
    ev, why = decide(*meta(rows), z, z, policy)
    np.testing.assert_allclose(
        direct(vector(rows), z, policy), [-1 if not e else e["t90"] for e in ev]
    )
    for i, e in enumerate(ev):
        r = rows[i]
        if e:
            assert score(r, e)["fp"]
            if r["prev"]:
                assert abs(e["t90"] - r["prev"]["t90"]) <= 0.380001
            else:
                assert z["rank"][i] > policy["cuts"][z["tier"][i]] and z["credible"][i]
    r = dict(start=2.0, key="control", T=6.0)

    def event(t, at=11.9):
        return dict(onset=2.0, t90=t, at=at)

    assert not score(r, event(6.5))["hit"]
    assert score(r, event(6.4999))["hit"]
    assert score(r, event(5.8, 7.999))["early"]
    assert stats([dict(r, event=event(7.0))], "event")["large"] == 1
    print(
        "400 decisiones emparejadas, controles, anticipación, tolerancias y límites correctos."
    )


if __name__ == "__main__":
    main()
