from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / "build/ciclos564"
TEST = dict(norte=(31114001, 64), sur=(31115001, 64), bifurca=(31116001, 48))


def fork(s):
    return 5 + (s - TEST["bifurca"][0]) % 3
