from pathlib import Path
import datos, sys, time

CACHE = Path(__file__).resolve().parents[2] / "build/ciclos90"
if __name__ == "__main__":
    datos.CACHE = CACHE
    for k in sys.argv[1:]:
        while not (CACHE / k / "ready.json").is_file():
            time.sleep(5)
        if not (CACHE / k / "perfiles.npz").is_file():
            datos.baseline(k)
