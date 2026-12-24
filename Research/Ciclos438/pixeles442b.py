"""Auditar la primera diferencia YUV entre recuperaciones y sus controles pareados."""

import json
from collections import defaultdict
from hashlib import sha256

from banco442 import GROUPS, ROOT
from pruebas442b import HERE, RANGES, audit


def contrast(block):
    """Distancias de código por muestra en los planos Y, U y V durante 15 cuadros."""
    import numpy as np

    d = np.stack(block)
    n, lines, width = d.shape
    assert n == 15 and lines % 3 == 0 and width % 2 == 0
    luma = d[:, : 2 * lines // 3]
    chroma = d[:, 2 * lines // 3 :]
    # Cuenta muestras de la cuadrícula de imagen, no coordenadas anatómicas.
    hits2 = np.count_nonzero(luma >= 2, axis=0)
    hits4 = np.count_nonzero(luma >= 4, axis=0)
    return {
        "persistentY2": float((hits2 >= 8).mean()),
        "persistentY4": float((hits4 >= 8).mean()),
        "briefY4": float(((hits4 > 0) & (hits4 <= 2)).mean()),
        "frames": int((d.max(axis=(1, 2)) > 0).sum()),
        "meanY": float(luma.mean()),
        "meanUV": float(chroma.mean()),
        "changedY": float((luma > 0).mean()),
        "changedUV": float((chroma > 0).mean()),
        "peak": int(d.max()),
    }


def evidence(rows):
    """Compara las dos compresiones de la misma pareja, nunca dos manos distintas."""
    from statistics import median

    groups = defaultdict(dict)
    for r in rows:
        key = tuple(r[k] for k in ("seed", "family", "light", "motion"))
        assert r["crf"] not in groups[key]
        groups[key][r["crf"]] = r["afterT90"]
    assert len(groups) * 2 == len(rows)
    result = {"n": len(groups)}
    for field in (
        "frames",
        "meanY",
        "meanUV",
        "changedY",
        "changedUV",
        "peak",
        "persistentY2",
        "persistentY4",
        "briefY4",
    ):
        low = [g[18][field] for g in groups.values()]
        high = [g[28][field] for g in groups.values()]
        result[field] = {
            "median18": median(low),
            "median28": median(high),
            "zero18": sum(v == 0 for v in low),
            "zero28": sum(v == 0 for v in high),
            "lost": sum(a > 0 and b == 0 for a, b in zip(low, high, strict=True)),
            "gained": sum(a == 0 and b > 0 for a, b in zip(low, high, strict=True)),
            "less": sum(a > b for a, b in zip(low, high, strict=True)),
            "more": sum(a < b for a, b in zip(low, high, strict=True)),
        }
    return result


def decode(r):
    import av

    path = ROOT / "clips" / (r["key"] + ".mp4")
    assert sha256(path.read_bytes()).hexdigest() == r["sha"]
    with av.open(str(path)) as src:
        stream = src.streams.video[0]
        stream.cctx.thread_count = 1
        assert stream.average_rate == 30
        assert stream.frames == round(30 * r["start"]) + 301
        for i, frame in enumerate(src.decode(stream)):
            assert (
                frame.pts * frame.time_base * 30 == i and frame.format.name == "yuv420p"
            )
            yield frame.to_ndarray()
        assert i + 1 == stream.frames


def intervention(pair):
    """Contraste visual dentro de una trayectoria antes de conocer las predicciones."""
    import numpy as np

    a, b = pair
    for name in ("seed", "family", "case", "crf", "raw", "start", "latent"):
        assert a[name] == b[name]
    assert a["feed"] != b["feed"]
    light = a["light"] != b["light"]
    assert light != (a["motion"] != b["motion"])
    if light:
        assert (a["light"], b["light"]) == ("estable", "descenso")
    else:
        assert (a["motion"], b["motion"]) == (0, 1)
    start = round(a["start"] * 30)
    hs = [sha256(), sha256()]
    signed = []
    magnitude = []
    coverage = []
    for idx, (x, y) in enumerate(zip(decode(a), decode(b), strict=True)):
        hs[0].update(x.tobytes())
        hs[1].update(y.tobytes())
        # 19 muestras a 0,5 s de distancia. Comparación global, sin atribuir al pulpejo.
        f = idx - start
        if f < 15 or f > 285 or f % 15:
            continue
        n = 2 * x.shape[0] // 3
        change = y[:n].astype(np.int16) - x[:n]
        signed.append(float(change.mean()))
        magnitude.append(float(np.abs(change).mean()))
        coverage.append(float((change != 0).mean()))
    assert len(signed) == 19
    return {
        "a": a["key"],
        "b": b["key"],
        "seed": a["seed"],
        "family": a["family"],
        "case": a["case"],
        "crf": a["crf"],
        "axis": "light" if light else "motion",
        "fixed": a["motion"] if light else a["light"],
        "meanSignedY": sum(signed) / 19,
        "meanAbsY": sum(magnitude) / 19,
        "changedY": sum(coverage) / 19,
        "sameMovie": hs[0].digest() == hs[1].digest(),
    }, [h.hexdigest() for h in hs]


def effects(checks):
    from concurrent.futures import ProcessPoolExecutor
    from statistics import median

    groups = defaultdict(list)
    for seeds in GROUPS.values():
        for seed in seeds:
            for r in json.loads((ROOT / f"meta/{seed}.json").read_text()):
                groups[seed, r["family"], r["case"], r["crf"]].append(r)
    assert len(groups) == 480
    effects = []
    hashes = {}
    with ProcessPoolExecutor(3) as pool:
        for result, digests in pool.map(intervention, groups.values()):
            effects.append(result)
            hashes[result["a"]], hashes[result["b"]] = digests
    assert len(hashes) == 960
    for p in checks:
        d = hashes[p["key"]]
        assert p["sameMovie"] == (d == hashes[p["control"]])
        if p["sameMovie"]:
            assert d == p["identicalYUV"]
    stats = {}
    for axis in ("light", "motion"):
        rows = [e for e in effects if e["axis"] == axis]
        stats[axis] = {
            "n": len(rows),
            "hands": len({e["seed"] for e in rows}),
            "identical": sum(e["sameMovie"] for e in rows),
            "negative": sum(e["meanSignedY"] < 0 for e in rows),
            **{
                k: median(e[k] for e in rows)
                for k in ("meanSignedY", "meanAbsY", "changedY")
            },
        }
    return {
        "summary": stats,
        "pairs": effects,
        "uniqueYUV": len(set(hashes.values())),
        "proof": sha256(
            "".join(k + hashes[k] for k in sorted(hashes)).encode()
        ).hexdigest(),
    }


def first_visible(a, b, details=None):
    """Comparar YUV por cuadro hasta la primera diferencia en un par de películas."""
    import numpy as np

    assert a["T"] and b["case"] == "detenida" and a["start"] == b["start"]
    assert a["feed"] != b["feed"]
    start = round(a["start"] * 30)
    h = sha256()
    first = None
    hit = round(30 * a["T"])
    block = []
    for i, (x, y) in enumerate(zip(decode(a), decode(b), strict=True)):
        assert x.shape == y.shape
        frame = i - start
        if first is None:
            if np.array_equal(x, y):
                h.update(x.tobytes())
            else:
                assert a["sha"] != b["sha"]
                first = frame
        if hit <= frame < hit + 15:
            block.append(np.abs(x.astype(np.int16) - y))
            if frame == hit + 14 and details is not None:
                details.update(contrast(block))
        if first is not None and frame >= hit + 14:
            return first, None
    return None, h.hexdigest()


def pixels():
    assert audit() == json.loads((HERE / "Banco442b.json").read_text())
    checks = []
    for seeds in GROUPS.values():
        for seed in seeds:
            rs = json.loads((ROOT / f"meta/{seed}.json").read_text())
            groups = defaultdict(dict)
            for r in rs:
                if r["case"] == "nula":
                    continue
                idx = tuple(r[k] for k in ("seed", "family", "light", "motion", "crf"))
                groups[idx][r["case"]] = r
            assert len(groups) == 8
            for group in groups.values():
                a = group["llega"]
                b = group["detenida"]
                after = {}
                first, digest = first_visible(a, b, after)
                assert after
                hit = round(a["T"] * 30)
                assert first is None or first >= 0
                checks.append(
                    {
                        "key": a["key"],
                        "control": b["key"],
                        "T": a["T"],
                        "crf": a["crf"],
                        "seed": seed,
                        "family": a["family"],
                        "light": a["light"],
                        "motion": a["motion"],
                        "contrast": a["contrast"],
                        "glove": a["glove"],
                        "limit": b["limit"],
                        "sameFile": a["sha"] == b["sha"],
                        "sameMovie": first is None,
                        "sameThroughT90": first is None or first > hit,
                        "sameThroughT90Half": first is None or first > hit + 15,
                        "sameThroughT90One": first is None or first > hit + 30,
                        "sameThrough8": first is None or first > 240,
                        "sameThroughWindow": first is None or first > 297,
                        "firstDifferentFrame": first,
                        "identicalYUV": digest,
                        "afterT90": after,
                    }
                )
            print(len(checks), flush=True)
    assert len(checks) == 384

    def summary(rows):
        return {
            "n": len(rows),
            "hands": len({r["seed"] for r in rows}),
            **{k: sum(r[k] for r in rows) for k in rows[0] if k.startswith("same")},
        }

    report = {"all": summary(checks)}
    windows = {"all": evidence(checks)}
    for name, (lo, hi) in RANGES.items():
        sub = [r for r in checks if lo <= r["T"] < hi]
        assert len(sub) == 96 and len({r["seed"] for r in sub}) == 12
        windows[name] = evidence(sub)
        report[name] = {
            "all": summary(sub),
            "crf": {
                str(c): summary([r for r in sub if r["crf"] == c]) for c in (18, 28)
            },
        }
        assert all(row["n"] == 48 for row in report[name]["crf"].values())
    for k in ("crf", "family", "light", "motion", "contrast", "limit", "glove"):
        report[k] = {
            str(v): summary([r for r in checks if r[k] == v])
            for v in sorted({r[k] for r in checks})
        }
    (HERE / "Pixeles442b.json").write_text(
        json.dumps(
            {
                "summary": report,
                "pairs": checks,
                "afterT90": windows,
                "interventions": effects(checks),
            },
            allow_nan=False,
            indent=1,
        )
        + "\n"
    )
    print(report["crf"])


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Se requieren aserciones")
    pixels()
