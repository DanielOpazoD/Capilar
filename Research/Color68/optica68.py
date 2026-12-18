"""Auditar el color con las referencias de simulación después de producir las predicciones."""

import sys

import numpy as np
from relevo67 import read

from banco68 import ROOT, save
from inferir68 import groups, weights

METHODS = ("camara", "falange", "anillo", "quieto", "breve", "reconstruido")


def pmean(v):
    return float(np.mean(v)) if len(v) else None


def ring(pix, rest):
    # Control analítico sugerido por la revisión. Aproximar la cámara con gamma 2,2.
    # Ajustar brillo aditivo neutro y ganancia comunes a los ocho testigos del anillo.
    current = (pix / 255.0) ** 2.2
    reference = (rest[:, None] / 255.0) ** 2.2
    a = reference[:, :, 13:21]
    b = current[:, :, 13:21]
    normal = a - a.mean(-1, keepdims=True)
    slope = np.sum(normal * b, -1) / np.maximum(0.0001, np.sum(normal * normal, -1))
    gain = np.clip(np.median(slope, 2), 0.4, 2.0)[:, :, None, None]
    bias = np.median((b - gain * a).mean(-1), 2)[:, :, None, None]
    corrected = np.clip((current[:, :, :13] - bias) / gain, 0.0, 1.0) ** (1 / 2.2)
    return corrected * 255.0 - rest[:, None, :13]


def signals(f, net):
    change = f["pix"] - f["rest"][:, None]
    raw = change[:, :, :13]
    shaft = raw - np.median(change[:, :, 21:36], axis=2, keepdims=True)
    return dict(
        camara=raw,
        falange=shaft,
        anillo=ring(f["pix"], f["rest"]),
        quieto=np.zeros_like(raw),
        breve=net["delta"][:, 0],
        reconstruido=net["delta"].mean(1),
    )


def evaluate(name):
    assert read(ROOT / f"color/{name}.json")["files"] == weights()
    rows = read(ROOT / f"{name}.json")
    record = []
    pairs = []
    factorial = []
    for _, seed, batch in groups(rows):
        with (
            np.load(ROOT / f"puntos/{seed}.npz", allow_pickle=False) as f,
            np.load(ROOT / f"color/{seed}.npz", allow_pickle=False) as net,
            np.load(ROOT / name / f"{seed}.npz", allow_pickle=False) as gt,
        ):
            time = gt["g"][..., 1]
            visible = (gt["z"][..., 2] >= 0.5) & (time >= gt["g"][..., 5])[..., None]
            clean = gt["clean"]
            target = clean - clean[:, :1]
            series = signals(f, net)
            base = net["base"].mean(1)
            status = f["ok"]
            d = net["d"].mean(1)
            q = net["q"]
            sensed = f["pix"][:, :, :13]
            truth = gt["z"][..., 3]
        for j, r in enumerate(batch):
            if not status[j]:
                continue
            obj = dict(
                key=r["key"],
                seed=seed,
                case=r["case"],
                law=r["law"],
                condition=r["condition"],
                bits=r["bits"],
            )
            for k, v in series.items():
                err = np.abs(target[j] - v[j]).mean(-1)
                for cut, w in [("all", visible[j]), ("late", visible[j] & (time[j] >= 6.0)[:, None])]:
                    obj[k + "_" + cut] = pmean(err[w])
            obj["absolute_raw"] = pmean(abs(clean[j] - sensed[j])[visible[j]])
            obj["absolute_restored"] = pmean(
                abs(clean[j] - (base[j] + series["reconstruido"][j]))[visible[j]]
            )
            obj["fraction"] = pmean(abs(d[j] - truth[j])[visible[j]])
            record.append(obj)
            if r["case"] in ("gemelo", "detenido") and status[j - 1]:
                prefix = r["shared"]
                pd = float(abs(q[j, :, :prefix] - q[j - 1, :, :prefix]).max())
                pre = float(
                    abs(
                        series["reconstruido"][j, :prefix] - series["reconstruido"][j - 1, :prefix]
                    ).max()
                )
                both = (time[j] >= 9.25)[:, None] & visible[j] & visible[j - 1]
                # G y B aumentan con el blanqueamiento del simulador.
                item = dict(slow=r["case"] == "gemelo", preRGB=pre, preQ=pd, bits=r["bits"])
                for key, x in {**series, "truth": target}.items():
                    item[key] = pmean((x[j, ..., 1:] - x[j - 1, ..., 1:])[both])
                item["p"] = float(q[j - 1, :, -1, 0].mean() - q[j, :, -1, 0].mean())
                pairs.append(item)
        if name == "factores":
            assert all(batch[2 * k]["bits"] == k for k in range(16))
            np.testing.assert_allclose(target, target[:2][np.arange(len(target)) % 2])
            for bit, title in enumerate(("giro", "reflejo", "sombra", "exposicion")):
                for i in range(len(batch)):
                    if batch[i]["bits"] & (1 << bit):
                        continue
                    j = i + 2 * (1 << bit)
                    if not (status[i] and status[j]):
                        continue
                    mask = visible[i] & visible[j]
                    obj = dict(effect=title, seed=seed)
                    for k, v in series.items():
                        obj[k] = pmean(np.abs(v[i] - v[j])[mask])
                    factorial.append(obj)

    def group(rr):
        if not rr:
            return None
        keys = [k for k in rr[0] if k not in ("key", "seed", "case", "law", "condition", "bits")]
        return dict(n=len(rr), **{k: pmean([v[k] for v in rr]) for k in keys})

    def concordance(items):
        if not items:
            return None

        def trend(key):
            values = np.asarray([v[key] for v in items])
            return dict(
                mean=float(values.mean()),
                greater=int((values > 0).sum()),
                ties=int((values == 0).sum()),
            )

        return dict(
            n=len(items),
            maxPreRGB=max(v["preRGB"] for v in items),
            maxPreQ=max(v["preQ"] for v in items),
            **{k: trend(k) for k in (*METHODS, "p", "truth")},
        )

    result = dict(
        total=len(rows),
        ok=len(record),
        all=group(record),
        slow=group([v for v in record if v["case"] == "lento"]),
        pairs=concordance(pairs),
        slowPairs=concordance([r for r in pairs if r["slow"]]),
    )
    for k in ("case", "condition", "law", "bits"):
        result[k] = {
            str(a): group([v for v in record if v[k] == a]) for a in sorted({r[k] for r in record})
        }
    if factorial:
        result["effects"] = {}
        for title in sorted({v["effect"] for v in factorial}):
            seq = [v for v in factorial if v["effect"] == title]
            result["effects"][title] = dict(
                pairs=len(seq), **{k: pmean([v[k] for v in seq]) for k in METHODS}
            )
    assert result["pairs"]["maxPreRGB"] < 0.002 and result["pairs"]["maxPreQ"] < 0.002
    save(ROOT / f"{name}-optica.json", result)
    save(ROOT / f"{name}-errores.json", record)
    print(name, result["ok"], result["slow"], result.get("effects", {}), flush=True)
    return result


if __name__ == "__main__":
    for k in sys.argv[1:]:
        evaluate(k)
