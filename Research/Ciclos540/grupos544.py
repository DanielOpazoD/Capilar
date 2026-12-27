from rutas544 import WORK

GROUPS = {
    k: range(31074001 + 1000 * i, 31074001 + 1000 * i + n)
    for i, (k, n) in enumerate(
        [
            ("a", 72),
            ("b", 72),
            ("val", 24),
            ("d0", 24),
            ("d1", 24),
            ("d2", 24),
            ("d3", 24),
            ("h1", 24),
            ("h2", 24),
            ("h3", 24),
            ("r1", 32),
            ("r2", 32),
            ("neighbor", 40),
            ("x", 32),
            ("y", 32),
            ("z", 32),
        ]
    )
}
TRAIN = ["a", "b"]
DEV = ["d0", "d1", "d2", "d3"]
TEST = ["x", "y", "z"]


def root(s):
    return (
        WORK
        if s >= 31087001
        else WORK.parent / ("ciclos534" if s >= 31081001 else "ciclos528")
    ) / "banco"
