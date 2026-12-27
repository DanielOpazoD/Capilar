"""Materializar una vista de las parejas lentas después de evaluar. Sin datos de personas."""

import json
from pathlib import Path
from contraste281 import pairs
from metricas281 import ROOT, read


def generate():
    from reticula276 import T, raw, matrix, TRIAL, EXTRA
    from zonas266 import predict
    from campo277 import field
    from optica278 import summary
    from perfil276 import infer
    import torch

    torch.set_num_threads(1)
    from observacion274 import predict as reconstruct
    import numpy as np

    model = dict(np.load(ROOT.parent / "Ciclos264" / "Optica266.npz"))
    optical = dict(np.load(ROOT.parent / "Ciclos270/Optica274.npz"))
    allcases = []
    for bank in [*TRIAL, EXTRA]:
        confirm = bank == EXTRA
        home = T / "confirmacion" if confirm else T
        with np.load(home / "banco/luz" / (bank[1:] + ".npz")) as f:
            reference = dict(zip(f["keys"], f["canonical"]))

        def pct(x):
            return np.rint((1 - x) * 10000).astype(int).tolist()

        cases = read(ROOT / "lecturas" / (bank + ".json"))
        idx = {r["key"]: r["index"] for r in read(matrix(bank) / (bank + ".json"))}
        onset = np.load(matrix(bank) / (bank + ".npz"))["start"]
        a = raw(bank)
        out = np.concatenate(
            [predict(a[j : j + 128], model) for j in range(0, len(a), 128)]
        )
        profile = np.load(matrix(bank) / (bank + ".npz"))["profile"]
        enhanced, _ = reconstruct(profile, out, optical)
        h = field(a)
        measured = summary(h, dict(np.load(ROOT / "curvaRobusta278.npz")))[:, :, 0]
        flat = summary(h, dict(np.load(ROOT / "planaRobusta278.npz")), False)[:, :, 0]
        neural = infer(profile)[1]
        for r in cases:
            i = idx[r["key"]]
            result = dict(
                key=r["key"],
                signal=pct(reference[r["key"]]),
                via=r["via"],
                t=[
                    round(r[k]["t90"], 4) if r[k] else None
                    for k in ("244", "274", "280")
                ],
            )
            if i is not None:
                result.update(
                    offset=round(float(onset[i] - r["start"]), 6),
                    measured=pct(measured[i]),
                    flat=pct(flat[i]),
                    neural=pct(neural[i]),
                    previous=pct(enhanced[i]),
                    original=pct(np.median(out[i, :, :, 2], axis=1)),
                )
            r["view"] = result
        allcases.extend(cases)
    data = []
    for confirm, file in enumerate(["Gemelos281.csv", "GemelosConfirmacion.csv"]):
        for a, b, v in pairs(allcases, file):
            if not 6 <= a["T"] < 8:
                continue
            data.append(
                dict(
                    id=len(data) + 1,
                    bank=confirm,
                    hand=int(v["seed"]),
                    condition=v["intervention"],
                    same=v["sameFile"].lower() == "true",
                    glove=v["gloved"].lower() == "true",
                    truth=round(a["T"], 6),
                    limit=round(float(v["maxOnGrid"]) * 100, 4),
                    a=a["view"],
                    b=b["view"],
                )
            )
    Path(ROOT / "Curvas.json").write_text(
        json.dumps(data, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
        + "\n"
    )


def verify():
    rows = read(ROOT / "Curvas.json")
    assert len(rows) == 640 and sum(v["bank"] for v in rows) == 192
    byKey = {
        v["key"]: v
        for k in ("N173", "Nderiva", "Nestres", "Oestres")
        for v in read(ROOT / "lecturas" / (k + ".json"))
    }
    for i, v in enumerate(rows, 1):
        assert v["id"] == i and abs(max(v["b"]["signal"]) / 100 - v["limit"]) < 0.006
        for side in ("a", "b"):
            u = v[side]
            record = byKey[u["key"]]
            assert len(u["signal"]) == 38 and (
                "measured" not in u or len(u["measured"]) == 38
            )
            assert (
                record["T"] is None
                if side == "b"
                else abs(record["T"] - v["truth"]) < 1e-5
            )
            if "measured" in u:
                assert all(
                    len(u[name]) == 38
                    for name in ("original", "neural", "flat", "previous")
                )
                assert (
                    abs(1 - sum(u["neural"][-6:]) / 60000 - record["scores"][11])
                    < 0.00006
                )
                # El CSV guarda la media de las dos últimas mitades.
                measured = 1 - sum(u["measured"][-6:]) / 60000
                assert abs(measured - record["scores"][9]) < 0.00006, (
                    measured,
                    record["scores"][9],
                )
            for k, t in zip(["244", "274", "280"], u["t"], strict=True):
                assert t == (round(record[k]["t90"], 4) if record[k] else None)
    print("640 parejas de curvas comprobadas")


if __name__ == "__main__":
    import sys

    if "--generar" in sys.argv:
        generate()
    verify()
