"""Ejecutar el análisis y la presentación compilados de PhoneReading."""

import json
import subprocess
from concurrent.futures import ThreadPoolExecutor

from simulador338 import CLIPS, ROOT, B


def run(paths):
    exe = B / "Revision.app/Contents/MacOS/Revision"
    s = subprocess.check_output([exe, *paths])
    rows = [json.loads(t) for t in s.splitlines()]
    assert [r["key"] for r in rows] == [p.stem for p in paths]
    return rows


def main():
    samples = ROOT.parents[1] / "iPhone/Fixtures"
    test = run([samples / "Ejemplo.mp4", samples / "Destello.mp4"])
    assert abs(test[0]["estimate"] - 1.383) < 0.01 and test[1]["result"] == "rechazo"
    paths = [
        CLIPS / (r["key"] + ".mp4")
        for r in json.loads((B / "manifiesto.json").read_text())
        if r["camera"] != "rgb"
    ]
    assert len(paths) == len(set(paths)) == 750
    with ThreadPoolExecutor(4) as pool:
        results = []
        for rows in pool.map(
            run, [paths[i : i + 15] for i in range(0, len(paths), 15)]
        ):
            results.extend(rows)
            if len(results) % 75 == 0:
                print(len(results), flush=True)
    (B / "pantalla.json").write_text(json.dumps(results, allow_nan=False))


if __name__ == "__main__":
    main()
