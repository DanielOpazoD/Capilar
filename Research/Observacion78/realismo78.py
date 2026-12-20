"""Auditoría exploratoria local. Exporta solo estadísticas y ninguna imagen."""

from pathlib import Path
import argparse
import json
import hashlib
import subprocess
from collections import Counter
import cv2 as cv
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "build"
WORK = ROOT / "r78" / "realismo"
DATA = ROOT / "r77"
cv.setNumThreads(1)
BANKS = {"ciega77": (3500001, 80), "replica77": (3510001, 100)}
SHOTS = ("examen", "replica")


def entries():
    for group, (start, n) in BANKS.items():
        for j, cam in enumerate(SHOTS):
            folder = DATA / group / cam
            for seed in range(start + 1000 * j, start + 1000 * j + n):
                m = json.loads((folder / f"{seed}.json").read_text())[0]
                assert m["seed"] == seed and m["T"] is not None
                yield group, cam, m, folder / "clips" / (m["key"] + ".mp4")


def geometry(cam, m):
    import banco74
    from banco64 import geometry
    from banco51 import transport
    from banco67 import material

    r, h, _, _ = next(banco74.series(cam, m["seed"]))
    assert (
        r["key"] == m["key"]
        and r["start"] == m["start"]
        and r["release"] == m["release"]
    )
    g = geometry(h, h.rest)
    if g is None:
        return None
    # Comprobar que la semilla corresponde al mismo dedo y atlas.
    pos, _ = material(h, r)
    geom = (pos + 0.5) * [48 / h.rest.shape[1], 80 / h.rest.shape[0]] - 0.5
    np.testing.assert_allclose(m["xy"], geom, atol=0.002)
    v = g["v"]
    diameter = g["d"]
    tip = g["top"]
    fold = g["location"]
    # Fracción proyectada del círculo central cubierta por la máscara del operador.
    yy, xx = np.indices(h.owner.shape)
    center = tip + 0.58 * diameter * v
    roi = (xx - center[0]) ** 2 + (yy - center[1]) ** 2 <= (0.22 * diameter) ** 2
    if roi.sum() < 10 or (h.owner[roi] == h.target).mean() < 0.98:
        return None
    covered = []
    for k in range(1 + int(np.ceil(30 * r["release"]))):
        q = k / (30 * r["release"])
        if q >= 1:
            covered.append(0.0)
            break
        occlusion = h.operator(q)[0]
        share = roi.ravel()[occlusion].sum() / roi.sum()
        covered.append(float(share))
        if share < 0.05:
            break
    return dict(
        tip=tip.tolist(),
        axis=v.tolist(),
        diameter=float(diameter),
        fold=float(fold),
        covered=covered,
        affines=[transport(r, k / 30).tolist() for k in range(15, 46, 3)],
        nativeShape=list(h.owner.shape),
    )


def prepare():
    import torch

    torch.set_num_threads(1)
    WORK.mkdir(exist_ok=True, parents=True)
    for i, (_, cam, m, path) in enumerate(entries()):
        target = WORK / (m["key"] + ".json")
        if not target.exists():
            record = geometry(cam, m)
            target.write_text(json.dumps(record, allow_nan=False))
        if not i % 20:
            print("geometría", i + 1, flush=True)


SECONDS = np.arange(15, 46, 3) / 30
ONSET = 54
CLEAR = 57
TIP = np.array([109.0, 103.0])  # en la vista vertical a 270 x 480
AXIS = np.array([0.24, 0.97]) / np.hypot(0.24, 0.97)
REAL_D = 100.0
FOLD = (94 + 60) / 132


def local_frames(path):
    cap = cv.VideoCapture(str(path))
    frames = []
    stamps = []
    try:
        while cap.isOpened():
            ok, im = cap.read()
            if not ok:
                break
            if im.shape[:2] != (1920, 1080):
                raise ValueError(
                    "Se requieren las coordenadas del clip vertical de referencia"
                )
            frames.append(im)
            stamps.append(cap.get(cv.CAP_PROP_POS_MSEC) / 1000)
    finally:
        cap.release()
    stamps = np.asarray(stamps)
    if (
        len(stamps) != 109
        or abs(stamps[ONSET] - 1.802) > 0.01
        or not np.all(np.diff(stamps) > 0)
    ):
        raise ValueError(
            "No coinciden las marcas temporales con la anotación de la toma"
        )
    choose = np.array([np.argmin(abs(stamps - stamps[ONSET] - t)) for t in SECONDS])
    if abs(stamps[choose] - stamps[ONSET] - SECONDS).max() > 0.021:
        raise ValueError("Faltan cuadros")
    # Desplazamiento del pulgar respecto a la falange del receptor (ventanas de 540 x 960).
    displacements = []

    def grey(i):
        return cv.cvtColor(
            cv.resize(frames[i], (540, 960), interpolation=cv.INTER_AREA),
            cv.COLOR_BGR2GRAY,
        )

    for i in range(35, 57):
        prev, im = grey(i - 1), grey(i)
        d = []
        for x, y in ((175, 305), (280, 550)):
            mask = np.zeros_like(prev)
            mask[y - 65 : y + 65, x - 90 : x + 90] = 255
            points = cv.goodFeaturesToTrack(prev, 40, 0.02, 7, mask=mask)
            new, ok, _ = cv.calcOpticalFlowPyrLK(prev, im, points, None)
            assert ok.sum() > 4
            d.append(np.median((new - points)[ok > 0], axis=0))
        displacements.append(np.linalg.norm(d[0] - d[1]))
    stamp = dict(
        onsetFrame=ONSET,
        visibleFrame=CLEAR,
        onset=float(stamps[ONSET]),
        visible=float(stamps[CLEAR]),
        post=float(stamps[-1] - stamps[ONSET]),
        clear=float(stamps[CLEAR] - stamps[ONSET]),
        relative_motion_px_540=dict(
            max_before=float(max(displacements[:-3])),
            at54=float(displacements[-3]),
            at55=float(displacements[-2]),
        ),
    )
    assert choose.tolist() == list(range(69, 100, 3))
    return [frames[i] for i in choose], stamp


def movies(path, start):
    cap = cv.VideoCapture(str(path))
    stack = []
    try:
        assert cap.isOpened() and abs(cap.get(cv.CAP_PROP_FPS) - 30) < 0.01
        lo = round(start * 30) + 15
        cap.set(cv.CAP_PROP_POS_FRAMES, lo)
        for j in range(31):
            ok, im = cap.read()
            if j % 3 == 0:
                assert ok and abs(cap.get(cv.CAP_PROP_POS_FRAMES) - lo - j - 1) < 0.05
                stack.append(im)
    finally:
        cap.release()
    return stack


def quality(values):
    return {
        k: float(v)
        for k, v in zip(
            ("min", "q10", "median", "q90", "max"),
            np.quantile(values, [0, 0.1, 0.5, 0.9, 1]),
        )
    }


def compare(reference, samples):
    return {
        k: dict(
            example=float(v),
            simulated=quality([s[k] for s in samples]),
            le=int(sum(s[k] <= v for s in samples)),
        )
        for k, v in reference.items()
    }


def parabolic(a, i):
    if i <= 0 or i == len(a) - 1:
        return 0.0
    num = 0.5 * (a[i + 1] - a[i - 1])
    den = 2.0 * a[i] - a[i - 1] - a[i + 1]
    return float(np.clip(num / den, -0.5, 0.5)) if den > 1e-8 else 0.0


def track(stack, tip, v, d):
    # Registro rígido idéntico tras referir los fotogramas a una misma escala.
    from bandas64 import band

    ref = None
    deltas = []
    scores = []
    for im in stack:
        field = band(im, tip, v, d, 64, 2.0, 2.0, -0.5)[..., 1]
        field = cv.GaussianBlur(field.astype("f"), (0, 0), 1.75)
        if ref is None:
            ref = field[24:104, 24:104].copy()
        c = cv.matchTemplate(field, ref, cv.TM_CCOEFF_NORMED)
        _, score, _, (x, y) = cv.minMaxLoc(c)
        scores.append(score)
        delta = np.array([x + parabolic(c[y, :], x), y + parabolic(c[:, x], y)]) - 24.0
        deltas.append(delta / 64)
    delta = np.asarray(deltas)
    delta -= delta[0].copy()
    return delta @ np.array([[v[1], -v[0]], v]), float(min(scores))


def native_poses(g):
    tip = np.array(g["tip"])
    vec = np.array(g["axis"])
    D = g["diameter"]
    out = []
    for A in np.array(g["affines"]):
        v = A[:, :2] @ vec
        scale = np.linalg.norm(v)
        out.append((A @ np.r_[tip, 1], v / scale, D * scale))
    return out


def metrics(frames, g=None, mark=FOLD, displace=0):
    from anatomia64 import find
    from bandas64 import band

    if g:
        poses = native_poses(g)
        tip, axis, d = poses[0]
        mark = g["fold"]
        assert list(frames[0].shape[:2]) == g["nativeShape"]
    else:
        tip = (TIP + 0.5) * 4 - 0.5
        axis = AXIS
        d = REAL_D * 4
    tip = tip + displace * d * axis
    deltas, match = track(frames, tip, axis, d)
    mov = np.linalg.norm(deltas, axis=1)
    sample = dict(
        native_px_per_d=d,
        screen_fraction=d / frames[0].shape[1],
        motion_max_d=float(mov.max()),
        min_alignment=match,
        fold_location_d=mark - displace,
    )
    if g:
        center = np.array([p + 0.58 * dd * vv for p, vv, dd in poses])
        residual = np.linalg.norm((center - center[:1]) / d - deltas, axis=1)
        sample["tracking_disagreement_d"] = float(np.median(residual))
    # Mismo registro estimado en dos dominios; no emplear la trayectoria sintética posterior.
    for resolution in [18, 32]:
        y, x = np.indices((round(2.5 * resolution), resolution))
        mask = ((x + 0.5) / resolution - 0.5) ** 2 + (
            (y + 0.5) / resolution - 0.58
        ) ** 2 <= 0.22**2
        colors = []
        textures = []
        creases = []
        clipped = []
        for im, delta in zip(frames, deltas, strict=True):
            # Filtrar antes de muestrear. Si D es menor, la interpolación no recupera detalle.
            factor = min(1.0, resolution / d)
            if factor < 1.0:
                frame = cv.resize(
                    im, None, fx=factor, fy=factor, interpolation=cv.INTER_AREA
                )
            else:
                frame = im
            strip = band(
                frame,
                (tip + d * delta + 0.5) * factor - 0.5,
                axis,
                d * factor,
                resolution,
            )
            selected = strip[mask]
            colors.append(selected.mean(axis=0)[::-1])
            clipped.append(float((selected[:, 2] >= 250).mean()))
            green = strip[..., 1].astype("f")
            hp = green - cv.GaussianBlur(green, (0, 0), 0.08 * resolution)
            textures.append(100 * np.std(hp[mask]) / max(30.0, green[mask].mean()))
            loc, contrast = find(strip, 0.84, 2.08)
            creases.append([loc, contrast])
        loc, contrast = np.asarray(creases).T
        red, green, blue = np.array(colors).T
        rg = np.log((red + 1) / (green + 1))
        low = dict(
            green=float(np.median(green)),
            rg=float(np.median(rg)),
            blue=float(np.median(blue)),
            red=float(np.median(red)),
            near_ceiling_r=float(np.median(clipped)),
            texture_pct=float(np.median(textures)),
            crease_contrast_pct=float(np.median(contrast)),
            crease_offset_d=float(np.median(abs(loc - (mark - displace)))),
            crease_matches=float(
                np.mean((abs(loc - (mark - displace)) <= 0.12) & (contrast >= 1.8))
            ),
            delta_green=float(green[-2:].mean() - green[:2].mean()),
            delta_rg=float(rg[-2:].mean() - rg[:2].mean()),
        )
        sample.update({f"d{resolution}_" + k: v for k, v in low.items()})
    return sample


def alternate(path, matrix):
    # Sensibilidad de la rama local a la conversión YCbCr -> RGB. Sin archivos intermedios.
    stream = subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-threads",
            "1",
            "-filter_threads",
            "1",
            "-i",
            str(path),
            "-an",
            "-vf",
            f"select='between(n,69,99)*not(mod(n-69,3))',scale=in_color_matrix={matrix}:in_range=tv:out_range=full",
            "-fps_mode",
            "passthrough",
            "-pix_fmt",
            "bgr24",
            "-f",
            "rawvideo",
            "-",
        ],
        stdout=subprocess.PIPE,
        check=True,
    ).stdout
    frames = np.frombuffer(stream, np.uint8).reshape(len(SECONDS), 1920, 1080, 3)
    record = metrics(frames)
    return {k: v for k, v in record.items() if k.startswith("d18_")}


def study(path):
    frames, stamp = local_frames(path)
    ref = metrics(frames)
    alt = [metrics(frames, displace=z) for z in [-0.05, 0.05]]
    sensitivity = {k: [a[k] for a in alt] for k in ref if k.startswith("d18_")}
    rows = []
    lost = 0
    releases = []
    visible = Counter()
    lengths = []
    for j, (group, cam, m, movie) in enumerate(entries()):
        releases.append(m["release"])
        lengths.append(m["pre"])
        visible[m["fingers"]] += 1
        g = json.loads((WORK / (m["key"] + ".json")).read_text())
        if g is None:
            lost += 1
            continue
        if hashlib.sha256(movie.read_bytes()).hexdigest() != m["sha"]:
            raise ValueError("MP4 distinto al generado")
        frames = movies(movie, m["start"])
        row = metrics(frames, g)
        row.update(clear=(len(g["covered"]) - 1) / 30, coverage_at_zero=g["covered"][0])
        rows.append((row, m))
        if j % 40 == 0:
            print("lectura", j + 1, flush=True)
    sims = [r for r, _ in rows]
    detail = {}
    for k, where in [
        ("sin_guante", lambda m: not m["glove"]),
        ("un_dedo", lambda m: m["fingers"] == 1),
        ("rapido", lambda m: m["T"] < 3),
    ]:
        block = [r for r, m in rows if where(m)]
        detail[k] = (
            dict(
                n=len(block),
                summary={
                    k: quality([r[k] for r in block])
                    for k in (
                        "clear",
                        "d18_green",
                        "d18_texture_pct",
                        "d18_delta_rg",
                        "d18_crease_contrast_pct",
                        "fold_location_d",
                        "motion_max_d",
                    )
                },
            )
            if block
            else {"n": 0}
        )
    result = dict(
        films=len(releases),
        excluded=lost,
        geometry=len(rows),
        nominal_release_s=quality(releases),
        synthetic_fingers=dict(sorted(visible.items())),
        pre_s=quality(lengths),
        matrix_sensitivity={k: alternate(path, k) for k in ("bt709", "bt601")},
        projected_coverage_at_release=quality([r["coverage_at_zero"] for r in sims]),
        discrepancy_d=quality([r["tracking_disagreement_d"] for r in sims]),
        annotation=stamp,
        metrics=compare(dict(ref, clear=stamp["clear"]), sims),
        subgroups=detail,
        projection_shift=sensitivity,
    )
    (HERE / "Realismo.json").write_text(
        json.dumps(result, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("video", type=Path)
    opt = cli.parse_args()
    prepare()
    study(opt.video)
