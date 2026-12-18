"""Exportación portátil sin conexión. Solo se incrustan pares sintéticos tras finalizar las pruebas."""

import base64
import csv
import json
import shutil

import numpy as np
from capas66 import save, sha

from banco72 import HERE, OUT, ROOT, fields, series


def read(p):
    return json.loads(p.read_text())


def cases(which):
    import cv2
    import torch
    from reposo69 import decode
    from textura71 import extract

    from lector_b72 import LectorB72

    torch.set_num_threads(1)
    cv2.setNumThreads(1)
    reader = LectorB72()

    def trace(path):
        obs = reader.observar(*decode(path))
        raw, xy = extract(path, obs["seg"], obs["points"], diagnostic=True)
        return raw, xy, obs["seg"]["start"]

    probes = {m["key"]: m for m in read(HERE / f"Relectura-{which}.json") if m.get("removed")}

    folder = ROOT if which == "regresion" else ROOT / "confirmacion"
    with (HERE / f"B-{which}.csv").open() as f:
        rows = list(csv.DictReader(f))
    seen = set()
    pairs = []
    chosen = [
        (
            "Acierto de 72B",
            lambda r: r["adicional"] == "1" and r["error_s"] and float(r["error_s"]) < 0.5,
        ),
        ("Cifra retirada por 72B", lambda r: r["T90_72A"] and not r["T90_72B"]),
        ("Medición con error", lambda r: r["T90_72B"] and r["error_s"] and float(r["error_s"]) >= 0.5),
        ("Cruce después de 9 s", lambda r: float(r["T90_simulado"]) >= 9 and not r["T90_72B"]),
        (
            "Medición conservada de 71",
            lambda r: r["T90_71"] and r["error_s"] and float(r["error_s"]) < 0.5,
        ),
    ]
    for title, valid in chosen:
        for i, r in enumerate(rows):
            if not r["T90_simulado"] or r["mano"] in seen or not valid(r):
                continue
            group = r["serie"]
            seed = int(r["mano"])
            j = i % 6
            assert j in (0, 2)
            home = folder / group
            metadata = read(home / f"{seed}.json")
            points = folder / "puntos" / group
            geometry = read(points / f"{seed}.json")
            if any(geometry[k]["nuevo"] != "ok" for k in (j, j + 1)):
                continue
            with np.load(points / f"{seed}.npz", allow_pickle=False) as f:
                values = f["native"][:, 0].astype(float)
            sim = list(series(group, seed))
            members = []
            for k in (j, j + 1):
                msg = rows[i + k - j]
                s = metadata[k]
                path = home / "clips" / (s["key"] + ".mp4")
                assert s["key"] == msg["id"] == geometry[k]["key"] and sha(path) == s["sha"]
                rr, h, *_ = sim[k]
                assert rr["key"] == s["key"]
                start = s["start"]
                offset = geometry[k]["start"] - start
                t = np.arange(-1, 301) / 30.0
                goal = fields(h, rr, t)[3]
                v = values[k]
                raw, xy, found = trace(path)
                assert abs(found - geometry[k]["start"]) < 1e-6
                np.testing.assert_allclose(raw[..., :3], v[..., :3], atol=0.03)

                signal = (v[:, :, :3] - v[:, :, 6:9]).mean(1)
                members.append(
                    dict(
                        row=msg,
                        xy=xy.round(3).tolist(),
                        video=base64.b64encode(path.read_bytes()).decode("ascii"),
                        start=start,
                        offset=offset,
                        ideal=np.round(100 * (1 - goal[1:]), 3).tolist(),
                        color=signal.round(3).tolist(),
                        glove=s["glove"],
                        fingers=s["fingers"],
                    )
                )
            if r["id"] in probes:
                check = probes[r["id"]]
                path = folder / "sin-rebote" / (r["id"] + ".mp4")
                rr, h, *_ = sim[j]
                no_rebound = fields(h, dict(rr, flare=0.0), t)[3]
                raw, xy, found = trace(path)
                row = dict(r, T90_72B="", T90_71="", causa=check["after"], error_s="")
                members.append(
                    dict(
                        row=row,
                        xy=xy.round(3).tolist(),
                        video=base64.b64encode(path.read_bytes()).decode("ascii"),
                        start=start,
                        offset=found - start,
                        ideal=np.round(100 * (1 - no_rebound[1:]), 3).tolist(),
                        color=np.round(
                            (raw[:, :, :3] - raw[:, :, 6:9]).mean(1).astype(float), 3
                        ).tolist(),
                        glove=s["glove"],
                        fingers=s["fingers"],
                        probe=True,
                        retained=check["retainedB"],
                    )
                )
            pairs.append(dict(title=title, members=members, seed=seed, bank=group))
            seen.add(r["mano"])
            break
    assert len(pairs) >= 2
    return pairs


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    blocks = []
    for which in ("confirmacion", "regresion"):
        name = HERE / f"B-{which}.json"
        cache = ROOT / ("casos-" + which + ".json")
        if not cache.exists():
            save(cache, cases(which))
        obj = read(name)
        counts = {
            k: obj[k] for k in ("combined", "segments", "paired", "byMode", "verdict", "confirmation")
        }
        blocks.append(dict(stats=counts, pairs=read(cache)))
    archive = read(HERE / "B-regresion.json")["groups"]
    legacy = [s for k, s in archive.items() if k.startswith("71-")]
    projected = {k: sum(r[k] for r in legacy) for k in ("newFP", "fpA")}
    projected.update(
        films=sum(r["base"]["total"] for r in legacy), inherited=sum(r["base"]["fp"] for r in legacy)
    )
    data = dict(
        cohorts=blocks,
        cloud=read(HERE / "Nube.json"),
        history=projected,
        allowed=read(HERE / "Auditoria.json")["meetsTechnicalCriteria"],
        twins=read(HERE / "Placebo.json")["all"],
    )
    page = (
        (HERE / "plantilla.html")
        .read_text()
        .replace("__DATA__", json.dumps(data, ensure_ascii=False, allow_nan=False))
    )
    (OUT / "Capilar-72.html").write_text(page)
    for p in HERE.iterdir():
        if p.suffix in (".md", ".json", ".csv"):
            shutil.copyfile(p, OUT / p.name)
    print(OUT)


if __name__ == "__main__":
    main()
