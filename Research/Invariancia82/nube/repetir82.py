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
    ("us-east4", "nvidia-l4", 4, 16),
    ("us-central1", "nvidia-l4", 4, 16),
]
DIGEST = {
    "program": "5ad34b71ad2fb098d894d66f46ecc5922163452c91d2a89ea6a3df041b0cb551",
    "model": "d82ef36be8f9c00fdf165b5c70346fb3a4a68663562fc9304c8a4e0a75934ef0",
    "input": "0e8c56c241959388030c1281f49339ea2cf9052a2b6217cc22e9a496c46dca8e",
}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def valid(test, msg):
    if not test:
        raise RuntimeError(msg)


def verify(out):
    for i in range(12):
        p = out / f"color{i}.json"
        card = json.loads(p.read_text())
        valid(card["index"] == i and card["sha256"] == sha(p.with_suffix(".npz")), p)
        valid(all(card[k] == v for k, v in DIGEST.items()), f"Origen inesperado de {i}")
        group, worker = card["group"], card["worker"]
        valid(group in range(2) and worker in range(3), i)
        valid(i in (3 * group + worker, 6 + 3 * group + worker), i)
        valid(card["steps"] >= 100 and "L4" in card["gpu"], i)
    print("12 redes y sus fuentes verificadas.")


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
    files = [a.codigo / "entrenar82.py", a.codigo / "red82.py", a.banco]
    for key, f in zip(DIGEST, files):
        valid(f.is_file() and not f.is_symlink() and sha(f) == DIGEST[key], f)
    valid(a.banco.name == "banco82.npz", "Nombre de banco incorrecto")
    print(
        "Fuentes verificadas. 2 grupos de 3 GPU L4, 900 s por tarea, cero reintentos."
    )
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

    tag = "c82-" + secrets.token_hex(5)

    def execute(i):
        region, gpu, cpu, mem = CONFIG[i]
        name = tag + "-" + "ab"[i]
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
            "--args=-B,-u,/estudio/programa/entrenar82.py",
        )
        try:
            run("run", "jobs", "execute", name, reg, "--wait")
        finally:
            run("run", "jobs", "delete", name, reg)

    with ThreadPoolExecutor(2) as pool:
        list(pool.map(execute, range(2)))
    run("storage", "cp", bucket + "/resultado/color*", str(out) + "/")
    verify(out)


if __name__ == "__main__":
    main()
