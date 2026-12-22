"""Comparaciones de contraste. Nunca calcula un T90 a partir de estos datos."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
LABELS = ["centro", "anillo", "centroAnillo", "centroCerca", "centroLejos",
          "anilloLejos", "cercaLejos"]
COMPARISONS = {
    "conversion": ("original", "base0"),
    "desplazamientoRGB": ("original", "offset"),
    "soloDesplazamiento": ("base0", "fixed0"),
    "sinMovimientoAgregado12": ("base0", "base12"),
    "sinMovimientoAgregado2": ("base0", "base2"),
    "efectoCompleto12": ("original", "base12"),
    "efectoCompleto2": ("original", "base2"),
    "desplazado12": ("fixed0", "fixed12"),
    "desplazado2": ("fixed0", "fixed2"),
    "siguiendo12": ("oracle0", "oracle12"),
    "siguiendo2": ("oracle0", "oracle2"),
    "efectoConjunto12": ("base0", "fixed12"),
    "efectoConjunto2": ("base0", "fixed2"),
}


def require(test, what):
    if not test:
        raise ValueError(what)


def contrasts(g):
    g = np.asarray(g, float)
    require(g.shape[-1] == 7 and np.all((g > 0) & (g <= 255) | np.isnan(g)), "Verde")
    c, a, p, q = g[..., 0], np.median(g[..., 1:5], axis=-1), g[..., 5], g[..., 6]
    return 2.2*np.log(np.stack((c, a, c/a, c/p, c/q, a/q, p/q), axis=-1))


def pairs(t):
    """Inicio más próximo a 250 ms con 25 ms de tolerancia, nunca salta huecos."""
    t = np.rint(t*1_000_000).astype(np.int64)
    dt = np.diff(t)
    require(np.all(dt > 0), "Reloj no monótono")
    out = []
    for k in range(1, len(t)):
        start = np.searchsorted(t, t[k]-275000)
        stop = np.searchsorted(t, t[k]-225000, side="right")
        if stop <= start:
            continue
        j = start + int(np.argmin(abs(t[k]-t[start:stop]-250000)))
        if np.all(dt[j:k] <= 50000):
            out.append((j, k))
    return out


def change(x, links):
    if not links:
        return np.empty((0, len(LABELS)))
    return np.array([np.where(np.isfinite(x[j:k+1]).all(axis=0), x[k]-x[j], np.nan)
                     for j, k in links])


def numeric(x):
    return round(float(x), 8)


def score(direct, decoded):
    rows = []
    for a, b in zip(direct, decoded):
        mask = np.isfinite(a) & np.isfinite(b)
        if mask.any():
            rows.append((a[mask], b[mask]))
    if not rows:
        return {"n": 0}
    a, b = [np.concatenate(v) for v in zip(*rows)]
    error = np.abs(a-b)
    meaningful = np.abs(a) >= .010
    attenuation = np.abs(a)-np.sign(a)*b
    return dict(n=len(a), files=len(rows), mae=numeric(error.mean()),
                medianFileMAE=numeric(np.median([abs(u-v).mean() for u,v in rows])),
                p90=numeric(np.quantile(error, .90)),
                magnitude=numeric(abs(a).mean()),
                informative=int(meaningful.sum()),
                losses=int((meaningful & (attenuation >= .25*abs(a))).sum()),
                reversals=int((meaningful & (a*b < 0)).sum()),
                thresholdOnlyDecoded=int((~meaningful & (abs(b) >= .010)).sum()))


def compare(left, right):
    return {name: score([x[:, i] for x in left], [x[:, i] for x in right])
            for i, name in enumerate(LABELS)}


def evaluate(data, encoded_frames=None):
    n, frames = data["pts"].shape
    out = dict(files=n, frames=n*frames,
               nominalRateMbps=np.round(np.mean(8*data["bytes"]*30/(encoded_frames or frames)/1e6, axis=0), 3).tolist())
    common = np.isfinite(data["oracle0"])
    require(common.any() and np.array_equal(data["base0"][common], data["oracle0"][common]),
            "Fallo de control de traslación")
    links = [pairs(t) for t in data["pts"]]
    out["windows"] = sum(map(len, links))
    signals = {name: [change(contrasts(g), ls) for g,ls in zip(data[name], links)]
               for name in {key for v in COMPARISONS.values() for key in v}}
    out["results"] = {name: compare(signals[a],signals[b]) for name,(a,b) in COMPARISONS.items()}
    for rate in (12,2):
        # Mismo conjunto de ventanas válidas. Comparador común sin traslación introducida.
        out[f"paired{rate}"] = {}
        for i, label in enumerate(LABELS):
            by_file = []
            for ref, fix, follow in zip(signals["base0"], signals[f"fixed{rate}"], signals[f"oracle{rate}"]):
                a, b, c = ref[:, i], fix[:, i], follow[:, i]
                ok = np.isfinite(a+b+c)
                if ok.any():
                    by_file.append((abs(a[ok]-b[ok]).mean(), abs(a[ok]-c[ok]).mean()))
            if by_file:
                x, y = np.array(by_file).T
                out[f"paired{rate}"][label] = dict(files=len(x), better=int((x>y).sum()),
                    fixed=numeric(x.mean()), followed=numeric(y.mean()))
    return out


def tracked(data):
    n, frames = data["pts"].shape
    values = contrasts(data["signals"])
    require(values.shape == (n, frames, 4, 7), "Geometría del seguimiento")
    error = data["pixelError"]
    ok = np.isfinite(error)
    require(ok.shape == (n,frames) and np.all(error[ok] >= 0), "Desplazamiento")
    out = dict(frames=int(error.size), admitted=int(ok.sum()),
               medianPixels=numeric(np.median(error[ok])) if ok.any() else None,
               p90Pixels=numeric(np.quantile(error[ok],.9)) if ok.any() else None)
    links = [pairs(t) for t in data["pts"]]
    signals = [[change(v[:,j],l) for v,l in zip(values,links)] for j in range(4)]
    out["windows"] = sum(map(len, links))
    for k,name in enumerate(LABELS):
        byfile=[]
        for rows in zip(*signals):
            common=np.isfinite(np.stack(rows)[:,:,k]).all(axis=0)
            if common.any():
                a,b,c,d=[r[common,k] for r in rows]
                byfile.append((len(a), abs(a-b).mean(), abs(c-d).mean(),
                               abs(a).mean(),abs(c).mean()))
        if byfile:
            counts,fixed,adaptive,original,adjusted=np.array(byfile).T
            out[name]=dict(valid=int(counts.sum()), files=len(counts), better=int((fixed>adaptive).sum()),
                           fixed=numeric(fixed.mean()), adaptive=numeric(adaptive.mean()),
                           originalMagnitude=numeric(original.mean()), adjustedMagnitude=numeric(adjusted.mean()))
        else:
            out[name]=dict(valid=0)
    return out


def audit(path):
    with np.load(path, allow_pickle=False) as data:
        require(data["pts"].shape == (18,60), "Tamaño")
        require(data["bytes"].shape == (18,4) and np.all(data["bytes"]>0), "Tamaño NUT")
        require(set(data.files) == {"bytes", "pts", "offset"} | {k for c in COMPARISONS.values() for k in c},
                "Claves inesperadas")
        for field in set(data.files) - {"bytes", "pts"}:
            require(data[field].shape == (18,60,7), "Regiones")
        out = evaluate(data)
    other = path.with_name("Seguimiento.npz")
    with np.load(other, allow_pickle=False) as tr, np.load(path,allow_pickle=False) as codec:
        require(set(tr.files) == {"pts","signals","pixelError"}, "Claves de flujo")
        require(np.array_equal(tr["pts"], codec["pts"]), "Tiempo no compartido")
        require(np.array_equal(tr["signals"][:,:,0], codec["original"], equal_nan=True),
                "Diferencia en señales de origen")
        require(np.array_equal(tr["signals"][:,:,1], codec["offset"], equal_nan=True),
                "Diferencia en señales desplazadas")
        out["tracking"] = tracked(tr)
    out["sha256"] = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [path,other]}
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ensayo", type=Path)
    args = p.parse_args()
    report = audit(args.ensayo or HERE / "Pruebas.npz")
    if args.ensayo:
        print(json.dumps(report, sort_keys=True, indent=2))
    else:
        require(json.loads((HERE / "Resultados.json").read_bytes()) == report, "Resumen diferente")
        print("Verificados",report["files"], "videos,", report["frames"], "cuadros originales,",
              report["windows"], "ventanas y cuatro recodificaciones por archivo")
        print(json.dumps(report["paired12"], indent=2))
        print(json.dumps(report["tracking"], indent=2))
