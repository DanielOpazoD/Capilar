"""Auditoría de diseño y procedencia con Python estándar, sin imágenes ni modelos."""

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def h(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def generar_tabla():
    carpeta = HERE.parents[2] / "build/ciclos192/continuo"
    grupos = {}
    for modo, base in [
        ("continuo", carpeta),
        ("transferencia", carpeta / "transferencia"),
    ]:
        rows = json.loads((base / "Manifiesto.json").read_text())
        campos = (
            "start",
            "seed",
            "key",
            "sha",
            "slot",
            "camera81",
            "arm90",
            "tissue81",
            "T",
            "law",
            "group",
            "paired82",
            "shape",
        )
        grupos[modo] = [{k: r[k] for k in campos if k in r} for r in rows]
        audit = json.loads((base / "Comparacion.json").read_text())
        for r, z in zip(grupos[modo][::2], audit, strict=True):
            assert r["seed"] == z["seed"] and r["group"] == z["group"]
            r["fork"] = z["fork"]
            r["first"] = z["first"]
    archivo = HERE / "Diseno.json"
    if archivo.exists():
        assert grupos == json.loads(archivo.read_text())
    else:
        archivo.write_text(json.dumps(grupos, indent=1, allow_nan=False) + "\n")


def verificar():
    data = json.loads((HERE / "Diseno.json").read_text())
    firmas = set()
    claves = set()
    for modo, inicio, n in [
        ("continuo", 10100001, 144),
        ("transferencia", 10101001, 48),
    ]:
        rows = data[modo]
        informe = json.loads((HERE / f"Integridad-{modo}.json").read_text())
        assert len(rows) == 4 * n == informe["videos"] and informe["hands"] == n
        assert informe["pairs"] == 2 * n and informe["firstBeforeFork"] == 0
        assert (
            informe["smallestControlDeficit"] > 0.1
            and informe["maxFrameLag"] < 1 / 30 + 1e-6
        )
        sha = {r["sha"] for r in rows}
        keys = {r["key"] for r in rows}
        assert len(keys) == len(rows) and not claves & keys
        assert len(sha) == informe["unique"] and not firmas & sha
        firmas.update(sha)
        claves.update(keys)
        for i, row in enumerate(rows):
            slot = i % 4
            assert row["seed"] == inicio + i // 4
            assert row["slot"] == slot and row["group"] == slot // 2
            assert row["paired82"] == rows[i ^ 1]["key"]
            assert bool(row["T"] is None) == bool(slot % 2)
            for k in ["camera81", "arm90", "tissue81"]:
                assert row[k] == rows[i - slot][k]
            if modo == "transferencia":
                assert row["law"] == ["hill", "gamma"][slot // 2]
                assert row["T"] == rows[i ^ 2]["T"]
                assert row["shape"] == rows[i ^ 1]["shape"]
            else:
                assert row["law"] == rows[i - slot]["law"]
        cells = Counter(
            (r["camera81"], r["arm90"], r["tissue81"] > 1) for r in rows[::4]
        )
        assert len(cells) == 16 and set(cells.values()) == {n // 16}
        for g in range(2):
            narrow = modo == "continuo" and g == 0
            times = [r["T"] for r in rows[g * 2 :: 4]]
            l, u = (6, 8) if narrow else (4, 9)
            steps = 9 if modo == "continuo" else 48
            assert all(l <= t < u for t in times)
            selected = rows[g * 2 :: 4]
            assert all(r["first"] is None or r["first"] >= r["fork"] for r in selected)

            def same(r, d):
                return (
                    r["first"] is None
                    or r["first"] / 30 - r["start"] - r["T"] > d + 1e-8
                )

            print(
                modo,
                g,
                "Pares idénticos al T90 y 0,5 s después",
                *(sum(same(r, d) for r in selected) for d in (0, 0.5)),
            )
            counts = Counter(int((t - l) * steps / (u - l)) for t in times)
            assert len(counts) == steps and set(counts.values()) == {n // steps}
        print(modo, n, "manos", len(rows), "videos", len(sha), "huellas distintas")
    print("SHA-256 del diseño", h(HERE / "Diseno.json"))


if __name__ == "__main__":
    assert __debug__
    if "--generar" in sys.argv:
        generar_tabla()
    verificar()
