"""Auditoría espacial. Las trayectorias de referencia se emplean solo aquí."""

import json
from collections import Counter
from hashlib import sha256

import cv2 as cv
import numpy as np

import banco472
from mapas468 import WORK, LOCAL
from superficie468 import OFF, mesh, norm, light, predict


def one(seed, maps, raw_check):
    root = banco472.ROOT
    row = json.loads((root / "meta" / f"{seed}.json").read_text())[0]
    key = row["key"]
    clip = root / "clips" / (key + ".mp4")
    assert row["crf"] == 0 and row["sha"] == sha256(clip.read_bytes()).hexdigest()
    surf = maps[key]["surface"]
    result = dict(reason=surf["reason"])
    if raw_check:
        assert predict(clip) == maps[key]
    with (
        np.load(LOCAL / (key + ".npz"), allow_pickle=False) as z,
        np.load(WORK / "verdad" / f"{seed}.npz", allow_pickle=False) as truth,
    ):
        assert z["sha"].item() == truth["sha"].item() == row["sha"]
        if "reject" in truth:
            assert not surf["zones"]
            return result
        s = {
            k: z[k] for k in ("rest", "anchor", "centers", "affine", "valid", "frames")
        }
        assert np.array_equal(s["frames"][..., 2], truth["frames"])
        assert np.array_equal(s["rest"][..., 2], truth["rest"])
        direction = light.axis(s["rest"], s["anchor"])[0]
        basis = np.array([direction[::-1] * [1, -1], direction])
        grid, current, _, _ = mesh(s, basis)
        np.testing.assert_allclose(grid, truth["mesh"], atol=1e-6)
        target = truth["trajectory"][:, -49:]
        affine = s["centers"][:, None, :] + (OFF @ basis) @ s["affine"]
        orig = norm(affine - target)
        new = norm(current - target)
        full = s["valid"][:, None] & (norm(OFF) <= 18)[None]
        result.update(
            maxInverse=float(truth["maxerr"]),
            allAffine=float(orig[full].mean()),
            allMesh=float(new[full].mean()),
        )
        if not surf["zones"]:
            return result
        ids = np.array([p["id"] for p in surf["zones"]])
        assert np.allclose(grid[ids], np.array([p["xy"] for p in surf["zones"]]))
        use = np.array([[x is not None for x in p["curve"]] for p in surf["zones"]]).T
        assert use[0].all() and full[:, ids][use].all()
        mass = truth["mass"]
        result.update(
            n=len(ids),
            pairs=int(use.sum()),
            affine=float(orig[:, ids][use].mean()),
            mesh=float(new[:, ids][use].mean()),
            anchor=float(norm(s["anchor"] - truth["atlas"][0])),
            centroid=float(norm(np.asarray(surf["centroid"]) - truth["atlas"][0])),
            nine=float(mass[norm(OFF) <= 7.1].sum()),
            captured=float(mass[ids].sum()),
            fullDisk=float(mass[norm(OFF) <= 18].sum()),
        )
    return result


def compare(rows, old, new):
    if not rows:
        return None
    a = np.array([r[old] for r in rows])
    b = np.array([r[new] for r in rows])
    delta = b - a
    rng = np.random.default_rng(468)
    means = delta[rng.integers(len(rows), size=(10000, len(rows)))].mean(1)
    return dict(
        hands=len(rows),
        **{old: float(a.mean()), new: float(b.mean())},
        diff=float(delta.mean()),
        lower=int((delta < 0).sum()),
        higher=int((delta > 0).sum()),
        bootstrap95=np.quantile(means, [0.025, 0.975]).tolist(),
    )


def summary(rows):
    all_geometry = [r for r in rows if "maxInverse" in r]
    selected = [r for r in rows if "n" in r]
    return dict(
        hands=len(rows),
        status=dict(Counter(r["reason"] for r in rows)),
        maxInverse=max((r["maxInverse"] for r in all_geometry), default=None),
        meshAll=compare(all_geometry, "allAffine", "allMesh"),
        meshSelected=compare(selected, "affine", "mesh"),
        center=compare(selected, "anchor", "centroid"),
        pairs=sum(r["pairs"] for r in selected),
        averages={
            k: float(np.mean([r[k] for r in selected]))
            for k in ("n", "nine", "captured", "fullDisk")
        }
        if selected
        else None,
    )


def evaluate(tag):
    maps = json.loads((WORK / f"superficie472{tag}.json").read_text())
    assert len(maps) == 9 * len(banco472.GROUPS[tag])
    return [one(seed, maps, i == 0) for i, seed in enumerate(banco472.GROUPS[tag])]


def history():
    count = 0
    for tag in ("desarrollo", "extra", "examen", "replica"):
        old = json.loads(
            (WORK.parent / "ciclos462" / f"centro466{tag}.json").read_text()
        )
        new = json.loads((WORK / f"superficie466{tag}.json").read_text())
        assert old == {k: v["center"] for k, v in new.items()}
        count += len(old)
    return count


if __name__ == "__main__":
    assert __debug__
    cv.setNumThreads(1)
    groups = {tag: evaluate(tag) for tag in ("desarrollo", "examen", "replica")}
    groups["examenReplica"] = groups["examen"] + groups["replica"]
    report = {k: summary(g) for k, g in groups.items()}
    report["centros466Identicos"] = history()
    text = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
    (WORK / "Geometria468.json").write_text(text + "\n")
    print(text)
