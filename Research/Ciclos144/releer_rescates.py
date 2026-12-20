"""Comprobar desde el MP4 las nuevas cifras y la pareja idéntica de la réplica."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from bancos144 import CACHE, ROOT, read, write
from invariante148 import read_one
from puerta135 import message


def compare(r):
    actual = read_one(CACHE / "replica/estres/reto/clips" / (r["key"] + ".mp4"))
    expected = message(r["extra"])
    return dict(
        key=r["key"],
        actual=actual,
        expected=expected,
        match=actual == expected if r["extra"] else not actual.startswith("T90 "),
    )


if __name__ == "__main__":
    rows = read(ROOT / "r148r/Lecturas.json")
    test = [
        r
        for r in rows
        if (r["extra"] and not r["event"]) or (r["seed"] == 7000005 and r["slot"] < 2)
    ]
    with ProcessPoolExecutor(4) as p:
        logs = list(p.map(compare, test))
    print(len(logs), sum(not r["match"] for r in logs))
    write(ROOT / "r148r/Relectura.json", logs)
    assert all(r["match"] for r in logs)
