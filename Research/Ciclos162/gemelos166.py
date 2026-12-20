"""Prueba adicional de identificabilidad. La decisión principal ya está sellada."""

import hashlib
from bancos162 import CACHE, ROOT, read, write
from lector166 import Reader


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run():
    reader = Reader()
    rows = read(CACHE / "estres/reto/8000076.json")[:2]
    assert rows[0]["T"] and not rows[1]["T"]
    result = []
    for j, row in enumerate(rows):
        c = CACHE / "estres/reto/clips" / (row["key"] + ".mp4")
        d = CACHE / "gemelos" / (str(j) + ".mp4")
        result.append(
            dict(
                key=row["key"],
                slot=j,
                T=row["T"],
                compressedSHA=digest(c),
                directSHA=digest(d),
                original=reader.analyze(c),
                direct=reader.analyze(d, True),
                auto=reader.analyze(d),
            )
        )
    assert result[0]["compressedSHA"] == result[1]["compressedSHA"]
    assert result[0]["directSHA"] != result[1]["directSHA"]
    assert result[0]["original"] == result[1]["original"]
    write(ROOT / "r166/Gemelos.json", result)
    print([a["direct"]["reason"] for a in result], result[0]["original"]["reason"])


if __name__ == "__main__":
    run()
