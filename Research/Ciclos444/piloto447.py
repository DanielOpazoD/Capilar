"""Construye un piloto portátil con manos de desarrollo y sin predicciones."""

import argparse
import base64
import json
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rank(row):
    return sha256(("447/" + row["key"]).encode()).digest()


def stratify(candidates):
    """Contraste bajo y alto por banda, con balance marginal de otros factores."""
    groups = []
    for band in range(4):
        rows = [x for x in candidates if x["band"] == band]
        groups.append(
            [
                pair
                for pair in combinations(rows, 2)
                if pair[0]["contrast"] != pair[1]["contrast"]
                and (
                    band > 0
                    or min(r["T"] for r in pair) < 3 <= max(r["T"] for r in pair)
                )
            ]
        )

    def imbalance(pairs):
        rows = sum(pairs, ())
        factors = ("family", "glove", "light", "crf", "motion")
        total = sum(abs(sum(x[k] == rows[0][k] for x in rows) - 4) for k in factors)
        within = sum(a[k] == b[k] for a, b in pairs for k in factors)
        return total, within

    return min(product(*groups), key=imbalance)


def select(pool):
    """12 escenas sin vecino y seis pares. Sin ordenar por aciertos del modelo."""
    # Un MP4 idéntico con etiquetas incompatibles no sirve para el piloto.
    frequencies = Counter(r["sha"] for r in pool)
    omitted = {r["seed"] for r in pool if frequencies[r["sha"]] > 1}
    pool = sorted((r for r in pool if r["seed"] not in omitted), key=rank)
    used, primary, challenge = set(), [], []

    def choose(case, predicate, paired):
        candidate = next(
            (
                x
                for x in pool
                if x["seed"] not in used
                and x["case"] == case
                and not x["neighbor"]
                and predicate(x)
            ),
            None,
        )
        if candidate is None:
            raise ValueError(f"No hay manos elegibles para {case}")
        used.add(candidate["seed"])
        primary.append(candidate)
        if paired:
            matches = [
                r for r in pool if r["neighbor"] and r["pair"] == candidate["pair"]
            ]
            if len(matches) != 1:
                raise ValueError("Par incompleto o duplicado")
            mate = matches[0]
            for key in (
                "seed",
                "case",
                "T",
                "limit",
                "start",
                "recovery",
                "crf",
                "light",
                "motion",
                "contrast",
                "glove",
                "family",
                "target",
            ):
                if candidate[key] != mate[key]:
                    raise ValueError(f"El par cambia {key}")
            challenge.append(mate)

    def controls(case):
        options = [
            r
            for r in pool
            if r["seed"] not in used and not r["neighbor"] and r["case"] == case
        ]

        def balance(pair):
            a, b = pair
            return sum(
                a[k] == b[k] for k in ("glove", "crf", "light", "motion", "family")
            )

        candidates = (
            (a, b)
            for a, b in combinations(options, 2)
            if a["contrast"] != b["contrast"]
            and (case == "nula" or {a["limit"], b["limit"]} == {0.70, 0.895})
        )
        for x in min(candidates, key=balance):
            paired = x["limit"] == 0.895 if case == "detenida" else x["contrast"] == 1.1
            choose(case, lambda r, key=x["key"]: r["key"] == key, paired)

    controls("detenida")
    eligible = [
        r
        for r in pool
        if r["seed"] not in used and not r["neighbor"] and r["case"] == "llega"
    ]
    for band, pair in enumerate(stratify(eligible)):
        for x in pair:
            challenge_low = band % 2 == 0
            choose(
                "llega",
                lambda r, key=x["key"]: r["key"] == key,
                (x["contrast"] == 1.1) == challenge_low,
            )
    controls("nula")
    return primary + challenge


def build(root, seeds, target):
    pool = []
    for seed in seeds:
        rows = json.loads((root / f"meta/{seed}.json").read_text())
        if len(rows) != 6 or any(r["seed"] != seed for r in rows):
            raise ValueError("Banco de desarrollo incompleto")
        pool.extend(rows)
    items = select(pool)
    if len({r["key"] for r in items}) != 18:
        raise ValueError("Videoclips duplicados")
    clips = []
    for r in items:
        data = (root / "clips" / (r["key"] + ".mp4")).read_bytes()
        if sha256(data).hexdigest() != r["sha"]:
            raise ValueError("Video distinto al registro del banco")
        recovery = r["recovery"]
        if r["case"] == "nula":
            if recovery is not None:
                raise ValueError("Curva asignada a un nulo")
        elif len(recovery) != 301:
            raise ValueError("Curva incompleta")
        if r["crossings"]["90.0"] != r["T"]:
            raise ValueError("Referencia incoherente")
        meta = {
            k: r[k]
            for k in (
                "key",
                "pair",
                "neighbor",
                "case",
                "T",
                "start",
                "limit",
                "recovery",
                "crossings",
            )
        }
        meta["src"] = "data:video/mp4;base64," + base64.b64encode(data).decode("ascii")
        clips.append(meta)
    layout = (HERE / "piloto447.html.in").read_text()
    js = (HERE / "piloto447.js").read_text()
    payload = json.dumps(clips, allow_nan=False, separators=(",", ":")).replace(
        "<", r"\u003c"
    )
    target.write_text(layout.replace("__SCRIPT__", js).replace("__CLIPS__", payload))
    print(f"{target} · {len(clips)} videos · {target.stat().st_size:,} bytes")


if __name__ == "__main__":
    from banco444 import GROUPS, ROOT

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "Piloto447.html")
    build(ROOT, GROUPS["desarrollo"], parser.parse_args().output)
