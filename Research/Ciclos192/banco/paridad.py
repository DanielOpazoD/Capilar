"""Paridad numérica retrospectiva sin medir aciertos ni usar el examen 197."""

from preparar import W, historical, read, one_thread, np


def check():
    bank = W.parents[1] / "ciclos186/banco"
    k = "deriva"
    rows = read(bank / k / "registros.json")
    x = np.load(bank / k / "x.npy")
    r = historical(bank, k, rows, x)
    expected = read(bank / k / "Lecturas.json")
    assert len(expected) == len(r) == 192
    for old, new in zip(expected, r, strict=True):
        for field in ("key", "onset", "idx", "last", "prior154"):
            assert old[field] == new[field], (new["key"], field)
        assert old["diagnostic"].get("anatomy") == new["diagnostic"].get("anatomy")
    print("Paridad exacta de 136, 154 y anatomía", len(r))


if __name__ == "__main__":
    one_thread()
    check()
