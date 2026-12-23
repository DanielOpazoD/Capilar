"""Auditoría del generador y del cálculo de contrastes con predicciones ficticias."""

import json
import unittest
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product

from banco390 import GROUPS, ROOT, design, verify_identity
from contrastes390 import FACTORS, HERE, check, compare, score


def fake():
    """Cruces perfectos salvo ante luz descendente junto con H.264 fuerte."""
    rows = []
    for tag, seeds in GROUPS.items():
        for seed in seeds:
            _, t, limit, *_ = design(seed)
            for case in ("llega", "detenida", "nula"):
                families = ("nula",) if case == "nula" else FACTORS["family"]
                for f, light, motion, crf in product(
                    families, *list(FACTORS.values())[1:]
                ):
                    show = case == "llega" and not (light == "descenso" and crf == "28")
                    rows.append(
                        {
                            "key": str(len(rows)),
                            "seed": str(seed),
                            "tag": tag,
                            "family": f,
                            "case": case,
                            "T": str(t) if case == "llega" else "",
                            "light": light,
                            "motion": motion,
                            "crf": crf,
                            "limit": str(1 - limit) if case == "detenida" else "",
                            "start": "2",
                            "anterior_t": "",
                            "anterior_side": "",
                            "anterior_at": "",
                            "final_t": str(t) if show else "",
                            "final_at": "12" if show else "",
                            "final_side": ("1" if t >= 8 else "-1") if show else "",
                        }
                    )
    return rows


class Test390(unittest.TestCase):
    def test_schedule(self):
        rr = [design(s) for seeds in GROUPS.values() for s in seeds]
        self.assertEqual(len({r[1] for r in rr}), 24)
        self.assertEqual(sum(6 <= r[1] < 8 for r in rr), 16)
        self.assertEqual(sum(8 <= r[1] < 10 for r in rr), 8)
        self.assertEqual(
            Counter(r[2] for r in rr), {x: 6 for x in (0.12, 0.11, 0.105, 0.101)}
        )
        self.assertEqual(Counter(r[3] for r in rr), {1.1: 12, 2.65: 12})

    def test_missing(self):
        rows = fake()
        with self.assertRaises(AssertionError):
            check(rows[:-1])
        with self.assertRaises(AssertionError):
            check(rows[:-1] + [rows[0]])

    def test_replaced(self):
        rows = fake()
        rows[0]["T"] = "7.8"
        with self.assertRaises(AssertionError):
            check(rows)

    def test_definition(self):
        first = fake()[0]
        self.assertEqual(score(first, "final")["joint"], 1)
        self.assertEqual(score(dict(first, final_t="6.5"), "final")["joint"], 0)
        self.assertEqual(score(dict(first, final_at="7.99"), "final"), {"early": 1})
        self.assertEqual(score(dict(first, T=""), "final"), {"controlFP": 1})
        self.assertEqual(
            score(dict(first, T="8.0", final_side="1", final_t=""), "final")["useful"],
            1,
        )

    def test_effect(self):
        r = compare(fake())
        self.assertEqual(r["events"]["light"]["final"]["joint"]["pp"], -50)
        self.assertEqual(r["events"]["motion"]["final"]["joint"]["pp"], 0)
        self.assertEqual(r["events"]["light*crf"]["final"]["joint"]["pp"], -100)
        self.assertEqual(
            r["events"]["light*crf"]["final"]["joint"]["interval"], [-100, -100]
        )
        self.assertEqual(r["target"]["family"]["final"]["common"]["n"], 96)
        self.assertEqual(r["target"]["family"]["final"]["commonBothModels"]["n"], 0)
        self.assertEqual(r["events"]["light"]["final"]["joint"]["counts"], [192, 96])
        self.assertEqual(r["nulls"]["motion"]["blocks"], 96)


def audit():
    """Solo metadatos físicos y bytes de las películas. Ninguna salida del lector."""
    verify_identity()
    rr = []
    for tag, seeds in GROUPS.items():
        for seed in seeds:
            m = json.loads((ROOT / f"meta/{seed}.json").read_text())
            assert len({(r["start"], r["contrast"], r["glove"]) for r in m}) == 1
            assert len({r["raw"] for r in m}) == 5
            assert len({r["feed"] for r in m}) == 20
            trajectories = defaultdict(list)
            exposures = defaultdict(list)
            for r in m:
                assert (
                    r["sha"]
                    == sha256(
                        (ROOT / "clips" / (r["key"] + ".mp4")).read_bytes()
                    ).hexdigest()
                )
                trajectories[r["family"], r["case"]].append(r)
                exposures[r["family"], r["case"], r["motion"], r["light"]].append(r)
            for traj in trajectories.values():
                assert len({(r["raw"], tuple(r["latent"])) for r in traj}) == 1
            for pair in exposures.values():
                assert {r["crf"] for r in pair} == {18, 28}
                assert len({r["feed"] for r in pair}) == 1
                if pair[0]["motion"] == 0 and pair[0]["light"] == "estable":
                    assert pair[0]["raw"] == pair[0]["feed"]
            rr += [dict(r, tag=tag) for r in m]
    check([{k: ("" if v is None else str(v)) for k, v in r.items()} for r in rr])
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
        (HERE / "Banco390.json").write_text(
            json.dumps(audit(), indent=2, allow_nan=False) + "\n"
        )
    else:
        unittest.main()
