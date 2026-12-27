"""Control descriptivo de fase para los 64 estímulos de cámara del ensayo 406i."""

import json
import subprocess
from pathlib import Path

import numpy as np

from analizar406i import ROOT
from comparar406i import HERE, compare, deltas, intervals

SHIFT = ROOT.parent / "fase406i"


def wide(signal):
    """Cambio por cuarto de segundo. Señal con 300 cuadros posteriores conocidos a 30 Hz."""
    signal = np.asarray(signal)
    if signal.shape != (300, 13) or not np.all(np.abs(signal) <= 255):
        raise ValueError("Se requieren 300 cuadros válidos en 13 zonas")
    # [8,5, 9,9) s. Centros de ventana separados por 36 cuadros.
    initial = np.median(signal[255:261], axis=0)
    end = np.median(signal[291:297], axis=0)
    return float(np.median(end - initial) * 0.25 * 30 / 36)


def sync(path):
    data = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-protocol_whitelist",
                "file",
                "-select_streams",
                "v:0",
                "-skip_frame",
                "nokey",
                "-show_entries",
                "frame=best_effort_timestamp_time",
                "-of",
                "json",
                str(path),
            ],
            timeout=30,
        )
    )
    return [float(x["best_effort_timestamp_time"]) for x in data["frames"]]


def metrics(row, onset):
    n = 300 + onset
    ta, tb = (np.asarray(row[name]) for name in ("pts", "decoded"))
    if not (
        ta.shape == tb.shape == (n,)
        and np.all(np.abs(ta - np.arange(n) / 30) < 1.0e-6)
        and np.all(np.diff(tb) > 0)
        and np.all(np.abs(tb - ta) <= 0.004)
    ):
        raise ValueError("Reloj incorrecto")
    profile = row["summary"]
    results = compare(profile, onset / 30)
    if (
        results["interruptions"]
        or results["pairedFrames"] != n
        or not results["bands"]["8.5"]["complete"]
    ):
        raise ValueError("Emparejamiento fallido")
    periods = intervals(onset / 30, 8.5, 9.9, 1 / 30)
    values = np.array(
        [
            np.median([deltas(b) for b in profile["bins"] if b["block"] == j], axis=0)
            for j in periods
        ]
    )
    if values.shape != (3, 2) or not np.isfinite(values).all():
        raise ValueError("Se esperaban tres cambios por perfil")
    return {
        channel: {
            "median": float(np.median(values[:, k])),
            "mean": float(np.mean(values[:, k])),
            "wide": wide(row[series][onset:]),
            "blocks": values[:, k].tolist(),
        }
        for k, (channel, series) in enumerate(
            (("direct", "sourceRG"), ("movie", "movieRG"))
        )
    }


def pair(original: Path):
    offset = SHIFT / original.name
    before, after = (json.loads(p.read_text()) for p in (original, offset))
    if (
        before["scene"] != after["scene"]
        or before["sourceRG"][60:] != after["sourceRG"][68:]
    ):
        raise ValueError("Diferencia directa entre fases")
    return dict(
        **before["scene"],
        base=metrics(before, 60),
        shift=metrics(after, 68),
        shiftKeyFrames=sync(offset.with_suffix(".mov")),
    )


def summary(rows):
    out = {}
    for phase in ("base", "shift"):
        out[phase] = {}
        for key in ("direct", "movie"):
            all_cases = {}
            for ceiling in (1.0, 0.899):
                values = [r[phase][key] for r in rows if r["ceiling"] == ceiling]
                group = {
                    k: sum(v[k] >= (0.01 - 1e-12) for v in values)
                    for k in ("median", "mean", "wide")
                }
                group["positiveByBlock"] = np.sum(
                    np.array([v["blocks"] for v in values]) >= (0.01 - 1e-12), axis=0
                ).tolist()
                group["n"] = len(values)
                all_cases["continuing" if ceiling == 1 else "stopped"] = group
            out[phase][key] = all_cases
    return out


if __name__ == "__main__":
    rows = [pair(p) for p in sorted(ROOT.glob("*.json"))]
    if len(rows) != 64:
        raise ValueError("Banco incompleto")
    stats = summary(rows)
    (HERE / "Fase406i.json").write_text(
        json.dumps({"all": stats, "rows": rows}, indent=2, allow_nan=False) + "\n"
    )
    print(stats)
