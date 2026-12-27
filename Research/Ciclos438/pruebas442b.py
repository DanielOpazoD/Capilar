"""Integridad del diseño de 442 y de las 960 películas, antes de abrir la prueba."""

import json
import unittest
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path

from banco442 import GROUPS, ROOT, design, factors, verify_identity

HERE = Path(__file__).resolve().parent
CONDITIONS = tuple(product(("estable", "descenso"), (0, 1), (18, 28)))
RANGES = {"fast": (2, 6), "middle": (6, 7), "target": (7, 8), "late": (8, 8.51)}
CASES = (
    ("hill", "llega"),
    ("hill", "detenida"),
    ("doble", "llega"),
    ("doble", "detenida"),
    ("nula", "nula"),
)


def assignments(seed):
    return ((fc, k) for fc in CASES for k in factors(seed, fc[0]))


def check(rows):
    expected = {}
    for tag, seeds in GROUPS.items():
        for seed in seeds:
            _, goal, floor, _, _ = design(seed)
            for (family, case), (light, motion, crf) in assignments(seed):
                expected[(tag, seed, family, case, light, motion, crf)] = (goal, floor)
    keys = set()
    for r in rows:
        ix = (
            r["tag"],
            int(r["seed"]),
            r["family"],
            r["case"],
            r["light"],
            int(r["motion"]),
            int(r["crf"]),
        )
        assert ix in expected
        t, limit = expected.pop(ix)
        assert r["key"] not in keys
        keys.add(r["key"])
        if r["case"] == "llega":
            assert abs(float(r["T"]) - t) < 1e-6
        else:
            assert not r["T"]
        if r["case"] == "detenida":
            assert abs(1.0 - float(r["limit"]) - limit) < 1e-6
        else:
            assert not r["limit"]
    assert not expected and len(keys) == 960


def simulate():
    for tag, seeds in GROUPS.items():
        for s in seeds:
            _, t, limit, _, _ = design(s)
            for (family, case), (l, m, c) in assignments(s):
                yield {
                    "tag": tag,
                    "seed": s,
                    "key": f"{s}-{family}-{case}-{l}-{m}-{c}",
                    "family": family,
                    "case": case,
                    "light": l,
                    "motion": m,
                    "crf": c,
                    "T": t if case == "llega" else None,
                    "limit": 1 - limit if case == "detenida" else None,
                }


class Tests(unittest.TestCase):
    def test_contrast(self):
        import numpy as np

        from pixeles442b import contrast

        d = np.zeros((15, 6, 4), dtype=np.int16)
        d[0, 1, 0] = 2
        d[-1, -1, -1] = 255
        q = contrast(d)
        self.assertEqual(q["peak"], 255)
        self.assertEqual(q["frames"], 2)
        self.assertAlmostEqual(q["meanY"], 2 / (15 * 4 * 4))
        self.assertAlmostEqual(q["meanUV"], 255 / (15 * 2 * 4))
        self.assertAlmostEqual(q["changedY"], 1 / (15 * 4 * 4))
        self.assertAlmostEqual(q["changedUV"], 1 / (15 * 2 * 4))

    def test_persistence(self):
        import numpy as np

        from pixeles442b import contrast

        d = np.zeros((15, 6, 4), dtype=np.int16)
        d[:8, 0, 0] = 4
        d[:7, 0, 1] = 5
        d[:, 1, 0] = 3
        d[:2, 1, 1] = 8
        d[:, -1, -1] = 255
        q = contrast(d)
        self.assertEqual(q["persistentY4"], 1 / 16)
        self.assertEqual(q["persistentY2"], 2 / 16)
        self.assertEqual(q["briefY4"], 1 / 16)
        reordered = contrast(d[::-1])
        self.assertEqual(q["persistentY2"], reordered["persistentY2"])

    def test_evidence(self):
        from pixeles442b import evidence

        rows = [
            {
                "seed": 1,
                "family": "hill",
                "light": "estable",
                "motion": 0,
                "crf": crf,
                "afterT90": {
                    k: int(crf == 18)
                    for k in (
                        "frames",
                        "meanY",
                        "meanUV",
                        "changedY",
                        "changedUV",
                        "peak",
                        "persistentY2",
                        "persistentY4",
                        "briefY4",
                    )
                },
            }
            for crf in (18, 28)
        ]
        q = evidence(rows)
        self.assertEqual(q["peak"]["lost"], 1)
        self.assertEqual(q["frames"]["median28"], 0)
        self.assertEqual(q["meanUV"]["gained"], 0)
        with self.assertRaises(AssertionError):
            evidence(rows[:1])

    @unittest.skipUnless(
        (HERE / "Pixeles442b.json").exists(),
        "Ejecutar después de comparar las imágenes",
    )
    def test_pixels(self):
        report = json.loads((HERE / "Pixeles442b.json").read_text())
        pairs = report["pairs"]
        self.assertEqual(len(pairs), 384)
        self.assertEqual(len({r[k] for k in ("key", "control") for r in pairs}), 768)
        for row in pairs:
            first = row["firstDifferentFrame"]
            self.assertEqual(row["sameMovie"], first is None)
            self.assertEqual(row["sameMovie"], bool(row["identicalYUV"]))
            self.assertTrue(not row["sameFile"] or row["sameMovie"])
            hit = round(row["T"] * 30)
            period = row["afterT90"]
            self.assertEqual(period["peak"] == 0, period["frames"] == 0)
            self.assertTrue(0 <= period["persistentY4"] <= period["persistentY2"] <= 1)
            self.assertLessEqual(period["persistentY4"] + period["briefY4"], 1 + 1e-12)
            if period["frames"] < 8:
                self.assertEqual(period["persistentY2"], 0)
            if first is None or first >= hit + 15:
                self.assertEqual(period["frames"], 0)
            elif first >= hit:
                self.assertGreater(period["frames"], 0)
                self.assertLessEqual(period["frames"], hit + 15 - first)
            for name, frame in [
                ("T90", hit),
                ("T90Half", hit + 15),
                ("T90One", hit + 30),
                ("8", 240),
                ("Window", 297),
            ]:
                self.assertEqual(
                    row["sameThrough" + name], first is None or first > frame
                )
        for quality in (18, 28):
            sub = [r for r in pairs if r["crf"] == quality]
            self.assertEqual(len(sub), 192)
            for key in [k for k in sub[0] if k.startswith("same")]:
                self.assertEqual(
                    report["summary"]["crf"][str(quality)][key],
                    sum(r[key] for r in sub),
                )

    @unittest.skipUnless(
        (HERE / "Banco442b.json").exists() and (HERE / "Pixeles442b.json").exists(),
        "Ejecutar después de ambas auditorías",
    )
    def test_duplicate_identity(self):
        bank = json.loads((HERE / "Banco442b.json").read_text())
        pairs = json.loads((HERE / "Pixeles442b.json").read_text())["pairs"]
        mp4 = {
            frozenset(r["key"] for r in record["scenes"])
            for record in bank["duplicates"]
        }
        self.assertEqual(bank["unique"] + sum(len(g) - 1 for g in mp4), bank["n"])
        visual = {frozenset((r["key"], r["control"])) for r in pairs if r["sameFile"]}
        self.assertEqual(visual, mp4)
        self.assertEqual(len(pairs), bank["cases"]["llega"])
        self.assertEqual(len(pairs), bank["cases"]["detenida"])

    @unittest.skipUnless(
        (HERE / "Pixeles442b.json").exists(), "Requiere la auditoría YUV"
    )
    def test_intervention_pixels(self):
        data = json.loads((HERE / "Pixeles442b.json").read_text())["interventions"]
        pairs = data["pairs"]
        self.assertEqual(len(pairs), 480)
        self.assertEqual(len({x[k] for x in pairs for k in ("a", "b")}), 960)
        self.assertEqual(
            Counter(x["axis"] for x in pairs), {"light": 192, "motion": 288}
        )
        for axis in ("light", "motion"):
            rows = [x for x in pairs if x["axis"] == axis]
            self.assertEqual(
                sum(x["sameMovie"] for x in rows), data["summary"][axis]["identical"]
            )
            self.assertEqual(
                sum(x["meanSignedY"] < 0 for x in rows),
                data["summary"][axis]["negative"],
            )
            for x in rows:
                self.assertTrue(0 <= x["changedY"] <= 1)
                self.assertLessEqual(abs(x["meanSignedY"]), x["meanAbsY"] + 1e-9)
            self.assertEqual(len({x["seed"] for x in rows if x["case"] == "llega"}), 24)

    def test_intervention_isolation(self):
        from unittest.mock import patch

        import numpy as np

        import pixeles442b

        a = {
            "seed": 1,
            "family": "hill",
            "case": "llega",
            "crf": 18,
            "raw": "x",
            "start": 0,
            "latent": [],
            "feed": "p",
            "key": "a",
            "motion": 0,
            "light": "estable",
        }
        b = dict(a, feed="q", key="b", light="descenso")

        def frames(row):
            for i in range(301):
                yield np.full(
                    (6, 4), 7 if row["key"] == "a" or i == 0 else 4, dtype=np.uint8
                )

        with patch.object(pixeles442b, "decode", frames):
            result, _ = pixeles442b.intervention((a, b))
            self.assertEqual(result["meanSignedY"], -3)
            self.assertEqual(result["meanAbsY"], 3)
            self.assertEqual(result["changedY"], 1)
            for change in (
                {"motion": 1},
                {"raw": "other"},
                {"crf": 28},
                {"light": "estable"},
            ):
                with self.assertRaises(AssertionError):
                    pixeles442b.intervention((a, dict(b, **change)))

    def test_cross_stream_overlap(self):
        from tempfile import TemporaryDirectory

        a = {"seed": 1, "key": "a", "sha": "a-mp4", "raw": "a-raw", "feed": "a-feed"}
        b = {"seed": 2, "key": "b", "sha": "b-mp4", "raw": "b-raw", "feed": "b-feed"}
        with TemporaryDirectory() as folder:
            meta = Path(folder) / "meta"
            meta.mkdir()
            path = meta / "2.json"
            path.write_text(json.dumps([b]))
            self.assertEqual(independent([a], Path(folder), [2], 1)["n"], 1)
            for key, source in (
                ("key", "key"),
                ("sha", "sha"),
                ("raw", "feed"),
                ("feed", "raw"),
            ):
                path.write_text(json.dumps([{**b, key: a[source]}]))
                with self.assertRaises(AssertionError):
                    independent([a], Path(folder), [2], 1)

    def test_cache(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        import banco442

        with (
            TemporaryDirectory() as directory,
            patch.dict(banco442._fingerprints, clear=True),
        ):
            path = Path(directory) / "reference"
            path.write_bytes(b"abc")
            self.assertEqual(banco442.digest_cached(path), sha256(b"abc").hexdigest())
            self.assertEqual(banco442.digest_cached(path), sha256(b"abc").hexdigest())
            other = path.with_suffix(".new")
            other.write_bytes(b"xyz")
            other.replace(path)
            self.assertEqual(banco442.digest_cached(path), sha256(b"xyz").hexdigest())
            path.write_bytes(b"delta")
            self.assertEqual(banco442.digest_cached(path), sha256(b"delta").hexdigest())
            path.unlink()
            with self.assertRaises(FileNotFoundError):
                banco442.digest_cached(path)

    def test_enriched_schedule(self):
        import runpy

        prior_code = runpy.run_path(str(HERE.parent / "Ciclos432" / "banco436.py"))
        for tag, seeds in GROUPS.items():
            prior = prior_code["GROUPS"][tag]
            self.assertTrue(set(seeds).isdisjoint(prior))
            for seed, old in zip(seeds, prior, strict=True):
                new, original = design(seed), prior_code["design"](old)
                self.assertEqual(new, original)
                self.assertNotEqual(factors(seed, "hill"), prior_code["factors"](old))

    def test_schedule(self):
        times = [design(s)[1] for v in GROUPS.values() for s in v]
        self.assertEqual(len(set(times)), 48)
        self.assertEqual((min(times), max(times)), (2.0, 8.5))
        self.assertEqual(sum(x < 8 for x in times), 36)
        self.assertIn(8.0, times)
        self.assertEqual(sum(abs(t - 8) < 0.21 for t in times), 13)
        for t in times:
            self.assertAlmostEqual(t * 30, round(t * 30))

    def test_balance(self):
        for seeds in GROUPS.values():
            self.assertEqual(
                Counter(design(s)[2] for s in seeds),
                {v: 6 for v in (0.101, 0.105, 0.11, 0.12)},
            )
            for low, high in RANGES.values():
                u = [s for s in seeds if low <= design(s)[1] < high]
                self.assertEqual(len(u), 6)
                self.assertEqual(
                    sorted(Counter(design(s)[2] for s in u).values()), [1, 1, 2, 2]
                )
                self.assertEqual(Counter(design(s)[3] for s in u), {1.1: 3, 2.65: 3})
                self.assertEqual(
                    Counter(k for s in u for _, k in assignments(s)),
                    {k: 15 for k in CONDITIONS},
                )
        for low, high in RANGES.values():
            u = [
                s
                for seeds in GROUPS.values()
                for s in seeds
                if low <= design(s)[1] < high
            ]
            self.assertEqual(
                Counter(design(s)[2] for s in u),
                {v: 3 for v in (0.101, 0.105, 0.11, 0.12)},
            )
        for limit in (0.101, 0.105, 0.11, 0.12):
            u = [s for group in GROUPS.values() for s in group if design(s)[2] == limit]
            self.assertEqual(
                Counter(
                    k
                    for s in u
                    for family in ("hill", "doble")
                    for k in factors(s, family)
                ),
                {k: 12 for k in CONDITIONS},
            )

    def test_orthogonal(self):
        for group in GROUPS.values():
            for seed in group:
                self.assertEqual(
                    Counter([*factors(seed, "hill"), *factors(seed, "doble")]),
                    Counter(CONDITIONS),
                )
                for family in ("hill", "doble", "nula"):
                    conditions = factors(seed, family)
                    self.assertEqual(len(set(conditions)), 4)
                    self.assertEqual(
                        sorted(len({x[i] for x in conditions}) for i in (0, 1)), [1, 2]
                    )
                    for crf in (18, 28):
                        a, b = [x for x in conditions if x[2] == crf]
                        self.assertEqual(
                            sum(x != y for x, y in zip(a, b, strict=True)), 1
                        )

    def test_intervention_balance(self):
        def light(s):
            return len({x[0] for x in factors(s, "hill")}) == 2

        for group in GROUPS.values():
            for lo, hi in RANGES.values():
                u = [s for s in group if lo <= design(s)[1] < hi]
                self.assertEqual(Counter(light(s) for s in u), {True: 3, False: 3})
        for limit in (0.101, 0.105, 0.11, 0.12):
            u = [s for group in GROUPS.values() for s in group if design(s)[2] == limit]
            self.assertEqual(Counter(light(s) for s in u), {True: 6, False: 6})

    def test_design_overlap(self):
        for low, high in RANGES.values():
            u = [
                s
                for seeds in GROUPS.values()
                for s in seeds
                if low <= design(s)[1] < high
            ]
            self.assertEqual(len({design(s)[1] for s in u}), 12)
            for family in ("hill", "doble", "nula"):
                self.assertEqual(
                    Counter(k for s in u for k in factors(s, family)),
                    {k: 6 for k in CONDITIONS},
                )
        self.assertFalse(
            set()
            .union(*GROUPS.values())
            .intersection(
                [
                    *range(30803001, 30803025),
                    *range(30903001, 30903025),
                    *range(31004001, 31004013),
                    *range(31006001, 31006013),
                ]
            )
        )

    def test_codec_hashes(self):
        pairs = []
        for seed in list(GROUPS["examen"])[:2]:
            for light, motion, crf in factors(seed, "doble"):
                pairs.append(
                    {
                        "seed": seed,
                        "light": light,
                        "motion": motion,
                        "crf": crf,
                        "feed": f"{seed}-{light}-{motion}",
                        "family": "doble",
                        "case": "detenida",
                    }
                )
        self.assertEqual(len(codec_pairs(pairs)), 4)
        with self.assertRaises(AssertionError):
            codec_pairs(pairs[:-1])
        with self.assertRaises(AssertionError):
            codec_pairs([dict(pairs[0], feed="otra")] + pairs[1:])

    def test_no_omission(self):
        rows = list(simulate())
        check(rows)
        for rr in (rows[1:], rows[1:] + [rows[-1]], rows + [rows[0]]):
            with self.assertRaises(AssertionError):
                check(rr)

    def test_no_switch(self):
        rows = list(simulate())
        for change in (
            {"T": 10},
            {"case": "detenida"},
            {"motion": 1 - rows[0]["motion"]},
            {"key": rows[-1]["key"]},
        ):
            with self.assertRaises(AssertionError):
                check([dict(rows[0], **change)] + rows[1:])


def codec_pairs(rr):
    seen = defaultdict(list)
    for r in rr:
        ix = tuple(r[k] for k in ("seed", "family", "case", "light", "motion"))
        seen[ix].append(r)
    for pair in seen.values():
        assert sorted(r["crf"] for r in pair) == [18, 28]
        assert len({r["feed"] for r in pair}) == 1
    assert len({r["feed"] for r in rr}) == len(seen)
    return seen


def independent(rr, folder, seeds, count):
    """Verifica independencia también entre huellas RGB crudas y ajustadas."""
    aux = []
    for seed in seeds:
        rows = json.loads((folder / f"meta/{seed}.json").read_text())
        assert len(rows) == count and all(r["seed"] == seed for r in rows)
        aux.extend(rows)
    for k in ("key", "seed", "sha"):
        assert {r[k] for r in rr}.isdisjoint(r[k] for r in aux)
    rgb = {r[k] for r in rr for k in ("raw", "feed")}
    assert rgb.isdisjoint(r[k] for r in aux for k in ("raw", "feed"))
    return {
        "hands": len(seeds),
        "n": len(aux),
        "proof": sha256("".join(r["key"] + r["sha"] for r in aux).encode()).hexdigest(),
    }


def historical(rr):
    old = ROOT.parents[1] / "ciclos408"
    last = ROOT.parents[1] / "ciclos414"
    return {
        "exam436": independent(
            rr,
            ROOT.parents[1] / "ciclos432" / "banco",
            (*range(31007001, 31007025), *range(31008001, 31008025)),
            20,
        ),
        "exam436R": independent(
            rr,
            ROOT.parents[1] / "ciclos432" / "bancor",
            (*range(31009001, 31009025), *range(31010001, 31010025)),
            20,
        ),
        "exam430": independent(
            rr,
            ROOT.parents[1] / "ciclos426" / "banco",
            (*range(31003001, 31003025), *range(31004101, 31004125)),
            20,
        ),
        "speed430": independent(
            rr,
            ROOT.parents[1] / "ciclos426" / "velocidad",
            range(31006001, 31006013),
            24,
        ),
        "exam424": independent(
            rr,
            ROOT.parents[1] / "ciclos420" / "banco",
            (*range(31001001, 31001025), *range(31002001, 31002025)),
            20,
        ),
        "speed424": independent(
            rr,
            ROOT.parents[1] / "ciclos420" / "velocidad",
            range(31004001, 31004013),
            24,
        ),
        "exam418": independent(
            rr,
            last / "banco",
            (*range(30901001, 30901025), *range(30902001, 30902025)),
            20,
        ),
        "training415": independent(rr, last / "trios", range(30903001, 30903025), 32),
        "speed418": independent(rr, last / "velocidad", range(30904001, 30904013), 24),
        "exam412": independent(
            rr,
            old / "banco",
            (*range(30801001, 30801025), *range(30802001, 30802025)),
            20,
        ),
        "training409": independent(rr, old / "trios", range(30803001, 30803025), 32),
        "speed412": independent(rr, old / "velocidad", range(30804001, 30804013), 24),
    }


def audit():
    """Solo metadatos físicos y bytes de las películas. Ninguna salida del lector."""
    verify_identity()
    rr = []
    for tag, seeds in GROUPS.items():
        for seed in seeds:
            m = json.loads((ROOT / f"meta/{seed}.json").read_text())
            assert len({(r["start"], r["contrast"], r["glove"]) for r in m}) == 1
            assert len({r["raw"] for r in m}) == 5
            assert len({r["feed"] for r in m}) == 10
            trajectories = defaultdict(list)
            for r in m:
                assert (
                    r["sha"]
                    == sha256(
                        (ROOT / "clips" / (r["key"] + ".mp4")).read_bytes()
                    ).hexdigest()
                )
                assert len(r["latent"]) == 38
                assert r["contrast"] == design(seed)[3]
                if r["case"] == "nula":
                    assert max(map(abs, r["latent"])) == 0
                elif r["case"] == "detenida":
                    assert abs(min(r["latent"]) + r["limit"] - 1) < 1e-6
                else:
                    assert min(r["latent"]) < 0.1
                trajectories[r["family"], r["case"]].append(r)
                if not r["motion"] and r["light"] == "estable":
                    assert r["raw"] == r["feed"]
            for traj in trajectories.values():
                assert len({(r["raw"], tuple(r["latent"])) for r in traj}) == 1
            rr += [dict(r, tag=tag) for r in m]
    check(rr)
    # Se mantienen los dos grupos de entrenamiento anteriores.
    previous = historical(rr)
    trios = previous["training415"]
    codecs = codec_pairs(rr)
    assert len(codecs) == 480
    assert {p.stem for p in (ROOT / "clips").glob("*.mp4")} == {r["key"] for r in rr}
    by_hash = defaultdict(list)
    for r in rr:
        by_hash[r["sha"]].append(r)
    duplicates = []
    for sha, group in by_hash.items():
        if len(group) == 1:
            continue
        assert len({r["seed"] for r in group}) == 1
        duplicates.append(
            {
                "sha": sha,
                "scenes": [
                    {
                        k: r[k]
                        for k in (
                            "key",
                            "feed",
                            "case",
                            "seed",
                            "T",
                            "limit",
                            "family",
                            "motion",
                            "light",
                            "crf",
                        )
                    }
                    for r in group
                ],
            }
        )
    return {
        "n": len(rr),
        "trainingVideosChecked": trios["n"],
        "trainingHandsChecked": trios["hands"],
        "trainingProof": trios["proof"],
        "previous": previous,
        "codecPairs": len(codecs),
        "design": {
            tag: {
                name: {
                    "hands": len(seeds) // 4,
                    "gloves": len(
                        {
                            r["seed"]
                            for r in rr
                            if r["tag"] == tag
                            and r["glove"]
                            and r["T"]
                            and low <= r["T"] < high
                        }
                    ),
                    "lightPairs": sum(
                        len({x[0] for x in factors(seed, "hill")}) == 2
                        for seed in seeds
                        if low <= design(seed)[1] < high
                    ),
                    "times": [
                        design(seed)[1]
                        for seed in seeds
                        if low <= design(seed)[1] < high
                    ],
                }
                for name, (low, high) in RANGES.items()
            }
            for tag, seeds in GROUPS.items()
        },
        "hands": len({r["seed"] for r in rr}),
        "glovedHands": len({r["seed"] for r in rr if r["glove"]}),
        "raw": len({r["raw"] for r in rr}),
        "feed": len({r["feed"] for r in rr}),
        "unique": len(by_hash),
        "cases": dict(Counter(r["case"] for r in rr)),
        "duplicates": duplicates,
        "proof": sha256("".join(r["key"] + r["sha"] for r in rr).encode()).hexdigest(),
    }


def full_yuv(r):
    """Hash de toda la secuencia de imágenes, incluso para controles sin evento."""
    import av

    path = ROOT / "clips" / (r["key"] + ".mp4")
    assert sha256(path.read_bytes()).hexdigest() == r["sha"]
    h = sha256()
    with av.open(str(path)) as src:
        stream = src.streams.video[0]
        stream.cctx.thread_count = 1
        assert stream.average_rate == 30
        assert stream.frames == round(r["start"] * 30) + 301
        for i, frame in enumerate(src.decode(stream)):
            assert frame.pts * frame.time_base * 30 == i
            assert frame.format.name == "yuv420p"
            h.update(frame.to_ndarray().tobytes())
        assert i + 1 == stream.frames
    return r["key"], h.hexdigest()


def complete():
    from concurrent.futures import ProcessPoolExecutor

    rows = [
        r
        for seeds in GROUPS.values()
        for seed in seeds
        for r in json.loads((ROOT / f"meta/{seed}.json").read_text())
    ]
    with ProcessPoolExecutor(2) as pool:
        fingerprints = dict(pool.map(full_yuv, rows))
    assert len(fingerprints) == len(rows) == 960
    groups = defaultdict(list)
    for key, digest in fingerprints.items():
        groups[digest].append(key)
    twins = {k: v for k, v in groups.items() if len(v) > 1}
    pairs = json.loads((HERE / "Pixeles442b.json").read_text())["pairs"]
    for row in pairs:
        a, b = fingerprints[row["key"]], fingerprints[row["control"]]
        assert row["sameMovie"] == (a == b)
        if a == b:
            assert a == row["identicalYUV"]
    return {
        "unique": len(groups),
        "twins": twins,
        "proof": sha256(
            "".join(k + h for k, h in fingerprints.items()).encode()
        ).hexdigest(),
    }


def verify_profiles():
    """Cotejar identidades y dimensiones de entrada sin examinar resultados."""
    import numpy as np

    from banco442 import cache, inputs, profiles

    result = {}
    for tag, seeds in GROUPS.items():
        source = {
            r["key"]: r["sha"]
            for seed in seeds
            for r in json.loads((ROOT / f"meta/{seed}.json").read_text())
        }
        tab = json.loads((cache(tag) / f"tabla_{tag}.json").read_text())
        assert len(source) == len(tab) == 480
        assert {r["key"]: r["sha"] for r in tab} == source
        for name in ("base", "fotos"):
            for key, h in source.items():
                assert (
                    json.loads((ROOT / name / (key + ".json")).read_text())["sha"] == h
                )
        z = profiles(tag)
        assert z["valid"].shape == (480,)
        assert z["g"].shape == z["b"].shape == (480, 38, 13)
        assert z["x"].shape == (480, 38, 33)
        assert np.isin(z["valid"], [0, 1]).all()
        for key in ("g", "b", "x"):
            assert np.isfinite(z[key][z["valid"].astype(bool)]).all()
        for x, v in inputs(tag).values():
            assert x.shape == (480, 38, 26) and v.shape == (480, 10)
            assert np.isfinite(x).all() and np.isfinite(v).all()
        result[tag] = {"n": len(source), "valid": int(z["valid"].sum())}
    return result


if __name__ == "__main__":
    import sys

    if not __debug__:
        raise ValueError("Se requieren aserciones")
    if sys.argv[1:] == ["--audit"]:
        (HERE / "Banco442b.json").write_text(
            json.dumps(audit(), indent=2, allow_nan=False) + "\n"
        )
    elif sys.argv[1:] == ["--profiles"]:
        print(json.dumps(verify_profiles(), indent=2))
    elif sys.argv[1:] == ["--full-yuv"]:
        print(json.dumps(complete(), indent=2))
    else:
        unittest.main()
