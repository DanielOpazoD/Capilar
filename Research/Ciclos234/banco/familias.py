"""Familias de escenas y separación frente al estudio continuo, sin predicciones."""

from collections import Counter
from hashlib import sha256

from prefijos import BANK, HERE, get, write

W = BANK.parent
PREVIOUS = W.parents[1] / "ciclos192"
GROUPS = {"173": ("prueba", "testigo"), "deriva": ("reto",), "estres": ("reto",)}
SIZE = {"173": 10, "deriva": 4, "estres": 8}
PARENT = {1: 0, 3: 2, 6: 0, 7: 2, 8: 3, 9: 3}


def history_flags(name, items):
    n = SIZE[name]
    assert len(items) == n and [r["index82"] for r in items] == list(range(n))
    for field in [
        "seed",
        "start",
        "pressure",
        "glove",
        "xy",
        "crf",
        "camera81",
        "exposure81",
        "tissue81",
        "condition",
    ]:
        assert all(r[field] == items[0][field] for r in items), (
            name,
            items[0]["seed"],
            field,
        )
    for i, r in enumerate(items):
        parent = PARENT.get(i) if name == "173" else i ^ 1
        key = None if parent is None else items[parent]["key"]
        assert r["paired82"] == key
        if name != "173":
            assert r["clean82"] == items[i % 2]["key"]
    times = [r["T"] for r in items]
    if name == "173":
        assert times == [
            times[0],
            None,
            times[2],
            None,
            None,
            None,
            times[0],
            times[2],
            None,
            None,
        ]
        assert 1.25 <= times[0] < 4 <= times[2] < 9.5
    else:
        assert times == [times[0], None] * (n // 2)
        assert 4 <= times[0] < 9.5
    if name == "estres":
        assert 6 <= times[0] < 8
        assert [r["arm90"] for r in items[::2]] == [
            "limpio",
            "luz",
            "movimiento",
            "ambos",
        ]


def collect(name):
    width = SIZE[name]
    rows = []
    pairs = 0
    for group in GROUPS[name]:
        rr = get(W / name / f"{group}.json")
        for i in range(0, len(rr), width):
            history_flags(name, rr[i : i + width])
        rows += rr
        pairs += sum(r["paired82"] is not None for r in rr)
    fam = rows[::width]
    assert len({r["seed"] for r in fam}) == len(fam)
    shape = Counter((r["camera81"], r["tissue81"] > 1) for r in fam)
    assert len(shape) == 4 and set(shape.values()) == {len(fam) // 4}
    return rows, {
        "hands": len(fam),
        "slots": width,
        "links": pairs,
        "cameras": {
            f"{k[0]}_{'alto' if k[1] else 'base'}": v for k, v in sorted(shape.items())
        },
        "interventions": dict(Counter(r["condition"] for r in fam)),
        "variants": dict(Counter(r["mode"] for r in rows)),
    }


def signatures(rows):
    return tuple({r[k] for r in rows} for k in ("seed", "key", "sha"))


def main():
    assert __debug__
    seen = []
    result = {}
    for k in GROUPS:
        rows, report = collect(k)
        seen += rows
        result[k] = report
    exam = signatures(seen)
    assert len(seen) == 1920 and len(exam[0]) == 240 and len(exam[1]) == 1920
    write(HERE / "Familias.json", result)
    split = {}
    sources = {}
    encoded = {}
    for key, path in [
        ("continuo192", PREVIOUS / "continuo"),
        ("transferencia192", PREVIOUS / "continuo/transferencia"),
        ("contraste192", PREVIOUS / "contraste"),
        ("transferencia198", W.parents[1] / "ciclos198/transferencia"),
        ("frontera204", W.parents[1] / "ciclos204/frontera"),
        ("frontera210", W.parents[1] / "ciclos210/frontera"),
        ("fina210", W.parents[1] / "ciclos210/fina"),
        ("fuerte210", W.parents[1] / "ciclos210/fuerte"),
        ("frontera216", W.parents[1] / "ciclos216/frontera"),
        ("fina216", W.parents[1] / "ciclos216/fina"),
        ("fuerte216", W.parents[1] / "ciclos216/fuerte"),
    ]:
        f = path / "Manifiesto.json"
        r = get(f)
        assert r
        if key == "transferencia198":
            assert {row["seed"] for row in r} == set(range(10601001, 10601049)) and len(
                r
            ) == 192
        if key == "frontera204":
            assert {row["seed"] for row in r} == set(range(11200001, 11200065)) and len(
                r
            ) == 256
        if key.endswith(("210", "216")):
            cycle = key[-3:]
            first, count = (11600001, 64) if cycle == "210" else (12000001, 32)
            assert {x["seed"] for x in r} == set(range(first, first + count))
            assert len(r) == 4 * count
            keys = {(row["seed"], row["key"]): row["rgbSHA"] for row in r}
            assert len(set(keys.values())) == len(r)
            assert sources.setdefault(cycle, keys) == keys
            if path.name != "frontera":
                assert {row["crf"] for row in r} == {17 if path.name == "fina" else 35}
            # Un original con CRF 17 reaparece en la codificación fina.
            # La compresión puede borrar diferencias dentro de una mano.
            for row in r:
                old = encoded.setdefault(row["sha"], (path.name, row))
                assert old[1]["seed"] == row["seed"]
                if old[0] != path.name:
                    assert old[1]["key"] == row["key"]
                    assert old[1]["crf"] == row["crf"] == 17
        ids = signatures(r)
        assert len(ids[1]) == len(r)
        assert all(a.isdisjoint(b) for a, b in zip(exam, ids, strict=True))
        split[key] = {
            "hands": len(ids[0]),
            "clips": len(r),
            "distinctHashes": len(ids[2]),
            "overlapWith239": [0, 0, 0],
            "manifestSHA256": sha256(f.read_bytes()).hexdigest(),
        }
    write(HERE / "Separacion.json", split)
    print("Familias verificadas y separadas", split)


if __name__ == "__main__":
    main()
