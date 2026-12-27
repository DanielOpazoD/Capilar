"""Verificación de los pares y de la separación entre cámaras y manos."""

import json
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import auditar344
from evaluar346 import read

from banco348 import HERE, SETS, B


def check(hand):
    auditar344.B = B
    rows = json.loads((B / f"meta/{hand}.json").read_text())
    assert len(rows) == 7
    assert all(r["seed"] == hand and r["slot"] == i for i, r in enumerate(rows))
    assert len({r["raw"] for r in rows}) == 7
    # Dos estados físicos pueden codificarse con exactamente los mismos bytes.
    # Admitir ese resultado solo dentro de una mano y comprobar ambos archivos.
    for i, a in enumerate(rows):
        for b in rows[i + 1 :]:
            if a["sha"] == b["sha"]:
                assert a["contrast"] == b["contrast"]
                assert (B / "clips" / (a["key"] + ".mp4")).read_bytes() == (
                    B / "clips" / (b["key"] + ".mp4")
                ).read_bytes()
    assert (
        len({(r["light"], r["crf"], r["family"], r["start"], r["glove"]) for r in rows})
        == 1
    )
    for j in (0, 2, 4):
        assert rows[j]["T"] == rows[j + 1]["T"]
        assert rows[j]["latent"] == rows[j + 1]["latent"]
    assert abs(rows[0]["T"] - rows[2]["T"]) >= 0.8 - 1e-6
    assert rows[4]["T"] is None and min(rows[4]["latent"]) > 0.10
    assert rows[6]["T"] is None and max(rows[6]["latent"]) == 0
    sig = [auditar344.check(r) for r in rows]
    # Los fotogramas comprimidos deben ser idénticos hasta la retirada en las tres trayectorias.
    for j in (0, 1):
        assert len({rows[i]["contrast"] for i in (j, j + 2, j + 4)}) == 1
        assert sig[j] == sig[j + 2] == sig[j + 4], hand
    return sig[:2], rows


def main():
    prior = {
        int(r["seed"])
        for f in ("Archivo", "Replica", "Examen")
        for r in read(f + "346.csv")
    }
    prior.update(range(28201001, 28201241))
    prior.update(range(28202001, 28202061))
    seen = set()
    keys = set()
    summary = {}
    hashes = set()
    with ProcessPoolExecutor(2) as pool:
        for tag in ("examen", "replica", "ajuste", "cal"):
            seeds = SETS[tag]
            assert set(seeds).isdisjoint(prior)
            prior.update(seeds)
            tasks = []
            for s in seeds:
                for _ in range(1800):
                    if (B / f"meta/{s}.json").exists():
                        break
                    time.sleep(1)
                tasks.append(pool.submit(check, s))
            first = []
            collisions = []
            for f in tasks:
                prefix, rr = f.result()
                assert not set(prefix) & seen
                seen.update(prefix)
                assert keys.isdisjoint(r["key"] for r in rr)
                keys.update(r["key"] for r in rr)
                counts = Counter(r["sha"] for r in rr)
                assert hashes.isdisjoint(counts)
                hashes.update(counts)
                for token, n in counts.items():
                    if n > 1:
                        collisions.append(
                            {
                                "seed": rr[0]["seed"],
                                "sha": token,
                                "slots": [r["slot"] for r in rr if r["sha"] == token],
                            }
                        )
                first.append(rr[0])
            summary[tag] = {
                k: Counter(str(r[k]) for r in first)
                for k in ("family", "band", "crf", "glove", "light")
            }
            summary[tag].update(
                hands=len(first),
                videos=7 * len(first),
                verified=2 * len(first),
                collisions=collisions,
            )
            print(tag, len(first), flush=True)
    assert len(keys) == 2800
    for k in ("crf", "light"):
        for s in ("examen", "replica"):
            for q in ("ajuste", "cal"):
                assert set(summary[s][k]).isdisjoint(summary[q][k])
    (HERE / "Auditoria348.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
