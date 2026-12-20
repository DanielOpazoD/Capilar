"""Réplica de la fase de entrenamiento. Sin --ejecutar solo valida fuentes y datos."""

import argparse
import hashlib
import json
import re
import secrets
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG = [
    ("us-central1", "nvidia-rtx-pro-6000", 20, 80),
    ("us-central1", "nvidia-l4", 4, 16),
    ("us-east4", "nvidia-l4", 4, 16),
]
DIGEST = {
    "program": "cf443604f307c89eb20bbfe64853de0d19772a33c21db98413f96fc4c8ec6c3d",
    "model": "afdde093ad18455b5e14647fff3a0e89b1374cead958c6f41798035850dd3b3a",
    "input": "d0014ad787a9f2ca1b8d938bf1b4080e8d60f8822989d8cfccc25cacb3eff439",
}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def valid(test, msg):
    if not test:
        raise RuntimeError(msg)


def verify(out):
    for i in range(27):
        p = out / f"color{i}.json"
        card = json.loads(p.read_text())
        valid(card["index"] == i and card["sha256"] == sha(p.with_suffix(".npz")), p)
        valid(all(card[k] == v for k, v in DIGEST.items()), f"Origen inesperado de {i}")
        group, worker = card["group"], card["worker"]
        valid(group in range(3) and worker in range(3), i)
        views = [[0, 4, 8], [1, 5, 6], [2, 3, 7]][group]
        valid(i in [3 * v + (worker + j) % 3 for j, v in enumerate(views)], i)
    print("27 redes y sus fuentes verificadas.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codigo", type=Path, default=ROOT.parent)
    parser.add_argument("--banco", type=Path, required=True)
    parser.add_argument(
        "--verificar", type=Path, help="Revisar resultados existentes localmente"
    )
    parser.add_argument("--ejecutar", action="store_true")
    for k in ("proyecto", "imagen", "bucket", "cuenta", "salida"):
        parser.add_argument("--" + k)
    a = parser.parse_args()
    files = [a.codigo / "entrenar78.py", a.codigo / "red78.py", a.banco]
    for key, f in zip(DIGEST, files):
        valid(f.is_file() and not f.is_symlink() and sha(f) == DIGEST[key], f)
    valid(a.banco.name == "banco74.npz", "Nombre de banco incorrecto")
    print("Fuentes verificadas. 3 grupos de 3 GPU, 900 s por tarea, cero reintentos.")
    if a.verificar:
        verify(a.verificar)
        return
    if not a.ejecutar:
        return
    valid(re.fullmatch(r"[a-z][a-z0-9-]{4,28}[a-z0-9]", a.proyecto or ""), "Proyecto")
    valid(re.fullmatch(r"[a-z0-9][a-z0-9-]{1,61}[a-z0-9]", a.bucket or ""), "Bucket")
    valid(
        re.fullmatch(
            r"[a-z0-9-]+@" + re.escape(a.proyecto) + r"\.iam\.gserviceaccount\.com",
            a.cuenta or "",
        ),
        "Cuenta",
    )
    valid(
        re.fullmatch(
            r"us-central1-docker\.pkg\.dev/"
            + re.escape(a.proyecto)
            + r"/[a-z0-9-]+/[a-z0-9-]+@sha256:[0-9a-f]{64}",
            a.imagen or "",
        ),
        "Imagen con digest requerido",
    )
    valid(a.salida is not None, "Falta --salida")
    out = Path(a.salida)
    out.mkdir(parents=True, exist_ok=False)

    def run(*args):
        command = ["gcloud", "--quiet", "--project=" + a.proyecto, *args]
        return subprocess.check_output(command, text=True).strip()

    bucket = "gs://" + a.bucket
    info = json.loads(run("storage", "buckets", "describe", bucket, "--format=json"))
    valid(
        info.get("public_access_prevention") == "enforced"
        and info.get("uniform_bucket_level_access"),
        "Usar bucket privado y uniforme",
    )
    valid(
        not run("storage", "ls", bucket + "/"),
        "Se requiere un bucket vacío y exclusivo",
    )
    for f in files:
        run(
            "storage",
            "cp",
            "--if-generation-match=0",
            str(f),
            bucket + "/programa/" + f.name,
        )

    tag = "c78-" + secrets.token_hex(5)

    def execute(i):
        region, gpu, cpu, mem = CONFIG[i]
        name = tag + "-" + "abc"[i]
        reg = "--region=" + region
        print("Creando", name, region, flush=True)
        run(
            "run",
            "jobs",
            "create",
            name,
            reg,
            "--image=" + a.imagen,
            "--service-account=" + a.cuenta,
            "--tasks=3",
            "--parallelism=3",
            "--max-retries=0",
            "--task-timeout=900s",
            "--labels=piloto=" + tag,
            "--gpu=1",
            "--gpu-type=" + gpu,
            "--no-gpu-zonal-redundancy",
            f"--cpu={cpu}",
            f"--memory={mem}Gi",
            f"--set-env-vars=PILOTO_SALIDA={a.bucket},PILOTO_PROYECTO={a.proyecto},GRUPO={i}",
            f"--add-volume=name=estudio,type=cloud-storage,readonly=true,bucket={a.bucket},mount-path=/estudio",
            "--command=python",
            "--args=-B,-u,/estudio/programa/entrenar78.py",
        )
        try:
            run("run", "jobs", "execute", name, reg, "--wait")
        finally:
            run("run", "jobs", "delete", name, reg)

    with ThreadPoolExecutor(3) as pool:
        list(pool.map(execute, range(3)))
    run("storage", "cp", bucket + "/resultado/color*", str(out) + "/")
    verify(out)


if __name__ == "__main__":
    main()
