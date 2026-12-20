"""Leer a medida que se guardan películas. No consultar etiquetas ni decisiones."""

import time, json
from concurrent.futures import ProcessPoolExecutor
from previo80 import HOME, sample

if __name__ == "__main__":
    jobs = []
    with ProcessPoolExecutor(6) as pool:
        for g, seed in (("confirmA", 3640001), ("confirmB", 3641001)):
            visited = set()
            while len(visited) < 50:
                for s in range(seed, seed + 50):
                    if s in visited:
                        continue
                    p = HOME / g / f"{s}.json"
                    if not p.exists():
                        continue
                    rows = json.loads(p.read_text())
                    assert len(rows) == 6
                    for r in rows:
                        jobs.append(
                            pool.submit(
                                sample,
                                (HOME / g / "clips" / (r["key"] + ".mp4"), r["sha"]),
                            )
                        )
                    visited.add(s)
                if len(visited) % 10 == 0 and len(visited) > 0:
                    print(g, len(visited), sum(j.done() for j in jobs), flush=True)
                time.sleep(1.5)
        for j in jobs:
            j.result()
        print(len(jobs))
