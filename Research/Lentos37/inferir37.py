"""Entradas observables del lector, sin identificador de video ni momento de corte esperado."""
import cv2 as cv
import numpy as np
from scipy.optimize import isotonic_regression
import torch
from campos35 import AXIS
from optica35 import encode
from causal36 import features
import pasado37 as past
import reloj37 as local


def initial_frame(path):
    """Muestra de comprobación durante el primer segundo, antes de la maniobra prevista."""
    cap = cv.VideoCapture(str(path), cv.CAP_FFMPEG, [cv.CAP_PROP_N_THREADS, 1])
    frames = []
    try:
        while True:
            ok, im = cap.read()
            if not ok or cap.get(cv.CAP_PROP_POS_MSEC) > 800.:
                break
            if im.shape[1] > im.shape[0]:
                im = cv.rotate(im, cv.ROTATE_90_CLOCKWISE)
            frames.append(cv.resize(im, (90, 160), interpolation=cv.INTER_AREA))
    finally:
        cap.release()
    if len(frames) < 5:
        return None
    return np.median(np.stack(frames), 0)[:, :, ::-1]/255.


def stability(x, meta, rest):
    # Solo comprobación independiente del color. No entra en el reloj.
    if rest is None or meta['onset'] < 1.8:
        return dict(agreement=False, gap=1., excursion=0.)
    cx, cy = meta['contact']
    yy, xx = np.mgrid[:160, :90]
    disc = ((xx-cx)**2 + (yy-cy)**2) < (.43*meta['radius_px'])**2
    if disc.sum() < 8:
        return dict(agreement=False, gap=1., excursion=0.)
    def chroma(a):
        return np.log(a[..., 1].clip(.025))-np.log(a[..., 0].clip(.025))
    pre = np.median(chroma(rest[disc]))
    area = x[:, :75].reshape(len(AXIS), 25, 3)[:, [6,7,8,11,12,13,16,17,18]]
    v = np.median(chroma(area), 1)
    ok = x[:, -1] > .5
    early = (AXIS >= .50) & (AXIS < 1.70) & ok
    if early.sum() < 3:
        return dict(agreement=False, gap=1., excursion=0.)
    after = np.median(v[ok][-6:])
    gap, excursion = float(after-pre), float(np.median(v[early])-after)
    return dict(agreement=True, gap=gap, excursion=excursion)


def crossing(t, trace):
    # Interpolación creciente a través de cero. No extrapolar si falta el cruce.
    v = isotonic_regression(trace).x
    return float(np.interp(0., v, t)) if v[0] < 0. <= v[-1] else -1.


@torch.inference_mode()
def batch(x):
    m = torch.from_numpy(x[:, :, -1].copy())
    z = torch.from_numpy(encode(x))
    axis = torch.tensor(AXIS)
    estimates, widths, probs, curves, stages, scores = [], [], [], [], [], []
    for seed in local.SEEDS:
        net, mu, sd = local.network(seed)
        norm = ((z-mu)/sd).clamp(-6., 6.)*m[:, :, None]
        for scale in local.SCALES:
            a, w = (norm, m) if scale == 1. else local.warp(norm, m, torch.full((len(x),), scale), axis)
            hist, state, debt, g = net(a, w)
            p = hist.softmax(1)
            mean = p@axis/scale
            estimates.append(mean.numpy())
            if scale == 1.:
                widths.append(torch.sqrt((p*(axis-mean[:, None])**2).sum(1)).numpy())
                probs.append(p.numpy())
                curves.append(debt.numpy())
                stages.append(state.numpy())
                scores.append(g.numpy())
    a = np.stack(estimates).reshape(len(local.SEEDS), len(local.SCALES), len(x))
    native = np.mean(a[:, 0], 0)
    weights = np.mean(probs, 0)
    lg = np.mean(curves, 0)
    state = np.mean(stages, 0)
    gs = np.mean(scores, 0)
    raw = torch.from_numpy(features(x)[:, :, :past.DIM])
    seen = []
    for seed in past.SEEDS:
        net, mu, sd = past.network(seed)
        inp = ((raw-mu)/sd).clamp(-6., 6.)*m[:, :, None]
        seen.append(torch.stack(net(inp, m), 2).numpy())
    y = np.mean(seen, 0)
    out = []
    for i, valid in enumerate(m.numpy() > .5):
        ts = AXIS[valid].astype(float)
        signal, phase, debt, delay = y[i, valid].T
        debt90 = crossing(ts, -debt-np.log(10.))
        phase90 = crossing(ts, phase)
        def median(v):
            return float(np.median(v))
        # Dos observaciones separadas pueden contradecir un cruce aparente.
        past_est = ts-delay
        keep = (phase > 0.) & (debt < -np.log(10.)) & (ts >= ts[-1]-5.)
        votes = past_est[keep]
        value = median(votes) if len(votes) else -1.
        out.append(dict(local=float(native[i]), scaled=float(a[:, 1:, i].mean()),
                        scale_std=float(a[:, :, i].mean(0).std()), seeds=float(a[:, 0, i].std()),
                        width=float(np.mean(widths, 0)[i]), likelihood=float(weights[i, abs(AXIS-native[i]) < .5].sum()),
                        local_log=crossing(ts, -lg[i, valid]-np.log(10.)),
                        local_phase=crossing(ts, state[i, valid]),
                        local_signal=float(gs[i, 0]), local_pass=float(gs[i, 1]), local_rest=float(gs[i, 2]),
                        past_signal=median(signal[-3:]), past_pass=median(phase[-3:]),
                        past_log=debt90, past_phase=phase90, past_time=value,
                        past_end=median(past_est[-3:]), past_debt=median(debt[-3:]),
                        drift=median(abs(votes-value)) if len(votes) >= 5 else 9., observations=int(len(votes))))
    return out
