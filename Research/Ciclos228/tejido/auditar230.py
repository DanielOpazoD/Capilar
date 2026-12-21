"""Volver a calcular las tablas con NumPy sin necesitar material de imagen."""

from pathlib import Path
import hashlib, json, sys
import numpy as np

ROOT = Path(__file__).resolve().parent
CONTROLS = ("oculto", "sustitucion", "ruido")
METHODS = ("base", "sinPliegue", "nuevo")


def read(name):
    return json.loads((ROOT / name).read_text())


def stats(x):
    if not len(x):
        return None
    return round(float(np.mean(x)), 5)


def metric(batch, k):
    z = [r[k] for row in batch for r in row if r[k] is not None]
    errors = [v[0] for v in z]
    return dict(
        n=len(batch) * 6,
        accepted=len(z),
        accurate=sum(v < 1 for v in errors),
        mae=stats(errors),
        center=stats([v[1] for v in z]),
        p95=round(float(np.quantile(errors, 0.95)), 5) if z else None,
        visible=sum(v[2] for v in z),
        centerVisible=sum(v[3] for v in z),
        leaks=sum(v[4] for v in z),
        usable=sum(v[0] < 1 and v[3] and v[2] >= 7 and v[4] == 0 for v in z),
        complete=sum(all(r[k] and r[k][0] < 1 for r in row) for row in batch),
    )


def comparison(batch, boot):
    joint = []
    delta = []
    for row in batch:
        common = [r["nuevo"][0] - r["base"][0] for r in row if r["base"] and r["nuevo"]]
        joint.extend(common)
        delta.append(
            sum(
                int(bool(r["nuevo"] and r["nuevo"][0] < 1))
                - int(bool(r["base"] and r["base"][0] < 1))
                for r in row
            )
        )
    a = np.array(delta)
    q = np.quantile(a[boot].mean(1) / 6, [0.025, 0.975])
    return dict(
        joint=len(joint),
        changeMAE=stats(joint),
        accurateDifference=int(a.sum()),
        interval=q.round(6).tolist(),
    )


def analyse(group):
    records = read(group + ".json")
    assert len(records) == {"piloto": 30, "palmar": 40, "video": 18}[group]
    ids = np.random.default_rng(230).integers(len(records), size=(10000, len(records)))
    out = {}
    for codec in records[0]["conditions"]:
        panel = {}
        for case in records[0]["conditions"][codec]:
            batch = [r["conditions"][codec][case] for r in records]
            assert all(len(x) == 6 for x in batch)
            if case in CONTROLS:
                panel[case] = dict(n=6 * len(batch)) | {
                    k: sum(r[k] is not None for row in batch for r in row)
                    for k in METHODS
                }
                continue
            panel[case] = {k: metric(batch, k) for k in METHODS} | dict(
                paired=comparison(batch, ids)
            )
        out[codec] = panel
    if group == "video":
        pairs = sum([r["natural"] for r in records], [])
        assert len(pairs) == 108

        def equiv(k):
            z = [r[k] for r in pairs]
            dif = [r[2] for r in z if r[2] is not None]
            return dict(
                n=len(z),
                accepted=sum(r[0] for r in z),
                joint=len(dif),
                toggle=sum(r[0] != r[1] for r in z),
                consistent=sum(x < 1 for x in dif),
                mean=stats(dif),
            )

        out["real"] = {k: equiv(k) for k in METHODS}
    return out


def decide(results):
    groups = [
        results[k][codec]
        for k in ("palmar", "video")
        for codec in ("base", "comprimido")
    ]
    tests = dict(
        controls=all(
            not g[c]["nuevo"]
            for g in groups + [results["video"]["previo"]]
            for c in CONTROLS
        ),
        hidden=all(
            not g["parcial"]["nuevo"]["leaks"]
            for g in groups + [results["video"]["previo"]]
        ),
        improve=all(g["giro"]["paired"]["accurateDifference"] > 0 for g in groups),
        quality=all(
            g[k]["nuevo"]["accurate"] >= 0.8 * g[k]["nuevo"]["n"]
            for g in groups
            for k in ("giro", "sombra", "reflejo")
        ),
        equivariance=results["video"]["real"]["nuevo"]["consistent"]
        >= results["video"]["real"]["base"]["consistent"],
    )
    return dict(checks=tests, passed=all(tests.values()))


def main():
    for f, digest in read("Sello.json").items():
        assert hashlib.sha256((ROOT / f).read_bytes()).hexdigest() == digest
    tab = {k: analyse(k) for k in ["piloto", "palmar", "video"]}
    tab["decision"] = decide(tab)
    report = ROOT / "Resultados.json"
    if "--exportar" in sys.argv:
        with report.open("x") as f:
            json.dump(tab, f, indent=1, allow_nan=False)
    assert read("Resultados.json") == tab
    print("230 · 40 pulpejos y 18 videos de desarrollo verificados.", tab["decision"])


if __name__ == "__main__":
    main()
