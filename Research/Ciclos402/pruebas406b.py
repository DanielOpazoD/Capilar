"""Integridad del diseño de 406 y de las 960 películas, antes de abrir la prueba."""

import json
import unittest
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path

from banco406 import GROUPS, ROOT, design, factors, verify_identity

HERE = Path(__file__).resolve().parent
CONDITIONS = tuple(product(("estable", "descenso"), (0, 1), (18, 28)))
CASES = (
    ("hill", "llega"),
    ("hill", "detenida"),
    ("doble", "llega"),
    ("doble", "detenida"),
    ("nula", "nula"),
)


def check(rows):
    expected = {}
    for tag, seeds in GROUPS.items():
        for seed in seeds:
            _, goal, floor, _, _ = design(seed)
            for (family, case), (light, motion, crf) in product(CASES, factors(seed)):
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
            for (family, case), (l, m, c) in product(CASES, factors(s)):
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
    def test_schedule(self):
        times = [design(s)[1] for v in GROUPS.values() for s in v]
        self.assertEqual(len(set(times)), 40)
        self.assertEqual((min(times), max(times)), (7.0, 8.5))
        self.assertEqual(sum(x < 8 for x in times), 24)
        self.assertIn(8.0, times)
        for t in times:
            self.assertAlmostEqual(t * 30, round(t * 30))

    def test_balance(self):
        for seeds in GROUPS.values():
            for late in (True, False):
                u = [s for s in seeds if (design(s)[1] >= 8) == late]
                self.assertEqual(len(u), 12)
                self.assertEqual(
                    Counter(design(s)[2] for s in u),
                    {v: 3 for v in (0.101, 0.105, 0.11, 0.12)},
                )
                self.assertEqual(Counter(design(s)[3] for s in u), {1.1: 6, 2.65: 6})
                self.assertEqual(
                    Counter(k for s in u for k in factors(s)),
                    {k: 6 for k in CONDITIONS},
                )
        for limit in (0.101, 0.105, 0.11, 0.12):
            u = [s for group in GROUPS.values() for s in group if design(s)[2] == limit]
            self.assertEqual(
                Counter(k for s in u for k in factors(s)), {k: 6 for k in CONDITIONS}
            )

    def test_orthogonal(self):
        for group in GROUPS.values():
            for seed in group:
                for i in range(3):
                    self.assertEqual(
                        sorted(Counter(x[i] for x in factors(seed)).values()), [2, 2]
                    )
                self.assertEqual(len({(x[0], x[1]) for x in factors(seed)}), 2)
                for j in [0, 1]:
                    self.assertEqual(len({(x[j], x[2]) for x in factors(seed)}), 4)

    def test_design_overlap(self):
        for group in GROUPS.values():
            for late in (False, True):
                u = [s for s in group if (design(s)[1] >= 8) == late]
                self.assertEqual(len({design(s)[1] for s in u}), 12)
                self.assertEqual(
                    Counter((design(s)[3], factors(s)[0][1]) for s in u),
                    {k: 3 for k in product((1.1, 2.65), (0, 1))},
                )

    def test_codec_hashes(self):
        pairs = []
        for seed in list(GROUPS["examen"])[:2]:
            for light, motion, crf in factors(seed):
                pairs.append(
                    {
                        "seed": seed,
                        "light": light,
                        "motion": motion,
                        "crf": crf,
                        "feed": f"{seed}-{motion}",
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
            {"motion": 1},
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
        "codecPairs": len(codecs),
        "design": {
            tag: {
                name: {
                    "hands": len(seeds) // 2,
                    "gloves": sum(
                        r["glove"]
                        for r in rr
                        if r["tag"] == tag
                        and r["T"]
                        and r["family"] == "hill"
                        and r["light"] == "estable"
                        and r["crf"] == 18
                        and (r["T"] >= 8) == late
                    ),
                    "times": [
                        design(seed)[1]
                        for seed in seeds
                        if (design(seed)[1] >= 8) == late
                    ],
                }
                for name, late in (("target", False), ("late", True))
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


if __name__ == "__main__":
    import sys

    if not __debug__:
        raise ValueError("Se requieren aserciones")
    if sys.argv[1:] == ["--audit"]:
        (HERE / "Banco406b.json").write_text(
            json.dumps(audit(), indent=2, allow_nan=False) + "\n"
        )
    else:
        unittest.main()
