"""Separar la calibración de la comprobación. No se usa el otro vídeo al inferir."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np
import torch

from banco671 import WORK, jobs
from red669 import Clock, maps

HERE = Path(__file__).resolve().parent
MODELS = ("668", "669", "conjunto")


def weights(folder):
    nets = []
    for i in range(4):
        net = Clock(bool(i % 2)).eval()
        with np.load(folder / f"color{i}.npz", allow_pickle=False) as data:
            net.load_state_dict(
                {key: torch.from_numpy(data[key]) for key in data.files}
            )
        nets.append(net.to("mps" if torch.backends.mps.is_available() else "cpu"))
    return nets


def point(p):
    # Mediana condicional del tiempo y masa local incondicional. No se
    # redistribuye hacia antes de 8 s la masa de los intervalos posteriores.
    mass = p[:, :80].astype(np.float64)
    total = mass.sum(1)
    bins = (mass.cumsum(1) < total[:, None] * 0.5).sum(1)
    local = np.abs(np.arange(80)[None] - bins[:, None]) < 5
    return (bins + 1) / 10, (mass * local).sum(1)


@torch.inference_mode()
def infer(nets, z, q, pos):
    x = maps(*(torch.as_tensor(v) for v in (z, q, pos)))
    x = x.to(next(nets[0].parameters()).device)
    raw = [net(x) for net in nets]
    density = np.stack([v[0].softmax(1).cpu().numpy() for v in raw])
    if not np.isfinite(density).all():
        raise ValueError("Salida no finita")
    source = np.mean([raw[i][1].cpu().numpy()[:, :, 0] for i in (1, 3)], axis=0)
    a, b = density[::2].mean(0), density[1::2].mean(0)
    points = [point(p) for p in (a, b, (a + b) * 0.5)]
    return source, np.array(points).transpose(2, 0, 1)


def observe(split, nets):
    chunks = []
    for name, _, path in jobs(split):
        with np.load(path, allow_pickle=False) as d:
            z, q, pos, t, y, k, old, fam = [
                d[key] for key in ("z", "q", "pos", "t", "y", "k", "old", "family")
            ]
        source, pred = infer(nets, z, q, pos)
        if name == "copia":
            for values in (z, q, pos, pred, old):
                np.testing.assert_allclose(
                    values[::2], values[1::2], rtol=0, atol=2e-6, equal_nan=True
                )
        plain = z[:, 20:, :13, 0].mean(2)
        ring = plain - z[:, 20:, 13:, 0].mean(2)
        err = np.stack([np.abs(x - y).mean(1) for x in (plain, ring, source)], axis=1)
        chunks.append((np.repeat(name, len(t)), fam, k, t, old, pred, err))
    data = tuple(np.concatenate(x) for x in zip(*chunks))
    np.savez(
        WORK / f"{split}671.npz",
        **dict(
            zip(
                ("bank", "family", "kind", "truth", "baseline", "proposal", "color"),
                data,
            )
        ),
    )
    return data


def good(t, estimate):
    return (t <= 8) & (abs(t - estimate) < 0.5)


def calibrate(data):
    _, _, _, truth, old, pred, _ = data
    cuts = {}
    for i, model in enumerate(MODELS):
        point, score = pred[:, i].T
        # Daño nuevo si se da una cifra incorrecta en un caso sin cifra
        # anterior o si se empeora una medición antes acertada.
        bad = (~good(truth, point)) & (np.isnan(old) | good(truth, old))
        floor = float(score[bad].max(initial=0))
        new = (score > floor) & np.isnan(old)
        assert good(truth[new], point[new]).all()
        cuts[model] = {
            "corte": floor,
            "ganancia": int(new.sum()),
            "error": float(abs(point[new] - truth[new]).mean()) if new.any() else None,
        }
    win = max(MODELS, key=lambda m: (cuts[m]["ganancia"], -(cuts[m]["error"] or 0)))
    return {"candidatos": cuts, "elegido": win if cuts[win]["ganancia"] else "663C"}


def scores(t, old, pred, f):
    ok = t <= 8
    controls = np.isinf(t)
    late = np.isfinite(t) & ~ok
    measured = np.isfinite(pred)
    hit = good(t, pred)
    previous = good(t, old)
    extra = np.isnan(old) & measured
    lost = np.isfinite(old) & ~measured
    err = abs(t[ok & measured] - pred[ok & measured])
    slow = ok & (t >= 6)
    last = slow & (t >= 7.5)
    first = np.setdiff1d(np.unique(f[hit]), np.unique(f[previous]))
    return {
        "familias": np.unique(f).size,
        "llegadas": ok.sum(),
        "cifras": (ok & measured).sum(),
        "cobertura": float(measured[ok].mean()),
        "aciertos": hit.sum(),
        "mae": float(err.mean()) if len(err) else None,
        "errores": (err >= 0.5).sum(),
        "lentas": slow.sum(),
        "cifrasLentas": (slow & measured).sum(),
        "aciertosLentos": (slow & hit).sum(),
        "desde75": last.sum(),
        "aciertosDesde75": (last & hit).sum(),
        "controles": controls.sum(),
        "fp": (controls & measured).sum(),
        "fpNuevos": (controls & extra).sum(),
        "fpEliminados": (controls & lost).sum(),
        "tardias": late.sum(),
        "anticipadas": (late & measured).sum(),
        "anticipadasNuevas": (late & extra).sum(),
        "ganados": (hit & ~previous).sum(),
        "perdidos": (previous & ~hit).sum(),
        "primerAciertoFamiliar": len(first),
    }


def variants(old, pred, plan):
    yield "663C", old
    for i, model in enumerate(MODELS):
        p, c = pred[:, i].T
        for tag, cut in [
            ("fijo", 0.90),
            ("estricto", plan["candidatos"][model]["corte"]),
        ]:
            new = np.where(c > cut, p, np.nan)
            yield model + "-" + tag, new
            yield model + "-" + tag + "-rescate", np.where(np.isfinite(old), old, new)


def table(path, rows):
    with path.open("w", newline="") as out:
        w = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def report(split, data, plan):
    bank, f, k, t, old, pred, color = data
    results = []
    causes = []
    optics = []
    uncertainty = []
    for name in ["sinCopias", *np.unique(bank)]:
        mask = bank != "copia" if name == "sinCopias" else bank == name
        fam, kind, truth, base, proposals, err = [
            x[mask] for x in (f, k, t, old, pred, color)
        ]
        for typ in ["todas", *np.unique(kind)]:
            a = err if typ == "todas" else err[kind == typ]
            optics.append(
                {
                    "banco": name,
                    "causa": typ,
                    "n": len(a),
                    "directa": a[:, 0].mean(),
                    "anillo": a[:, 1].mean(),
                    "red": a[:, 2].mean(),
                }
            )
        for model, value in variants(base, proposals, plan):
            results.append(
                dict(banco=name, modelo=model, **scores(truth, base, value, fam))
            )
            if name == "sinCopias":
                for typ in np.unique(kind):
                    sel = kind == typ
                    causes.append(
                        {
                            "modelo": model,
                            "causa": typ,
                            "n": sel.sum(),
                            "cifras": (sel & np.isfinite(value)).sum(),
                            "nuevas": (sel & np.isnan(base) & np.isfinite(value)).sum(),
                            "retiradas": (
                                sel & np.isfinite(base) & np.isnan(value)
                            ).sum(),
                        }
                    )
            if name != "sinCopias" and "estricto-rescate" in model:
                # Bootstrap por familia y mecanismo sin asumir independencia
                # de las exposiciones. Diferencia de aciertos en puntos porcentuales.
                _, inv = np.unique(fam, return_inverse=True)
                den = np.bincount(inv, weights=(truth <= 8).astype(float))
                gain = np.bincount(
                    inv, weights=good(truth, value).astype(float) - good(truth, base)
                )
                ids = np.random.default_rng(671).integers(
                    len(den), size=(2000, len(den))
                )
                q = np.quantile(
                    100 * gain[ids].sum(1) / den[ids].sum(1), [0.025, 0.975]
                )
                uncertainty.append(
                    {
                        "banco": name,
                        "modelo": model,
                        "diferencia": 100 * gain.sum() / den.sum(),
                        "p025": q[0],
                        "p975": q[1],
                    }
                )
    for label, rows in [
        ("Balance", results),
        ("Causas", causes),
        ("Color", optics),
        ("Cambio", uncertainty),
    ]:
        table(WORK / f"{label}671-{split}.csv", rows)
    return results


def decide(results, plan):
    if plan["elegido"] == "663C":
        return {"mantener": "663C", "motivos": ["Sin rescates de calibración"]}
    chosen = plan["elegido"] + "-estricto-rescate"
    why = []
    for name in sorted({r["banco"] for r in results}):
        rows = {r["modelo"]: r for r in results if r["banco"] == name}
        a, b = rows["663C"], rows[chosen]
        if b["fpNuevos"] or b["anticipadasNuevas"]:
            why.append(name + " con falsas alarmas o anticipaciones nuevas")
        if name == "sinCopias":
            if (
                b["aciertos"] <= a["aciertos"]
                or b["aciertosLentos"] <= a["aciertosLentos"]
            ):
                why.append("Sin ganancia general o lenta")
            if b["errores"] * a["cifras"] > a["errores"] * b["cifras"]:
                why.append("Aumenta la proporción de errores")
        if name == "copia" and b["cifras"] > a["cifras"]:
            why.append("Hay rescates de copias")
    return {
        "candidato": chosen,
        "mantener": "663C" if why else "revisión individual antes de integrar",
        "motivos": why,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("split", choices=("cal", "test"))
    ap.add_argument("--pesos", type=Path, default=HERE / "nube/pesos")
    args = ap.parse_args()
    torch.set_num_threads(4)
    path = WORK / "Cortes671.json"
    if args.split == "test":
        plan = json.loads(path.read_text())
    data = observe(args.split, weights(args.pesos))
    if args.split == "cal":
        plan = calibrate(data)
        path.write_text(json.dumps(plan, indent=2) + "\n")
    results = report(args.split, data, plan)
    if args.split == "test":
        decision = decide(results, plan)
        (WORK / "Decision671.json").write_text(
            json.dumps(decision, indent=2, ensure_ascii=False) + "\n"
        )
        print(decision)
    print(plan)


if __name__ == "__main__":
    main()
