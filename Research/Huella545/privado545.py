"""Datos para el panel local, sin exportar fotogramas, medidas ni rutas privadas al control de versiones."""

from pathlib import Path
import json, sys, base64
import numpy as np
import cv2 as cv
from malla545 import C25, OFF, W, H
from sensor534 import read
from extraer545 import WORK
from huella545 import support
from gradiente545 import BANDS


def raw_channels(a, video):
    x = a["x"]
    meta = json.loads(str(a["stats"]))
    r = meta["radius"] * W
    t0 = meta["release"]
    frames, small, t = video
    ids = np.flatnonzero(x[:, 140] >= 0.5999)
    sz = np.array([frames[0].shape[1] / W, frames[0].shape[0] / H], "f")
    times = x[ids, 140]
    pos = a["pos"][ids]
    crop = []
    pictures = []
    for dt, points in zip(times, pos):
        im = frames[np.argmin(abs(t - t0 - dt))]
        xy = ((points[:, None] + OFF * r + 0.5) * sz - 0.5).astype("f")
        v = cv.remap(im, xy, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)
        inside = (
            (xy[:, :, 0] > 0)
            & (xy[:, :, 0] < im.shape[1] - 1)
            & (xy[:, :, 1] > 0)
            & (xy[:, :, 1] < im.shape[0] - 1)
        )
        crop.append(np.concatenate([v, inside[:, :, None]], 2))
        pictures.append(
            base64.b64encode(
                cv.imencode(
                    ".jpg",
                    cv.resize(im, (432, 768), interpolation=cv.INTER_AREA),
                    [cv.IMWRITE_JPEG_QUALITY, 85],
                )[1]
            ).decode()
        )
    q = np.array(crop)

    def stable(ch):
        v = q[:, :, :, ch]
        return ((v.max(-1) < 250) & (v.min(-1) > 9) & (q[:, :, :, 3] > 0)).mean(2).min(
            0
        ) >= 0.35

    ok = stable([0, 1, 2])
    bg = stable([0, 1])
    assert np.array_equal(ok, a["raw"][ids, :, 3].min(0) >= 0.35)
    hue = support("huella", a["p"]) > 0
    c = np.isin(np.arange(169), C25)
    ref = x[ids, 75:99].reshape(len(ids), 8, 3)

    def ratio(rgb):
        return np.log(rgb[:, :, 0].clip(8) / rgb[:, :, 1].clip(8))

    u = ratio(q[:, :, :, :3].astype("f").mean(2)) - np.median(ratio(ref), 1)[:, None]
    delta = 100 * (u - u[:3].mean(0))
    refOK = ((ref[:, :, :2].min(2) > 9) & (ref[:, :, :2].max(2) < 250)).all(0)
    print("falange GB", refOK.sum())
    series = {}
    subsets = {
        "C25": c,
        "A169": np.ones(169, bool),
        "huella": hue,
        "núcleo": hue & (BANDS == 0),
        "intermedia": hue & (BANDS == 1),
        "borde": hue & (BANDS == 2),
    }
    for k, g in subsets.items():
        use = g & bg
        line = np.median(delta[:, use], 1) if use.any() else np.zeros(len(ids))
        print(
            k,
            int(g.sum()),
            "RGB",
            int((g & ok).sum()),
            "BG",
            int(use.sum()),
            "final",
            round(float(line[-3:].mean()), 2),
            "range",
            round(float(line.min()), 2),
            round(float(line.max()), 2),
        )
        series[k] = dict(
            n=int(g.sum()),
            rgb=int((g & ok).sum()),
            gb=int(use.sum()),
            line=line.round(3).tolist(),
        )
    press = frames[np.argmin(abs(t - t0 + 0.17))]
    pre = base64.b64encode(
        cv.imencode(
            ".jpg",
            cv.resize(press, (432, 768), interpolation=cv.INTER_AREA),
            [cv.IMWRITE_JPEG_QUALITY, 85],
        )[1]
    ).decode()
    return dict(
        press=pre,
        frames=pictures,
        times=times.round(4).tolist(),
        xy=((pos + 0.5) * 4).round(2).tolist(),
        ok=ok.tolist(),
        gb=bg.tolist(),
        c=c.tolist(),
        h=hue.tolist(),
        bands=BANDS.tolist(),
        series=series,
        redLost=meta["saturated"],
        r=r * 4,
    )


if __name__ == "__main__":
    with np.load(WORK / "private-prior.npz") as a:
        data = raw_channels(a, read(Path(sys.argv[1])))
    with np.load(WORK / "private-auto.npz") as f:
        data["auto"] = json.loads(str(f["stats"]))["center"]
    (WORK / "private.json").write_text(json.dumps(data, allow_nan=False))
