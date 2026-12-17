"""Render de onda54 con una intervención material ANTES de componer el operador."""

import subprocess
from hashlib import sha256

import cv2 as vision
import numpy as np
from banco51 import CameraMotion
from banco61 import field, original
from onda54 import F, motion, remaining
from relieve62 import Tissue

from piel65 import sample


def locked(h, ref, r, t):
    # Dependencia congelada de las 13 masas de tejido, incluso cuando cambia el número de rayos.
    y, ix0, w0, d, goal = field(ref, r, t)
    if ref is h:
        return y, ix0, w0, d, goal
    _, ix, w, _, _ = original(h, r, t)
    mass = np.bincount(ix0, weights=w0, minlength=13)
    raw = np.bincount(ix, weights=w, minlength=13)
    assert np.all((raw > 0) | (mass == 0))
    w = w * (mass / np.maximum(raw, 1.0e-30))[ix]
    np.testing.assert_allclose(np.bincount(ix, weights=w, minlength=13), mass, atol=1.0e-10)
    return y, ix, w, d, goal


class Mechanics(Tissue):
    def __init__(self, r, h):
        super().__init__(r, h)
        self.h = h
        self.active = h.p65["arm"] == "movil"
        self.refine = False
        self.events = []
        self.maxMotion = 0.0
        self.maxResidual = 0.0
        if not self.active:
            return
        self.tau = h.p65["tau"]
        uv = h.p65["uv"][self.y, self.x]
        m = h.p65["modes"]
        # Interpolar los seis planos juntos no está soportado por todas las versiones de OpenCV.
        self.dyn = [
            sample(m[..., j : j + 3], uv) @ h.p65["rot"].T * self.fade[:, None] for j in (0, 3)
        ]
        self.grads = []
        for mode in self.dyn:
            height = np.zeros_like(h.depth, dtype="f")
            height[self.y, self.x] = mode[:, 2]
            dy, dx = np.gradient(height)
            self.grads.append((0.20 * dx + 0.20 * dy)[self.y, self.x] * self.focal / self.p[:, 2])
        self.cache = getattr(h, "compression", {})
        h.compression = self.cache
        self.prepared = None

    def inverse(self, t):
        # Deformación y perfusión usan relojes distintos. La presión comienza durante el contacto.
        q = max(0.0, min(1.0, (t + 1.6) / 0.35))
        scales = q * q * (3.0 - 2.0 * q) * np.exp(-max(t, 0.0) / self.tau)
        a, b = scales
        moved = self.p + a * self.dyn[0] + b * self.dyn[1]
        glide = (moved[:, :2] * (self.focal / moved[:, 2:]) + self.center - self.orig).astype("f")
        # Invertir p -> p+u(p) con la cuadrícula del tejido. El borde se mantiene fijo.
        flow = np.zeros((*self.h.depth.shape, 2), "f")
        flow[self.y, self.x] = glide
        at = self.orig[:, None, :].copy()

        def warp(x):
            return vision.remap(flow, x, None, vision.INTER_LINEAR)

        for _ in range(4):
            at = self.orig[:, None, :] - warp(at)
        error = np.linalg.norm(at + warp(at) - self.orig[:, None, :], axis=-1)
        if self.refine and error.max() > 0.12:
            # Se usa el mismo remuestreador bilineal del render. Conservar solo correcciones
            # que mejoren la composición directa/inversa. No se consulta la perfusión.
            selected = np.flatnonzero(error[:, 0] > 0.12)
            target = self.orig[selected, None, :]
            best = at[selected].copy()
            attempt = best.copy()
            before = float(error.max())
            for _ in range(28):
                attempt -= 0.57 * (attempt + warp(attempt) - target)
                residual = np.linalg.norm(attempt + warp(attempt) - target, axis=-1)
                chosen = residual[:, 0] < error[selected, 0]
                error[selected[chosen]] = residual[chosen]
                best[chosen] = attempt[chosen]
                if error.max() <= 0.025:
                    break
            at[selected] = best
            self.events.append(
                dict(t=float(t), pixels=len(selected), before=before, after=float(error.max()))
            )
        delta = at[:, 0] - self.orig
        shade = (a * self.grads[0] + b * self.grads[1]).clip(-0.14, 0.14)
        return delta, shade, float(np.max(np.linalg.norm(glide, axis=-1))), float(error.max())

    def compress(self, im, t):
        if not self.active or t <= -1.6:
            return
        k = round(t * self.r["fps"])
        idx = max(k, round(-1.25 * self.r["fps"]))
        if idx not in self.cache:
            self.cache[idx] = self.inverse(t)
        delta, shade, size, err = self.cache[idx]
        self.maxMotion = max(self.maxMotion, size)
        self.maxResidual = max(self.maxResidual, err)
        self.prepared = delta
        pix = vision.remap(im, (self.orig + delta)[:, None, :], None, vision.INTER_LINEAR)[:, 0]
        im[self.y, self.x] = pix * (1.0 + shade[:, None])

    def warpAffine(self, im, affine, size, **kwargs):
        if not self.active:
            return super().warpAffine(im, affine, size, **kwargs)
        if self.n not in self.lookup:
            src, light, flash, drift = super().project()
            if not self.r["tilt"] and not self.r["shine62"]:
                src = self.orig[:, None, :].copy()
            delta = np.zeros((*self.h.depth.shape, 2), "f")
            delta[self.y, self.x] = self.prepared
            total = src + vision.remap(delta, src, None, vision.INTER_LINEAR)
            # El oráculo necesita el mapa compuesto. La piel ya recibió su primera deformación.
            self.lookup[self.n] = (total, light, flash, drift)
            self.h.baseMaps[self.n] = src
        _, light, flash, drift = self.lookup[self.n]
        if self.r["tilt"] or self.r["shine62"]:
            src = self.h.baseMaps[self.n]
            im[self.y, self.x] = (
                vision.remap(im, src, None, vision.INTER_LINEAR)[:, 0] * light + flash
            )
        self.shine.append(float(flash.mean()))
        self.drift.append(drift)
        return CameraMotion.warpAffine(self, im, affine, size, **kwargs)


def render(folder, h, rec, ref, *, refine=False):
    if getattr(h, "refined", None) != refine:
        h.compression = {}
        h.lookup62 = {}
        h.baseMaps = {}
        h.refined = refine
    cam = Mechanics(rec, h)
    cam.refine = refine
    if not hasattr(h, "baseMaps"):
        h.baseMaps = {}
    truth = []

    def fields(hand, r, t):
        signal = locked(hand, ref, r, t)
        truth.extend([t, signal[3]])
        return signal

    meta = paint(h, rec, folder, cam, fields)
    assert cam.n == 10 * rec["fps"]
    return meta, cam, truth


def contact(h, ix, q, strength):
    """Sombra local en la interfaz, en unidades del ancho proyectado. Hipótesis de estrés."""
    assert 0.0 <= strength < 1.0 and 0.0 <= q <= 1.0
    if not hasattr(h, "contactShadow"):
        h.contactShadow = {}
    if q not in h.contactShadow:
        mask = np.zeros(h.depth.shape, "uint8")
        mask.flat[ix] = 1
        dist = (
            vision.distanceTransform(mask, vision.DIST_L2, 5)
            + vision.distanceTransform(1 - mask, vision.DIST_L2, 5)
            - 0.5
        )
        diameter = 48.0 * mask.shape[1] / h.point[2]
        # La parte del borde sobre el fondo queda fuera. El factor cae al alejarse el operador.
        zone = h.owner == h.target
        h.contactShadow[q] = (
            np.exp(-0.5 * (dist / (0.055 * diameter)) ** 2 - (q / 0.23) ** 2).astype("f") * zone
        )
    return 1.0 - strength * h.contactShadow[q]


# Ruta de color y cámara adaptada de Eleccion54/onda54.py. Mantener el punto de intervención explícito.
def paint(self, r, dest, cv, fields):
    h, w = self.d.shape[:2]
    fps = r["fps"]
    rng = np.random.default_rng(r["noise"])
    t = np.arange(-round(r["start"] * fps), 10 * fps + 1) / fps
    u = np.maximum(t, 0.0)
    pulse = np.clip((t + 1.6) / 0.35, 0, 1)
    curves, group, weight, deficit, goal = fields(self, r, t)
    r = dict(r, T=goal)
    other = (remaining(t, r["other"], 1.24) * pulse * 0.94).astype(F)
    occ = np.clip(np.maximum((-1.67 - t) / 0.39, t / r["release"]), 0, 1)
    shift = (motion(t, r) * w / 90).astype(F)
    wb = (r["wb"] * np.exp(-u / 1.38) * (t >= 0))[:, None] * np.array([0.5, 1.0, 1.24])
    gain = (
        (1.0 + wb + r["flicker"] * np.sin(2 * np.pi * 1.45 * t + r["phase"])[:, None]) * self.gain
    ).astype(F)
    loc, xx, yy, brightness, trail = self.light(r, t, w)
    gain *= 1.0 + (r["pulse"] * (t >= 0) * np.sin(0.76 * u + r["phase2"]))[:, None]
    tint = np.asarray(r["tint"], dtype=F)
    scale = F(-0.50 / r["radius"] ** 2)
    grid = np.linspace(0.0, 1.0, 65536)
    knee = r["knee"] if r["auto"] else 0.0
    grid = grid * (1.0 + knee) / (1.0 + knee * grid)
    grid = (grid + r["black"]) / (1.0 + r["black"])
    exposure = np.ones(3, dtype=F)
    reference = None
    rate = 1.0 - np.exp(-1.0 / (fps * r["lag"]))
    path = dest / (r["key"] + ".mp4")
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pixel_format",
        "rgb24",
        "-s",
        f"{w}x{h}",
        "-r",
        str(fps),
        "-i",
        "pipe:0",
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "1",
        "-preset",
        "veryfast",
        "-crf",
        str(r["crf"]),
        "-pix_fmt",
        "yuv420p",
        "-tune",
        "zerolatency",
        "-x264-params",
        "bframes=0:rc-lookahead=0:mbtree=0:scenecut=0",
        str(path),
    ]
    lut = np.rint(255 * grid ** (1.0 / self.gamma)).astype("uint8")
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for k, sec in enumerate(t):
            rgb = self.rest.copy()
            flat = rgb.reshape(-1, 3)
            d = deficit[k]
            # Cambia la distribución entre zonas. La media es la misma en los dos miembros del par.
            patch_deficit = (
                curves[k, group].astype(F) if r["wave"] else np.full(len(group), d, dtype=F)
            )
            if sec >= 0:
                assert abs(weight @ patch_deficit - d) < 1.0e-5
            ix, (a, b, c), _ = self.layers[self.target]
            local = patch_deficit[:, None] * F(pulse[k] * r["amp"])
            flat[ix] += local * (a + local * (b + local * c))
            if r["neighbor"]:
                ix, (a, b, c), shine = self.layers[self.other]
                v = other[k]
                flat[ix] += v * (a + v * (b + v * c)) + shine * F(
                    0.1 * (sec >= 0) * np.exp(-u[k] / 2.25)
                )
            cv.compress(rgb, sec)
            if brightness[k] > 0:
                px, py = trail[k]
                flat[loc] += (
                    brightness[k] * np.exp(scale * ((xx - px) ** 2 + (yy - py) ** 2))[:, None] * tint
                )
            if occ[k] < 1.0:
                ix, color, shade = self.operator(occ[k])
                rgb *= shade[:, :, None]
                flat[ix] = color
                if r.get("contact65", 0):
                    rgb *= contact(self, ix, occ[k], r["contact65"])[..., None]
            rgb = cv.GaussianBlur(rgb, (0, 0), self.sigma)
            if sec > 0.0:
                x, y = shift[k]
                rgb = cv.warpAffine(
                    rgb, np.array([[1, 0, x], [0, 1, y]], "f"), (w, h), borderMode=cv.BORDER_REPLICATE
                )
            rgb *= gain[k]
            if r["auto"]:
                # Solo realimenta medias de fotogramas recibidos. No utiliza T,
                # la máscara verdadera ni el instante de retirada.
                metered = rgb[::6, ::6].mean((0, 1)).clip(0.01)
                if reference is None:
                    reference = metered
                target = np.log(reference / metered)
                log_gain = r["adapt"] * (0.62 * target.mean() + 0.38 * target)
                rgb *= exposure
                exposure += rate * (np.exp(log_gain).clip(0.6, 1.5) - exposure)
            rgb += rng.standard_normal(rgb.shape, dtype=F) * F(self.noise)
            encoded = lut[np.rint(rgb.clip(0.0, 1.0) * 65535).astype("uint16")]
            if k == 0:
                cv.still = encoded[:, :, ::-1].copy()
            proc.stdin.write(encoded.tobytes())
    if proc.returncode:
        raise RuntimeError(path)
    return dict(
        r,
        glove=self.glove,
        n=self.n,
        side=self.side,
        target=self.target,
        center=self.xy.tolist(),
        sha256=sha256(path.read_bytes()).hexdigest(),
    )
