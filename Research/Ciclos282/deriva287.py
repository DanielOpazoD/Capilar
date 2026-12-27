"""Contraprueba de luz a nivel de video completo y contraprueba del propio recodificador."""

from concurrent.futures import ProcessPoolExecutor
import subprocess
import json
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def sample():
    rows = json.loads((ROOT / "lecturas/Restres.json").read_text())
    seeds = sorted({r["seed"] for r in rows})[:12]
    controls = [r for r in rows if r["seed"] in seeds and r["T"] is None]
    assert len(controls) == 48 and all(r["slot"] % 2 for r in controls)
    return controls


def test(r):
    from lector286 import analyze
    from rutas282 import T

    (source,) = (T / "confirmacion/banco/estres").glob("*/clips/" + r["key"] + ".mp4")
    record = dict(key=r["key"], seed=r["seed"], slot=r["slot"])
    with TemporaryDirectory(dir=T) as folder:
        # Mismo filtro y cadena de compresión para el placebo. La verdad temporal
        # solo controla el estímulo aplicado al video, nunca se pasa al lector.
        for k, m in [("neutral", 0), ("ramp", 0.04)]:
            f = Path(folder) / (k + ".mp4")
            slope = f"{m}*clip((T-{r['start']})/9.9,0,1)"
            expr = f"format=gbrp,geq=r='r(X,Y)*(1+{slope})':g='g(X,Y)*(1-{slope})':b='b(X,Y)',format=yuv420p"
            subprocess.run(
                [
                    "ffmpeg",
                    "-nostdin",
                    "-loglevel",
                    "error",
                    "-threads",
                    "1",
                    "-i",
                    str(source),
                    "-filter_threads",
                    "1",
                    "-vf",
                    expr,
                    "-an",
                    "-c:v",
                    "libx264",
                    "-crf",
                    "14",
                    "-threads",
                    "1",
                    str(f),
                ],
                check=True,
            )
            d = analyze(f)
            record[k] = {a: d.get(a) for a in ["244", "280", "286", "via"]}
    return record


def audit():
    out = json.loads((ROOT / "Deriva287.json").read_text())
    assert [v["key"] for v in out] == [v["key"] for v in sample()]
    for k in ["neutral", "ramp"]:
        counts = {
            name: sum(bool(v[k][name]) for v in out) for name in ["244", "280", "286"]
        }
        print(k, counts, "sin perfil", sum("registro" in v[k]["via"] for v in out))
        if counts["286"]:
            print("Advertencia: control negativo fallido")


if __name__ == "__main__":
    import sys

    if "--generar" in sys.argv:
        from sello286 import verify

        verify()
        with ProcessPoolExecutor(3) as pool:
            out = list(pool.map(test, sample()))
        with (ROOT / "Deriva287.json").open("x") as f:
            json.dump(out, f, indent=1, ensure_ascii=False, allow_nan=False)
            f.write("\n")
    audit()
