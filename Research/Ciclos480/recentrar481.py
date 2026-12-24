"""Reanclar la rejilla en la huella antes de medir el color, sin mirar el desenlace."""

import numpy as np
import rastreo459 as track


def direct(a):
    return (
        (a["score"] or 0) >= 0.40
        and (a["blanch"] or 0) > 3
        and a["distance"] <= 20
        and a["area"] >= 65
        and a["anchor"] is not None
    )


def realign(s, a):
    diag = dict(
        used=False, shift=None, support=0, center=None, reason="huella insuficiente"
    )
    if s is None or not direct(a):
        return s, diag
    anchor = np.asarray(a["anchor"], dtype="f")
    delta = anchor - s["anchor"]
    dist = float(np.linalg.norm(delta))
    diag.update(shift=dist)
    if not track.inside(anchor[None], 10)[0] or dist > 24:
        return s, dict(diag, reason="centros incompatibles")
    if dist < 0.25:
        return s, dict(diag, reason="mismo centro")
    if dist <= 3:
        # Transporte dentro del anillo interior del registro ya verificado.
        centers = s["centers"] + delta @ s["affine"]
        valid = s["valid"] & track.inside(centers, 8)
        affine = s["affine"]
        conf = s["confidence"]
        reason = "transporte local"
    else:
        rest = s["rest"][..., 2]
        first = track.texture(rest)
        rows = [track.register(rest, f[..., 2], anchor, first) for f in s["frames"]]
        p = np.stack([r["xy"] for r in rows])
        conf = np.stack([r["confidence"] for r in rows])
        centers = p[:, 0]
        affine = np.linalg.pinv(track.INNER) @ (p - centers[:, None])
        det = np.linalg.det(affine)
        good = np.stack([r["valid"] for r in rows])
        valid = (
            good[:, 0]
            & (good.sum(1) >= 7)
            & (det > 0.5)
            & (det < 2)
            & track.inside(centers, 8)
        )
        reason = "nuevo registro"
    diag.update(support=int(valid.sum()))
    if valid.sum() < 10 or valid[-5:].sum() < 3 or valid[:5].sum() < 2:
        return s, dict(diag, reason="registro parcial")
    return dict(
        s, anchor=anchor, centers=centers, affine=affine, confidence=conf, valid=valid
    ), dict(diag, used=True, center=anchor.tolist(), reason=reason)
