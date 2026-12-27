"""Auditoría emparejada del segundo banco. Sin acceso a las decisiones del lector."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np

from frontera218 import GROUPS, ROOT, SEEDS, base, init

HERE = Path(__file__).resolve().parent
read = base.core.read
write = base.core.atomic


def check(rows):
    import auditar as original

    assert original.ROOT == ROOT / "frontera"
    native = rows["frontera"]
    seed = native[0]["seed"]
    item = original.check(seed, native)
    first = item.pop("first")
    shape = next(base.series("reto", seed))[1].rest.shape
    for clip, r in zip(item["clips"], native, strict=True):
        rgb = (base.ROOT / "rgb" / (r["key"] + ".sha256")).read_text().strip()
        assert rgb == f"SHA256={r['rgbSHA']}"
        clip.pop("sha")
        clip["rgb"] = r["rgbSHA"]
    item["copies"] = {}
    for g, crf in GROUPS.items():
        subset = rows[g]
        files = [ROOT / g / "reto/clips" / (r["key"] + ".mp4") for r in subset]
        for r, take, path in zip(native, subset, files, strict=True):
            assert take == dict(r, sha=base.core.digest(path), crf=crf or r["crf"])
        changes = (
            first
            if g == "frontera"
            else original.decode(files, shape, item["k0"] + 301)
        )
        item["copies"][g] = {
            "crf": subset[0]["crf"],
            "sha": [r["sha"] for r in subset],
            "first": changes,
        }
    return item


def validate(scenes):
    assert [s["seed"] for s in scenes] == list(SEEDS)
    assert sorted(int((s["T"] - 1) * 32 / 7) for s in scenes) == list(range(32))
    assert (
        len(
            {
                (s["camera"], s["tissue"], s["arm"], int((s["T"] - 1) * 2 / 7))
                for s in scenes
            }
        )
        == 32
    )
    assert len({c["key"] for s in scenes for c in s["clips"]}) == 128
    digests = {}
    for s in scenes:
        assert s["camera"] in ("examen", "replica") and s["tissue"] in (1, 3.25)
        assert s["arm"] in ("limpio", "luz", "movimiento", "ambos")
        assert -1e-7 <= (s["cross"] - s["k0"]) / 30 - s["T"] <= 1 / 30 + 1e-6
        assert abs(s["at"] - 0.1) < 1e-8
        clips = s["clips"]
        assert (
            len(clips) == 4 and clips[0]["fork"] is None and clips[0]["terminal"] <= 0.1
        )
        for j, clip in enumerate(clips):
            assert len(bytes.fromhex(clip["rgb"])) == 32
            if j:
                assert s["k0"] < clip["fork"] <= s["cross"]
                assert abs(clip["terminal"] - (0, 0.15, 0.115, 0.102)[j]) < 1e-8
        copies = s["copies"]
        assert set(copies) == set(GROUPS)
        assert copies["fina"]["crf"] == 17 and copies["fuerte"]["crf"] == 35
        if copies["frontera"]["crf"] == 17:
            assert copies["frontera"] == copies["fina"]
        for v in copies.values():
            for d in v["sha"]:
                assert (
                    len(bytes.fromhex(d)) == 32
                    and digests.setdefault(d, s["seed"]) == s["seed"]
                )
            for a, b in combinations(range(4), 2):
                f = v["first"][f"{a}{b}"]
                fork = min(
                    c["fork"] for c in (clips[a], clips[b]) if c["fork"] is not None
                )
                assert f is None or fork <= f <= s["k0"] + 300
                if v["sha"][a] == v["sha"][b]:
                    assert f is None
    return {
        "hands": len(scenes),
        "films": len(scenes) * 12,
        "firstBeforeFork": 0,
        "distinctRGB": len({c["rgb"] for s in scenes for c in s["clips"]}),
        "nativeCRF": dict(Counter(str(s["copies"]["frontera"]["crf"]) for s in scenes)),
        "distinctMP4": len(digests),
        "maxDelay": max((s["cross"] - s["k0"]) / 30 - s["T"] for s in scenes),
        "maxDeficitErrorAtT": max(abs(s["at"] - 0.1) for s in scenes),
    }


def profiles(rows, scenes):
    reasons = []
    for i, r in enumerate(rows):
        s = scenes[i // 4]
        assert s["clips"][i % 4]["key"] == r["key"]
        with np.load(ROOT / r["folder"] / "registro" / (r["key"] + ".npz")) as z:
            assert (
                z["digest"].item() == r["sha"] == s["copies"][r["folder"]]["sha"][i % 4]
            )
            reason = z["reason"].item()
            if reason == "ok":
                assert z["raw"].shape == (39, 150, 4) and z["x"].shape == (38, 244)
                assert all(np.isfinite(z[c]).all() for c in ("raw", "onset", "x"))
                assert {"g", "h"}.issubset(z.files)
            else:
                assert reason in ("geometría", "sin seguimiento")
            reasons.append(reason)
    return reasons


def main():
    if not __debug__:
        raise RuntimeError("Ejecutar sin -O")
    data = {g: read(ROOT / g / "Manifiesto.json") for g in GROUPS}
    assert all(len(a) == 128 for a in data.values())
    packs = [{g: a[i : i + 4] for g, a in data.items()} for i in range(0, 128, 4)]
    with ProcessPoolExecutor(3, initializer=init) as pool:
        scenes = list(pool.map(check, packs))
    meta = validate(scenes)
    write(HERE / "Escenas.json", scenes)
    summary = {}
    hashes = {}
    shared = set(SEEDS)
    for g, rows in data.items():
        states = profiles([dict(r, folder=g) for r in rows], scenes)
        write(HERE / f"Registro-{g}.json", states)
        rejects = set()
        for r, reason in zip(rows, states, strict=True):
            assert hashes.setdefault(r["sha"], reason) == reason
            if reason != "ok":
                rejects.add(r["seed"])
        summary[g] = {
            "reasons": dict(Counter(states)),
            "complete": len(SEEDS) - len(rejects),
            "registeredBySlot": [states[j::4].count("ok") for j in range(4)],
        }
        shared.difference_update(rejects)
    summary["completeAllThree"] = len(shared)
    meta["registration"] = summary
    write(HERE / "Integridad.json", meta)
    print(meta)


if __name__ == "__main__":
    main()
