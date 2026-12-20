"""Los tres controles emparejados del 161 son material de regresión, ajeno al examen."""

from lector166 import Reader
from bancos162 import ROOT, read, write
import torch

if __name__ == "__main__":
    torch.set_num_threads(1)
    directory = ROOT.parents[1] / "build/ciclos156/161/prueba/clips"
    source = read(ROOT.parent / "Ciclos156/r161/ParejasFalsos.json")
    reader = Reader()
    out = []
    for row in source:
        clip = directory / (row["key"] + ".mp4")
        assert clip.is_file()
        out.append(dict(key=row["key"], mode=row["mode"], **reader.analyze(clip)))
    write(ROOT / "r166/Regresion.json", out)
    print(out)
