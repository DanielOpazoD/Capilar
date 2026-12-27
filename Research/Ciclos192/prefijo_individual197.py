"""Prueba de una sola película. Bloquear los píxeles futuros del rastreador.

Análisis exploratorio del registro, sin modificar ninguna decisión del examen.
"""

from concurrent.futures import ProcessPoolExecutor
from collections import Counter
from unittest.mock import patch
import numpy as np
from origen197 import BANK, CLOSE, get, write, ROOT


def prefix(t, x, deadline):
    # El último cuadro válido se repite. El calendario y la duración son fijos.
    j = np.searchsorted(t, deadline - 1e-8)
    assert j >= 1
    v = x.copy()
    v[j:] = v[j - 1]
    return v


def observe(row):
    import torch, cv2
    import atlas80 as atlas
    from previo80 import engine
    from campo168 import extra

    torch.set_num_threads(1)
    cv2.setNumThreads(1)
    path = BANK / "reto" / "clips" / (row["key"] + ".mp4")
    t, x = atlas.decode(path)
    cache = {}
    for i in range(2):
        limit = CLOSE[i] + row["onset"]
        v = prefix(t, x, limit)
        seg = atlas.segment(t, v)
        if isinstance(seg, str) or seg["start"] != row["onset"]:
            cache[i] = None
            continue
        z, q = atlas.run(engine().tracker, v[seg["ids"]][None])
        p = atlas.points(t, v, seg, z[0], q[0])
        if isinstance(p, str):
            cache[i] = None
            continue
        # Las primeras ventanas de color se calculan fotograma a fotograma.
        # Enmascarar el resto para que no pueda afectar al extractor.
        if "f" not in cache:
            cache["f"] = atlas.windows(path, seg)
        frames = cache["f"].copy()
        frames[i + 2 :] = frames[i + 1]
        with patch.object(atlas, "windows", return_value=frames):
            raw = atlas.extract(path, seg, p)
        cache[i] = extra(raw[None])[0, i]
    cache.pop("f", None)
    return cache


def main():
    rows = get(BANK / "registros.json")
    report = get(BANK / "intervencion.json")["details"]
    original = np.load(BANK / "x.npy", mmap_mode="r")[:, :, 178:]
    pairs = []
    for j, r in enumerate(report):
        for k, (left, right) in enumerate([(0, 2), (1, 3), (4, 6), (5, 7)]):
            a, b = rows[j * 8 + left], rows[j * 8 + right]
            if a["idx"] is None or b["idx"] is None or a["onset"] != b["onset"]:
                continue
            count = int(
                (
                    CLOSE + a["onset"] <= r["firstDifference"]["light"][k] / 30 + 1e-8
                ).sum()
            )
            assert count <= 2
            pairs.append((a, b, count))
    cases = [r for a, b, n in pairs if n for r in (a, b)]
    observations = {}
    with ProcessPoolExecutor(4) as pool:
        for r, data in zip(cases, pool.map(observe, cases)):
            observations[r["key"]] = data
            if len(observations) % 80 == 0:
                print("videos", len(observations), flush=True)
    counts = Counter()
    details = []
    for a, b, n in pairs:
        if not n:
            counts["noWindow"] += 1
            continue
        before = float(abs(original[a["idx"], :n] - original[b["idx"], :n]).max())
        aa, bb = observations[a["key"]], observations[b["key"]]
        fail = any(aa[i] is None or bb[i] is None for i in range(n))
        after = None if fail else float(max(abs(aa[i] - bb[i]).max() for i in range(n)))
        counts["eligible"] += 1
        counts["missing"] += fail
        counts["before"] += before > 0
        counts["beforeAvailable"] += before > 0 and not fail
        counts["after"] += bool(after)
        details.append(
            dict(left=a["key"], right=b["key"], n=n, before=before, after=after)
        )
    assert counts["before"] == get(ROOT / "Origen.json")["summary"]["original"]
    write(ROOT / "PrefijoIndividual.json", dict(summary=dict(counts), details=details))
    print(counts)


if __name__ == "__main__":
    main()
