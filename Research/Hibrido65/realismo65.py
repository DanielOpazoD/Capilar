"""Evaluador local fuera de la pérdida de entrenamiento. No usa etiquetas de T90."""

import subprocess
import sys

import cv2 as cv
import numpy as np
from anatomia64 import REF, detect
from bandas64 import ROOT as OLD
from bandas64 import resample, save
from procedencia64 import features
from scipy.stats import wasserstein_distance
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from datos65 import ROOT
from piel65 import ARMS


def codec(patches):
    """Canal idéntico en RAM. Un fotograma I por entrada para no mezclar personas."""
    crop = np.array([resample(f, 48) for f in patches])
    a = np.pad(crop, ((0, 0), (20, 20), (21, 21), (0, 0)), mode="reflect")
    base = ["ffmpeg", "-v", "error", "-nostdin", "-threads", "1"]
    encode = base + [
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-s",
        "90x160",
        "-r",
        "24",
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "23",
        "-pix_fmt",
        "yuv420p",
        "-g",
        "1",
        "-tune",
        "zerolatency",
        "-threads",
        "1",
        "-f",
        "h264",
        "-",
    ]
    decode = base + ["-f", "h264", "-i", "-", "-pix_fmt", "bgr24", "-f", "rawvideo", "-"]
    stream = subprocess.run(encode, input=a.tobytes(), stdout=subprocess.PIPE, check=True).stdout
    decoded = subprocess.run(decode, input=stream, stdout=subprocess.PIPE, check=True).stdout
    z = np.frombuffer(decoded, "u1").reshape(a.shape)[:, 20:140, 21:69]
    return z.copy()


def profile(im, family):
    if family == "gradientes":
        return features(im, "pulpejo", False)
    # Orientación y patrones ordinales locales. Sin color global ni fondo.
    x = resample(im, 32)[13:28, 8:24, 1].astype("f")
    v = []
    for s in (0.5, 1.2):
        a = cv.GaussianBlur(x, (0, 0), s)
        dx = cv.Sobel(a, cv.CV_32F, 1, 0)[1:-1, 1:-1]
        dy = cv.Sobel(a, cv.CV_32F, 0, 1)[1:-1, 1:-1]
        mag = np.hypot(dx, dy)
        hist = np.histogram(np.arctan2(dy, dx) % np.pi, bins=8, range=(0, np.pi), weights=mag)[0]
        v.extend(hist / (hist.sum() + 1.0e-5))
        adjacent = [
            np.roll(a, (i, j), (0, 1))[1:-1, 1:-1]
            for i, j in [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
        ]
        bits = np.stack(adjacent) > a[1:-1, 1:-1]
        for stat in (bits.sum(0), (bits != np.roll(bits, 1, axis=0)).sum(0)):
            v.extend(np.bincount(stat.ravel(), minlength=9) / stat.size)
    return np.array(v)


def compare(a, b, family):
    assert len(a) == len(b) == 40
    feats = np.array([profile(x, family) for x in [*a, *b]])
    y = np.repeat([1, 0], 40)
    # Una persona y una mano simulada por índice, asignación previa a cualquier ajuste.
    pairs = np.random.default_rng(650221).permutation(40)
    pred = np.zeros(80)
    scores = []
    for group in np.array_split(pairs, 5):
        test = np.isin(np.arange(80) % 40, group)
        if family == "gradientes":
            model = make_pipeline(
                StandardScaler(), LogisticRegression(alpha=1 / 0.3, class_weight="balanced")
            )
        else:
            model = ExtraTreesClassifier(
                n_estimators=180, min_samples_leaf=3, random_state=6501, n_jobs=1
            )
        model.fit(feats[~test], y[~test])
        pred[test] = model.predict_proba(feats[test])[:, 1]
        scores.append(roc_auc_score(y[test], pred[test]))
    hit = (pred >= 0.5) == y
    return dict(
        correct=int(hit.sum()),
        real=int(hit[:40].sum()),
        generated=int(hit[40:].sum()),
        auc=float(np.mean(scores)),
        perFold=scores,
    ), hit


def audit(name):
    z = dict(np.load(ROOT / f"{name}-still.npz", allow_pickle=False))
    stacks = [set(z["seed"][z["mode"] == i].tolist()) for i in range(4)]
    eligible = sorted(set.intersection(*stacks))
    assert len(eligible) >= 40
    order = np.random.default_rng(650029).permutation(eligible)[:40]

    def ids(i, order):
        return [int(np.flatnonzero((z["mode"] == i) & (z["seed"] == s))[0]) for s in order]

    subset = {k: ids(i, order) for i, k in enumerate(ARMS)}
    photo = np.load(OLD / "fotos.npz")["frames"][30:]
    assert len(photo) == 40
    # Aislar el efecto del canal usando exactamente las mismas fotos.
    channel = codec(photo)
    result = dict(eligible=len(eligible), sample=order.tolist(), render={}, probe={}, channel={})
    caps = np.load(ROOT / "contornos.npy")[30:, 0]
    for family in ("gradientes", "orientacion"):
        result["channel"][family] = compare(photo, channel, family)[0]
    for n, k in enumerate(("fotos", *ARMS)):
        idx = ids(n - 1, eligible) if n else []
        loc = z["location"][idx] if n else REF
        still = z["patch"][idx] if n else photo
        w = z["caplen"][idx] if n else caps
        out = dict(
            n=len(w), median=float(np.median(w)), distance=float(wasserstein_distance(caps, w))
        )
        out["locationGap"] = float(wasserstein_distance(REF[np.isfinite(REF)], loc[np.isfinite(loc)]))
        for d in (18, 32, 48):
            out[str(d)] = detect([resample(a, d) for a in still], loc)
        if n:
            out["90x160"] = detect(z["low"][idx], loc)
        result["render"][k] = out
    for stage in ("previo", "igualado", "mp4"):
        data = {k: z["patch" if stage == "mp4" else "raw"][subset[k]] for k in ARMS}
        reference = photo
        if stage == "igualado":
            data = {k: codec(x) for k, x in data.items()}
            reference = channel
        stats = {}
        for family in ("gradientes", "orientacion"):
            values = {}
            for k in ARMS:
                rec, hit = compare(reference, data[k], family)
                if k == "base64":
                    base = hit
                delta = (hit.astype(float) - base).reshape(2, 40)
                rng = np.random.default_rng(6554)
                # Bootstrap de predicciones fijas, por persona y semilla en sus respectivas clases.
                changes = np.stack([rng.choice(a, (4000, 40)) for a in delta]).mean((0, 2))
                rec.update(
                    delta=float(delta.mean()), limits=np.quantile(changes, [0.025, 0.975]).tolist()
                )
                values[k] = rec
            stats[family] = values
            print(stage, family, [(k, r["correct"], round(r["auc"], 3)) for k, r in values.items()])
        result["probe"][stage] = stats
    save(ROOT / f"{name}-realismo.json", result)


if __name__ == "__main__":
    audit(sys.argv[1])
