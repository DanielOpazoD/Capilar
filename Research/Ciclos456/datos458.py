"""Supervisión de pérdida de contraste con copias de la misma escena. Sin datos de usuarios."""

import json
import hashlib
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos456"
OLD = WORK.parent / "ciclos450"


def deviation(x, base):
    # Desviación absoluta del contraste central normalizado a partir de los 6 s.
    return np.abs(x[..., 22:, 6] - base[..., 22:, 6]).mean(-1)


def export():
    from datos452 import verify

    verify()
    pairs = json.loads((HERE.parent / "Ciclos450/Pixeles454.json").read_text())["pairs"]
    lost = {
        key: float(
            p["firstFrame"] is None or p["firstFrame"] >= round(p["T"] * 30) + 16
        )
        for p in pairs
        for key in (p["key"], p["control"])
    }
    series = []
    for tag in ["desarrollo", "examen", "replica"]:
        source = OLD / ("454" + tag)
        rows = json.loads(source.with_suffix(".json").read_text())
        x = np.load(source.with_suffix(".npy"))
        for i in range(0, len(rows), 9):
            seed = rows[i]["seed"]
            meta = json.loads((OLD / f"banco/meta/{seed}.json").read_text())
            for a, b in zip(meta, rows[i : i + 9], strict=True):
                assert (
                    a["key"] == b["key"]
                    and a["sha"] == b["sha"]
                    and a["crf"] == b["crf"]
                )
            series.append((seed, x[i : i + 9], meta, rows[i : i + 9]))
    assert len({s[0] for s in series}) == 64
    archive = {}
    with np.load(OLD / "nube/banco452.npz") as data:
        for split in ["entrena", "verifica"]:
            x = data[split + "_x"]
            y = data[split + "_label"]
            nr = len(x)
            # 400 difiere en movimiento. En los demás 18 es el comparador de 28.
            y[:, 4:8] = -1
            idx = np.where((y[:, 0] > 0) & (y[:, 8] == 1))[0]
            assert np.all(y[idx - 1, 8] == 0) and np.all(y[idx, 1] == y[idx - 1, 1])
            good = idx[(y[idx, 3] == 1) & (y[idx - 1, 3] == 1)]
            y[good, 4] = deviation(x[good], x[good - 1])
            y[good, 6] = good - 1
            y[good, 7] = 0
            app = []
            labels = []
            for seed, xs, meta, rows in series:
                if (seed % 4 == 0) != (split == "verifica"):
                    continue
                start = nr + len(app)
                for i, (r, a) in enumerate(zip(rows, meta, strict=True)):
                    j = i - i % 3
                    assert a["feed"] == meta[j]["feed"] and rows[j]["crf"] == 0
                    recovery = a["recovery"]
                    curve = (
                        [0] * 38
                        if recovery is None
                        else np.interp(
                            0.5 + 0.25 * np.arange(38), np.arange(301) / 30, recovery
                        ).tolist()
                    )
                    valid = bool(r["valid"] and rows[j]["valid"])
                    labels.append(
                        [
                            4,
                            r["T"] or 0,
                            int(r["case"] == "detenida"),
                            r["valid"],
                            deviation(xs[i], xs[j]) if valid else -1,
                            lost.get(a["key"], -1),
                            start + j if valid else -1,
                            1,
                            int(r["crf"] == 28),
                            *curve,
                        ]
                    )
                    app.append(xs[i])
            archive[split + "_x"] = np.concatenate([x, np.array(app, dtype="f")])
            archive[split + "_label"] = np.concatenate([y, np.array(labels, dtype="f")])
    target = WORK / "nube/banco458.npz"
    target.parent.mkdir(exist_ok=True, parents=True)
    np.savez_compressed(target, **archive)
    info = dict(
        input=hashlib.sha256(target.read_bytes()).hexdigest(),
        hashes={k: hashlib.sha256(v.tobytes()).hexdigest() for k, v in archive.items()},
        n=len(archive["entrena_x"]),
        v=len(archive["verifica_x"]),
        banks=[400, 418, 424, 430, 454],
        hands=256,
    )
    (HERE / "nube/matrices.json").write_text(json.dumps(info, indent=2) + "\n")
    print(info)


if __name__ == "__main__":
    export()
