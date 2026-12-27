"""Informe interactivo sin dependencias externas ni datos personales."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load(s):
    return json.loads((ROOT / (s + ".json")).read_text())


def make():
    rows = [r for r in load("Lecturas") if r["bank"] == "estres"]

    def sample(r):
        return dict(
            c=[round(v, 5) for v in r["trace"][0]],
            f=[round(v, 5) for v in r["trace"][1]],
            q=round(1 - r["predictions"]["conjunto"][-1], 5),
            date=(r["190"] or {}).get("t90"),
        )

    pairs = []
    for r, s in zip(rows[::2], rows[1::2]):
        assert r["seed"] == s["seed"] and s["T"] is None and r["T"]
        if "trace" in r and "trace" in s:
            pairs.append(
                dict(
                    hand=r["seed"] - 9500000,
                    scene=r["slot"] // 2,
                    contrast=r["contrast"],
                    t=r["T"],
                    p=sample(r),
                    n=sample(s),
                )
            )
    data = dict(
        rows=pairs,
        bias=load("Bordes")["exam"],
        metrics=load("Resultado"),
        arms=load("Brazos"),
    )
    (ROOT / "Panel.html").write_text(
        (ROOT / "Panel.in.html")
        .read_text()
        .replace(
            "DATA191",
            json.dumps(
                data, ensure_ascii=False, allow_nan=False, separators=(",", ":")
            ),
        )
    )


if __name__ == "__main__":
    make()
