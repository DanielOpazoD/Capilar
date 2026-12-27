"""Preparación previa al examen independiente. No ajusta reglas ni agrega métricas."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from unittest.mock import patch

GROUP = "replica78"
OBS = Path(__file__).resolve().parents[1] / "Observacion78"
ROOT = OBS.parents[1] / "build" / "r78"
BANK = ROOT / GROUP


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def wait_ready(paths, wait):
    limit = time.monotonic() + wait
    while not any(p.is_file() for p in paths):
        if time.monotonic() >= limit:
            raise TimeoutError(f"Falta el paso anterior de {paths}")
        time.sleep(5)


def baseline():
    import referencia78 as ref

    ref.torch.set_num_threads(2)
    with patch.object(ref, "EXAM", GROUP):
        ref.test_baseline()
    assert ref.EXAM == "ciega78"


def check_seeds():
    from banco78 import BANKS

    def seeds(name):
        lo, n = BANKS[name]
        return {lo + j * 1000 + k for j in (0, 1) for k in range(n)}

    new = seeds(GROUP)
    assert len(new) == 200 and not new.intersection(seeds("ciega78"))
    for base in ROOT.parent.glob("r[0-9]*"):
        for kind in ("entrena", "verifica", "examen", "replica"):
            for prefix in ("", "*/"):
                for f in base.glob(prefix + kind + "/*.json"):
                    if f.parent.parent == BANK:
                        continue
                    if f.stem.isdecimal() and int(f.stem) in new:
                        raise ValueError(f"Semilla ya empleada en {f}")
    print("Verificadas las 200 semillas disjuntas", flush=True)


def first_camera():
    """Extraer la primera cámara a un directorio aislado y publicar solo si hay tiempo."""
    import banco78
    import bancos76 as cfg

    cfg.HOME = cfg.b.HOME = ROOT
    cfg.NEW[GROUP] = cfg.b.COHORTS[GROUP] = banco78.BANKS[GROUP]
    os.environ["BANCO74"] = GROUP
    cfg.b.setup()
    import extraer72

    work = BANK / "adelanto"
    extraer72.ROOT = work
    if __name__ == "__main__":
        work.mkdir(exist_ok=True)
        if not (work / "examen").is_symlink():
            (work / "examen").symlink_to(BANK / "examen")
        (work / "puntos").mkdir(exist_ok=True)
        extraer72.main()
        output = BANK / "puntos" / "examen"
        if (BANK / "lect.log").exists() or output.exists():
            print("El lector estándar ya comenzó. Se ignora la copia temporal.")
            return
        output.parent.mkdir(exist_ok=True)
        (work / "puntos" / "examen").rename(output)
        print("Primera cámara lista en puntos/examen", flush=True)


def lights():
    """Mismos 320 controles tardíos de la primera cámara con publicación atómica."""
    from concurrent.futures import ProcessPoolExecutor

    import perturbar72
    from luces74 import work

    stage = BANK / "adelanto"
    output = stage / "reto"
    assert (stage / "examen").resolve() == BANK / "examen"
    output.mkdir(exist_ok=True)
    with (
        patch.object(perturbar72, "ROOT", BANK),
        patch.object(perturbar72, "TEST", ("examen",)),
    ):
        jobs = [
            (stage / name.name, row, mode, group)
            for name, row, mode, group in perturbar72.tasks("reto")
        ]
    assert len(jobs) == 320
    with ProcessPoolExecutor(max_workers=4, initializer=perturbar72.pool_init) as pool:
        for i, _ in enumerate(pool.map(work, jobs), 1):
            if i % 64 == 0:
                print(i, flush=True)
    dest = BANK / "reto"
    if not dest.exists() and not (BANK / "luces.log").exists():
        output.rename(dest)
        print("Primer lote de variantes preparado", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--semillas", action="store_true")
    p.add_argument(
        "--esperar",
        type=int,
        default=0,
        help="Plazo máximo en segundos para cada etapa previa",
    )
    p.add_argument("--workers", type=int, default=6)
    args = p.parse_args()
    if not __debug__:
        raise RuntimeError("Esta comprobación necesita Python sin -O")
    check_seeds()
    if args.semillas:
        return
    seal = BANK / "sello.json"
    wait_ready([BANK / "previa.log", seal], args.esperar)
    # previa comienza solo después de escribir la referencia. No se requieren las respuestas.
    cmd = [
        sys.executable,
        "-Bu",
        str(OBS / "entrada78.py"),
        GROUP,
        "--workers",
        str(args.workers),
    ]
    with (BANK / "entrada79.log").open("w") as log:
        task = subprocess.Popen(cmd, cwd=OBS, stdout=log, stderr=subprocess.STDOUT)
        try:
            wait_ready([seal], args.esperar)
            meta = json.loads(seal.read_text())
            assert meta["hands"] == 200 and meta["films"] == 1200
            for k, expected in meta["sha256"].items():
                assert digest(ROOT / k) == expected
            baseline()
            print("Referencia individual lista para 2.240 filas", flush=True)
        finally:
            task.wait()
    if task.returncode:
        raise RuntimeError("Error en extracción. Revisar entrada79.log")
    sensors = ROOT / "entrada" / GROUP
    entry = json.loads(sensors.with_suffix(".json").read_text())
    assert (
        entry["total"] == 2240
        and digest(sensors.with_suffix(".npz")) == entry["sha256"]
    )
    assert entry["source"] == meta["sha256"][f"referencia/{GROUP}.json"]
    files = [
        seal,
        sensors.with_suffix(".npz"),
        *(ROOT / f"{GROUP}{suffix}" for suffix in (".json", ".0.npy", ".1.npy")),
    ]
    info = {str(f.relative_to(ROOT)): digest(f) for f in files}
    (BANK / "intermedios79.json").write_text(json.dumps(info, indent=2) + "\n")
    print("Completadas las huellas de referencia y sensores", flush=True)


if __name__ in ("__main__", "__mp_main__") and sys.argv[1:] == ["examen"]:
    first_camera()
elif __name__ == "__main__" and sys.argv[1:] == ["luces"]:
    lights()
elif __name__ == "__main__":
    main()
