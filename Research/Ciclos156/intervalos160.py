"""Auditar huecos de tiempo sin generar cuadros artificiales ni emitir T90."""

from pathlib import Path
from statistics import median
import hashlib, json, subprocess

ROOT = Path(__file__).resolve().parent
LOCAL = ROOT.parents[1] / "build/ciclos156"
PUBLIC = ROOT.parents[2] / "work/full"


def packets(p):
    raw = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "packet=pts_time",
            "-of",
            "json",
            str(p),
        ]
    )
    pts = sorted(float(a["pts_time"]) for a in json.loads(raw)["packets"])
    gap = [round(b - a, 6) for a, b in zip(pts, pts[1:])]
    assert min(gap) >= 0
    return dict(
        frames=len(pts),
        duplicates=gap.count(0),
        median=median(gap),
        peak=max(gap),
        gaps=[[round(a - pts[0], 6), d] for a, d in zip(pts, gap) if d > 0.085],
    )


def main():
    valid = {
        s["sha"]
        for s in json.loads((LOCAL / "fuentes.json").read_text())
        if s["src"] == "full"
    }
    result = []
    seen = set()
    for i in range(1, 31):
        p = PUBLIC / f"P{i}.mp4"
        if (
            p.exists()
            and (sha := hashlib.sha256(p.read_bytes()).hexdigest()) in valid - seen
        ):
            seen.add(sha)
            result.append(dict(sample=i, **packets(p)))
    assert len(valid) == len(result)
    (ROOT / "r160/Intervalos.json").write_text(json.dumps(result, indent=1) + "\n")
    print(
        len(result),
        sum(bool(r["gaps"]) for r in result),
        max(r["peak"] for r in result),
    )


if __name__ == "__main__":
    main()
