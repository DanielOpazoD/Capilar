"""Anexar pares de descriptores del ciclo 150 sin fechas ni identidades como entradas."""

from pathlib import Path
import hashlib, json, numpy as np
from campo150 import extra

root = Path(__file__).resolve().parent
build = root.parents[1] / "build"
A = build / "ciclos150"
dest = build / "ciclos156/157"


def read(p):
    return json.loads(p.read_text())


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def prepare():
    dest.mkdir(exist_ok=True, parents=True)
    prior = root.parent / "Ciclos150"
    inputs = read(prior / "r152/Banco.json")
    bank = A / "152/banco152.npz"
    assert sha(bank) == inputs["sha"]
    keys = [key for item in read(prior / "r150/Codec.json") for key in item["keys"]]
    with np.load(bank) as d:
        data = dict(d)
    arr = []
    places = [A / "estres", *[A / "codec" / l for l in ["crf18", "hevc10", "rgb0"]]]
    for k in keys:
        sample = []
        for p in places:
            with np.load(p / "raw" / (k + ".npz")) as f:
                sample.append(f["x"])
        if all(v.size for v in sample):
            arr.append(np.stack(sample))
    x = np.stack(arr)
    assert x.shape == (188, 4, 39, 150, 4)
    a = np.concatenate(
        [extra(g) for g in np.array_split(x.reshape(-1, 39, 150, 4), 24)]
    ).reshape(188, 4, 38, 66)
    data["comprimido"] = a[:, :3].reshape(-1, 38, 66)
    data["directo"] = a[:, 3].repeat(3, axis=0)
    out = dest / "banco157.npz"
    np.savez(out, **data)
    inputs.update(
        parent=inputs["sha"],
        sha=sha(out),
        pairs=564,
        source="Ciclos150/r150/Codec.json",
        pairShape=[564, 38, 66],
    )
    (root / "r157/Banco.json").write_text(json.dumps(inputs, indent=1) + "\n")
    print(inputs["sha"], a.shape, a.dtype)


if __name__ == "__main__":
    prepare()
