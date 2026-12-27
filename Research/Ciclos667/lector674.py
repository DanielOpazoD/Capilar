"""Aplicar 674 en una toma Directa 570 conservando los diagnósticos de 663C."""

import argparse
import json
from functools import lru_cache
from pathlib import Path

import lector627
import lector665
import numpy as np
from medicion601 import NEAR

from inferir674 import predict, setup

runtime = lru_cache(maxsize=1)(setup)


def adjust(t, z, q, pos):
    if t is None:
        return None
    arrays = [np.asarray(v, dtype=np.float32)[None] for v in (z, q, pos)]
    if not all(np.isfinite(x).all() for x in arrays[:2]):
        return t
    return float(predict(runtime(), *arrays, np.array([float(t)]))[0])


def analyze(doc, release_us, **exports):
    result = lector665.analyze(doc, release_us, "663C", **exports)
    before = result["T90_s"]
    result.update(
        lector="674",
        T90_663C_s=before,
        cercaDe8_663C=result["cercaDe8"],
        correccion_s=None,
    )
    if before is not None:
        z, q, pos, why = lector627.signals(doc, release_us)
        after = before if why else adjust(before, z, q, pos)
        result.update(T90_s=after, cercaDe8=after >= NEAR, correccion_s=after - before)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivo", type=Path)
    parser.add_argument("--retirada-us", type=int, required=True)
    parser.add_argument("--modo", choices=["674"], default="674")
    for flag, key in [
        ("color", "csv_file"),
        ("componentes", "components"),
        ("luz-constante", "fixed_file"),
        ("fusion", "hybrid_file"),
        ("hipotesis", "curves_file"),
    ]:
        parser.add_argument("--guardar-" + flag, type=Path, dest=key)
    args = vars(parser.parse_args())
    try:
        doc = json.loads(args.pop("archivo").read_bytes())
        release = args.pop("retirada_us")
        args.pop("modo")
        result = analyze(doc, release, **args)
        print(
            json.dumps(
                lector627.audit(result), ensure_ascii=False, allow_nan=False, indent=2
            )
        )
    except (OSError, TypeError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
