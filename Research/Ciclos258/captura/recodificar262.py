"""Solo videos locales de desarrollo o un video autorizado, sin crear otra película."""
import argparse
import json
import subprocess as sp
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2 as cv
import numpy as np

cv.setNumThreads(1)
BASE = ["ffmpeg", "-nostdin", "-v", "error", "-threads", "1", "-filter_threads", "1"]
UV = np.array([[0, 0], [-.14, -.14], [.14, -.14], [-.14, .14], [.14, .14],
               [0, .5], [0, .9]], float)


def run(cmd, data):
    # En macOS communicate() puede fraccionar cada imagen en escrituras de
    # 512 bytes. Usar un productor y un consumidor evita ese coste y el bloqueo
    # mutuo cuando tanto la entrada como la salida son grandes.
    with sp.Popen(cmd, stdin=sp.PIPE, stdout=sp.PIPE) as proc:
        with ThreadPoolExecutor(max_workers=1) as pool:
            out = pool.submit(proc.stdout.read)
            with proc.stdin:
                proc.stdin.write(data)
            result = out.result()
        if proc.wait():
            raise sp.CalledProcessError(proc.returncode, cmd)
        return result


def transcode(planes, mbps):
    n, rows, w = planes.shape
    h = rows * 2 // 3
    movie = run(BASE + ["-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{w}x{h}",
                        "-r", "30", "-i", "-", "-c:v", "h264_videotoolbox", "-realtime", "1",
                        "-b:v", f"{mbps}M", "-bf", "0", "-g", "60", "-f", "nut", "-"],
                memoryview(planes).cast("B"))
    meta = json.loads(run(["ffprobe", "-v", "error", "-threads", "1", "-show_frames",
                          "-of", "json", "-show_entries", "frame=pts_time", "-"], movie))
    pts = np.array([float(f["pts_time"]) for f in meta["frames"]])
    if len(pts) != n or np.max(abs(pts - np.arange(n)/30)) > 0.0001:
        raise ValueError("El códec perdió o desplazó cuadros.")
    restored = run(BASE + ["-i", "-", "-fps_mode", "passthrough", "-f", "rawvideo",
                           "-pix_fmt", "yuv420p", "-"], movie)
    return np.frombuffer(restored, "u1").reshape(planes.shape), len(movie)


def sample(image, center, axis):
    # axis es un diámetro de trabajo. Se mantienen las proporciones de Señales 256.
    xy = np.rint(center + UV @ np.array([[axis[1], -axis[0]], axis])).astype(int)
    radius = int(.045*np.linalg.norm(axis))
    values = []
    for x, y in xy:
        patch = image[y-radius:y+radius+1, x-radius:x+radius+1, 1]
        if radius < 2:
            raise ValueError("Región demasiado pequeña.")
        if x<radius or y<radius or patch.size != (2*radius+1)**2:
            values.append(np.nan)
            continue
        values.append(np.nan if 20*((patch <= 1) | (patch >= 254)).sum() >= patch.size
                      else patch.mean())
    return np.array(values)


def from_video(path, public=True):
    stream = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    if not stream.isOpened():
        raise ValueError("No se puede leer la fuente.")
    try:
        if not 29 < stream.get(cv.CAP_PROP_FPS) < 31:
            raise ValueError("El banco requiere 30 fps nominales.")
        if public:
            stream.set(cv.CAP_PROP_POS_FRAMES, int(.35*stream.get(cv.CAP_PROP_FRAME_COUNT)))
        if not public and (not 1 <= stream.get(cv.CAP_PROP_FRAME_COUNT) <= 150 or
                           sorted([stream.get(cv.CAP_PROP_FRAME_WIDTH),
                                   stream.get(cv.CAP_PROP_FRAME_HEIGHT)]) != [1080,1920]):
            raise ValueError("La prueba individual requiere un clip 1080p de hasta 150 cuadros.")
        for _ in range(60 if public else 150):
            ok, image = stream.read()
            if not ok:
                if public:
                    raise ValueError("Video incompleto.")
                break
            yield stream.get(cv.CAP_PROP_POS_MSEC)/1e3, image
    finally:
        stream.release()


def geometry(image, mark):
    h, w = image.shape[:2]
    scale = min(450/w, 410/h)
    x, y, u, v, d = mark
    vec = np.array([u-x, v-y], float)
    return (np.array([x, y])+.5)/scale-.5, d/scale*vec/np.linalg.norm(vec)


def perturbation(i, diameter):
    # Traslación entera par, para preservar la fase de la cuadrícula de croma.
    step = np.sin([.41*i, .27*i])
    return np.rint(.05*diameter*step).astype(int)*2


def measure(path, mark=None, geo=None):
    if geo is not None:
        center, axis = np.asarray(geo["center"]), np.asarray(geo["axis"])*3.7
    rows, pts, shifts, planes = [], [], [], []
    for i, (t, frame) in enumerate(from_video(path, mark is not None)):
        if not i and mark is not None:
            center, axis = geometry(frame, mark)
        pts.append(t)
        delta = perturbation(i, np.linalg.norm(axis))
        shifts.append(delta)
        rows.append([sample(frame, center, axis), sample(frame, center-delta, axis)])
        planes.append(cv.cvtColor(frame, cv.COLOR_BGR2YUV_I420))
    raw = np.stack(planes)
    del planes
    pts = np.asarray(pts)
    if np.any(np.diff(pts) <= 0):
        raise ValueError("Reloj de origen no monótono.")
    pts -= pts[0]
    # Las dos entradas de referencia difieren solo en si la zona se mueve sobre el video original.
    out = {"original":np.array(rows)[:, 0], "offset":np.array(rows)[:, 1], "pts":pts}
    counts = []
    for moved in (False, True):
        if moved:
            for i, delta in enumerate(shifts):
                r, w = raw[i].shape
                h = r*2//3
                for plane, factor in ((raw[i, :h], 1), (raw[i, h:].reshape(2,h//2,w//2)[0], 2),
                                      (raw[i, h:].reshape(2,h//2,w//2)[1], 2)):
                    a, b = delta // factor
                    cv.warpAffine(plane, np.float32([[1,0,a],[0,1,b]]), (w//factor,h//factor),
                                  dst=plane, flags=cv.INTER_NEAREST, borderMode=cv.BORDER_REFLECT_101)
        for mbps in (0, 12, 2):
            if mbps:
                encoded, nbytes = transcode(raw, mbps)
                counts.append(nbytes)
            else:
                encoded = raw
            fixed, oracle = [], []
            for i, yuv in enumerate(encoded):
                bgr = cv.cvtColor(yuv,cv.COLOR_YUV2BGR_I420)
                fixed.append(sample(bgr, center, axis))
                if moved:
                    oracle.append(sample(bgr, center+shifts[i], axis))
            out[("fixed" if moved else "base")+str(mbps)] = np.array(fixed)
            if moved:
                out["oracle"+str(mbps)] = np.array(oracle)
            del encoded
    # Si la zona se sale del cuadro no se puede recuperar con píxeles reflejados.
    for key in ("oracle0", "oracle12", "oracle2"):
        out[key][~np.isfinite(out["original"])] = np.nan
    for key in ("fixed0", "fixed12", "fixed2"):
        out[key][~np.isfinite(out["offset"])] = np.nan
    common = np.isfinite(out["oracle0"])
    if not np.array_equal(out["base0"][common], out["oracle0"][common]):
        raise ValueError("La traslación alteró los valores del control.")
    out["bytes"] = np.array(counts)
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("destino", type=Path, nargs="?")
    p.add_argument("--local", type=Path)
    args = p.parse_args()
    if bool(args.local)==bool(args.destino):
        p.error("Elige salida de desarrollo o --local sin salida.")
    if args.local:
        from privado241 import locate
        from auditar262 import evaluate
        geo = locate(args.local)
        block = measure(args.local, geo=geo)
        select = (block["pts"] >= geo["release"]+.42) & (block["pts"] <= geo["release"]+9.9)
        masked = {k:(v[None] if k == "bytes" else v[None, select]) for k,v in block.items()}
        print(json.dumps(evaluate(masked, len(block["pts"])), indent=2))
        return
    from entradas156 import available
    from fuentes230 import ORDINALS, MARKS
    bank = list(available())
    if len(bank) != 70:
        raise ValueError("Cambió el catálogo de desarrollo.")
    rows = []
    for j, (number, mark) in enumerate(zip(ORDINALS, MARKS, strict=True)):
        path, src, _ = bank[number]
        if src != ("finger" if number >= 37 else "evidence2"):
            raise ValueError("Familia de fuente inesperada.")
        rows.append(measure(path, mark=mark))
        print(j+1, flush=True)
    np.savez_compressed(args.destino, **{k:np.stack([v[k] for v in rows]) for k in rows[0]})


if __name__ == "__main__":
    main()
