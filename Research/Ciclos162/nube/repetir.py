"""Validación local de un ciclo. Solo --ejecutar realiza operaciones en Google Cloud."""

import argparse
import hashlib
import json
import re
import secrets
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REGIONS = ("us-east4", "us-central1")


def check(ok, reason):
    if not ok:
        raise ValueError(str(reason))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprints(rows):
    # Los ceros de distinto signo representan la misma observación.
    z = rows.copy()
    z[z == 0] = 0
    return [hashlib.sha256(row.tobytes()).digest() for row in z]


def paired_profiles(data):
    source = fingerprints(data["comprimido"])
    target = fingerprints(data["directo"])
    check(len(set(target)) == 188, "Número de originales sintéticos")
    check(target[::3] == target[1::3] == target[2::3], "Agrupación de pares")
    check(set(source).isdisjoint(target), "El origen y su referencia coinciden")
    groups = {}
    for i, row in enumerate(source):
        groups.setdefault(row, []).append(i)
    check(
        all(len({target[i] for i in ids}) == 1 for ids in groups.values()),
        "Entrada repetida con referencias contradictorias",
    )
    repeated = [ids for ids in groups.values() if len(ids) > 1]
    check(
        len(repeated) == 22
        and all(len(ids) == 2 and ids[0] % 3 == 0 and ids[1] == ids[0] + 1
                for ids in repeated),
        "Repeticiones inesperadas entre variantes",
    )
    print("Entradas auxiliares distintas", len(groups), "originales", len(set(target)))
    return set(source) | set(target)


def inputs(cycle, bank, manifest):
    code = HERE.parent / f"r{cycle}"
    files = {
        "program": code / f"entrenar{cycle}.py",
        "model": code / f"red{cycle}.py",
        "input": bank,
    }
    check(bank.name == f"banco{cycle}.npz", "Nombre de banco inesperado")
    for key, path in files.items():
        check(path.is_file() and not path.is_symlink(), path)
        check(sha(path) == manifest[key], f"SHA-256 inesperado en {path}")
    matrix = json.loads((HERE / "matrices.json").read_text())
    check(matrix["input"] == manifest["input"], "Banco del inventario de matrices")
    with np.load(bank, allow_pickle=False) as data:
        check(
            set(data.files)
            == {"entrena_x", "entrena_label", "verifica_x", "verifica_label",
                "directo", "comprimido"}
            and len(data.files) == 6,
            "Claves inesperadas",
        )
        check(set(data.files) == set(matrix["hashes"]), "Inventario de matrices")
        for key in data.files:
            z = data[key]
            check(hashlib.sha256(z.tobytes()).hexdigest() == matrix["hashes"][key], key)
            if key in ("directo", "comprimido"):
                check(z.shape == (564, 38, 66), key)
                check(z.dtype == "float32" and np.isfinite(z).all(), key)
                print(key, z.shape)
        paired = paired_profiles(data)
        seen = set()
        for split, n in [("entrena", 6968), ("verifica", 480)]:
            x, y = data[split + "_x"], data[split + "_label"]
            check(x.shape == (n, 38, 244) and y.shape == (n, 1526), split)
            for a in (x, y):
                check(a.dtype == "float32" and np.isfinite(a).all(), split)
            check(
                paired.isdisjoint(fingerprints(x[:, :, -66:])),
                f"Perfil auxiliar idéntico en {split}",
            )
            rows = set(fingerprints(x))
            check(not seen.intersection(rows), "Perfil idéntico en ambas particiones")
            check(len(rows) == n, f"Perfil repetido en {split}")
            seen.update(rows)
            print(split, x.shape, y.shape, "perfiles distintos", len(rows))
    return files


def verify(out, manifest):
    for index in range(12):
        path = out / f"color{index}.json"
        card = json.loads(path.read_text())
        weights = path.with_suffix(".npz")
        check(card["sha256"] == sha(weights), weights)
        check(card["index"] == index, path)
        check(all(card[k] == v for k, v in manifest.items()), path)
        check((card["group"], card["worker"]) == divmod(index % 6, 3), path)
        check(100 <= card["steps"] <= 4500 and "L4" in card["gpu"], path)
        check(card["steps"] % 20 == 0, path)
        if card["steps"] < 4500:
            check(card["end"] - card["begin"] >= 219.9, path)
        with np.load(weights, allow_pickle=False) as state:
            check(state.files and all(np.isfinite(state[k]).all() for k in state), path)
    print("Doce redes L4 verificadas.")


def deploy(args, files, manifest):
    check(
        re.fullmatch(r"[a-z][a-z0-9-]{4,28}[a-z0-9]", args.proyecto or ""), "Proyecto"
    )
    check(re.fullmatch(r"[a-z0-9][a-z0-9-]{1,61}[a-z0-9]", args.bucket or ""), "Bucket")
    project = re.escape(args.proyecto)
    check(
        re.fullmatch(
            rf"[a-z0-9-]+@{project}\.iam\.gserviceaccount\.com", args.cuenta or ""
        ),
        "Identidad de ejecución",
    )
    check(
        re.fullmatch(
            rf"us-central1-docker\.pkg\.dev/{project}/[a-z0-9-]+/[a-z0-9-]+@sha256:[0-9a-f]{{64}}",
            args.imagen or "",
        ),
        "Se requiere una imagen fijada por digest",
    )
    check(args.salida, "Falta --salida")
    out = Path(args.salida)
    out.mkdir(parents=True, exist_ok=False)
    tag = f"c{args.ciclo}-" + secrets.token_hex(5)

    def run(*cmd):
        return subprocess.check_output(
            ["gcloud", "--quiet", "--project=" + args.proyecto, *cmd], text=True
        ).strip()

    bucket = "gs://" + args.bucket
    info = json.loads(run("storage", "buckets", "describe", bucket, "--format=json"))
    check(
        info.get("public_access_prevention") == "enforced"
        and info.get("uniform_bucket_level_access"),
        "Exigir acceso privado uniforme",
    )
    buckets = run("storage", "buckets", "list", "--format=value(name)").splitlines()
    check(args.bucket in buckets, "Proyecto del bucket")
    check(not run("storage", "ls", bucket + "/"), "Se requiere un bucket vacío")
    with tempfile.TemporaryDirectory() as tmp:
        for key, path in files.items():
            copy = Path(tmp) / path.name
            copy.write_bytes(path.read_bytes())
            check(sha(copy) == manifest[key], path)
            run(
                "storage",
                "cp",
                "--if-generation-match=0",
                str(copy),
                bucket + "/programa/" + path.name,
            )

    def execute(i):
        region = "--region=" + REGIONS[i]
        name = tag + "-" + "ab"[i]
        print("Creando", name, region, flush=True)
        run(
            "run",
            "jobs",
            "create",
            name,
            region,
            "--image=" + args.imagen,
            "--service-account=" + args.cuenta,
            "--tasks=3",
            "--parallelism=3",
            "--max-retries=0",
            "--task-timeout=900s",
            "--labels=piloto=" + tag,
            "--gpu=1",
            "--gpu-type=nvidia-l4",
            "--no-gpu-zonal-redundancy",
            "--cpu=4",
            "--memory=16Gi",
            f"--set-env-vars=PILOTO_SALIDA={args.bucket},PILOTO_PROYECTO={args.proyecto},GRUPO={i}",
            f"--add-volume=name=estudio,type=cloud-storage,readonly=true,bucket={args.bucket},mount-path=/estudio",
            "--command=python",
            f"--args=-B,-u,/estudio/programa/entrenar{args.ciclo}.py",
        )
        try:
            run("run", "jobs", "execute", name, region, "--wait")
        finally:
            run("run", "jobs", "delete", name, region)

    with ThreadPoolExecutor(2) as pool:
        list(pool.map(execute, range(2)))
    run("storage", "cp", bucket + "/resultado/color*", str(out) + "/")
    verify(out, manifest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ciclo", type=int, choices=(164,))
    parser.add_argument("--banco", type=Path, required=True)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--verificar", type=Path)
    action.add_argument("--ejecutar", action="store_true")
    for key in ("proyecto", "imagen", "bucket", "cuenta", "salida"):
        parser.add_argument("--" + key)
    args = parser.parse_args()
    manifest = json.loads((HERE / "huellas.json").read_text())[str(args.ciclo)]
    files = inputs(args.ciclo, args.banco, manifest)
    print("Dos fuentes y un banco verificados.")
    if args.verificar:
        verify(args.verificar, manifest)
    elif args.ejecutar:
        deploy(args, files, manifest)


if __name__ == "__main__":
    main()
