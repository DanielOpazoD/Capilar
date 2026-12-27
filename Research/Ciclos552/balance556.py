"""Auditoría independiente de la lectura temprana y del archivo de controles."""

import json

import numpy as np

from evaluar556 import HERE, MODES, avg, combine, digest, n, read


def summary():
    report = {"archivo": {}}
    with np.load(HERE / "Memoria556.npz", allow_pickle=False) as f:
        hands = f["seed"]
        assert len(np.unique(hands)) == 96
        a = f["p"]
        y = f["y"]
        for j, name in enumerate(("544", "550", "556", "memoria", "aislado")):
            v = a[:, j]
            known = np.isfinite(v)
            via = np.isfinite(a[:, 0]) if j != 4 else np.zeros(len(y), bool)
            site = np.where(via, f["core"], f["anatomy"])
            c = f["control"]
            visible = (y > 0) & (y <= a[:, 6 if j == 4 else 5] + f["delta"] + 1e-5)
            correct = site & visible & (abs(y - v) < 0.5)
            err = known & (~visible | ~site)
            if j == 3:
                np.testing.assert_array_equal(v[known], a[known, 2])
            report["archivo"][name] = dict(
                cifras=n(known),
                visibles=n(visible),
                aciertos=n(correct),
                mae=avg(abs(y - v)[known & visible]),
                controles=n(c),
                fp=n(c & known),
                antes=n(known & ~visible & ~c),
                tejido=n(known & ~site),
                malTiempo=n(known & visible & (abs(y - v) >= 0.5)),
                errores=n(err),
                manos=len(np.unique(hands[correct])),
            )
    groups = read()
    d = combine(list(groups.values()))
    assert not set(hands).intersection(d["corto"]["seed"])
    report["sha256"] = digest(HERE / "Memoria556.npz")
    report["limite95Manos"] = 1 - 0.05 ** (1 / 152)
    report["aislado"] = {}
    for mode in MODES:
        s = d[mode]
        v = s["visible"]
        c = s["control"]
        val = s["eligible"]
        p = np.isfinite(s["pred"])
        f = s["case"] == "detenida"
        confident = s["steady"] > 0.8
        o = dict(
            tpEstable=n(v & confident),
            detencionesEstables=n(confident & f),
            detencionesEquivalentes=n(f & s["equivalent"]),
            nulasEstables=n(confident & ~f & c),
            crucesEquivalentes=n(s["equivalent"] & v),
            maxVisible=float(s["score"][val & v].max()),
            maxControl=float(s["score"][val & c].max()),
            potenciales=n(v & val & s["anatomy"] & (abs(s["raw"] - s["y"]) < 0.5)),
            candidatos=n(val & v),
            candidatosControl=n(val & c),
            lentos=n(v & (s["y"] >= 6)),
            manosCifra=len(np.unique(s["seed"][p])),
            cifras=n(p),
        )
        for key, mask in {
            "cruzados": v,
            "pendientes": ~v & ~c,
            "detenidos": f,
            "nulos": ~f & c,
        }.items():
            good = mask[:, None] & s["zoneMask"]
            o[key] = dict(
                n=n(mask),
                pronostico=avg(s["zonePred"][good]),
                actual=avg(s["zoneHold"][good]),
            )
        report["aislado"][mode] = o
    (HERE / "Balance556.json").write_text(
        json.dumps(report, allow_nan=False, indent=2) + "\n"
    )
    return report


if __name__ == "__main__":
    print(summary()["archivo"])
