"""Auditoría pareada de la cámara. No adapta el lector ni fija umbrales."""

import csv
import hashlib
import json
from collections import Counter
import cv2 as cv
import numpy as np
from camara79 import ARMS, HERE, HOME, jobs, frames
from evaluar61 import score, stats
from base74 import available
from realismo78 import WORK, metrics, geometry


def med(x):
    return float(np.median(x)) if len(x) else None


def read_data():
    rows = []
    fields = []
    profiles = []
    materials = []
    for path, m, j in jobs():
        d = HOME / m["key"]
        r = json.loads((d / "res.json").read_text())
        assert r["key"] == m["key"] and r["T"] == m["T"] and r["index"] == j
        with np.load(d / "datos.npz", allow_pickle=False) as ds:
            if ds["raw"].size:
                fields.append(
                    {k: ds[k] for k in ds.files if k not in ARMS and k != "gains"}
                )
            profiles.append(
                np.stack(
                    [
                        ds[a] if a in ds else np.full((38, 13, 24), np.nan, "f")
                        for a in ARMS
                    ]
                )
            )
            for name, z in r["arms"].items():
                assert z["profile"] == (name in ds)
                if z["profile"]:
                    assert (
                        ds[name].shape == (38, 13, 24) and np.isfinite(ds[name]).all()
                    )
                event = (
                    {"at": z["at"], "t90": z["emission"]}
                    if z["emission"] is not None
                    else None
                )
                z.update(score(r, event))
        rows.append(r)
        if j == 0:
            source = WORK / (m["key"] + ".json")
            g = (
                json.loads(source.read_text())
                if source.exists()
                else geometry(path.parents[1].name, m)
            )
            assert g is not None
            selection = set(
                range(round(m["start"] * 30) + 15, round(m["start"] * 30) + 46, 3)
            )
            readings = {}
            for name in ARMS:
                vid = path if name == "original" else d / (name + ".mp4")
                sample = []
                for i, im in frames(vid):
                    if i in selection:
                        sample.append(im)
                    if len(sample) == 11:
                        break
                assert len(sample) == 11
                readings[name] = metrics(sample, g)
            materials.append(readings)
    if len(rows) == 64:
        x = np.stack(profiles)
        valid = np.array([[r["arms"][a]["profile"] for a in ARMS] for r in rows], bool)
        est = np.array([[r["arms"][a]["origin"] for a in ARMS] for r in rows], float)
        assert (
            np.array_equal(valid, np.isfinite(x).all(axis=(2, 3, 4)))
            and np.isfinite(est[valid]).all()
        )
        np.savez_compressed(
            HOME / "perfiles79.tmp.npz",
            key=np.asarray([r["key"] for r in rows]),
            arms=np.asarray(ARMS),
            x=x,
            available=valid,
            start=est,
        )
        (HOME / "perfiles79.tmp.npz").replace(HOME / "perfiles79.npz")
    return (
        rows,
        {k: np.stack([item[k] for item in fields]) for k in fields[0]},
        materials,
    )


def describe(rows):
    output = {}
    for name in ARMS:
        pairs = [(r, r["arms"][name]) for r in rows]
        data = stats(pairs)
        data["profiles"] = sum(z["profile"] for _, z in pairs)
        data["reasons"] = dict(Counter(z["reason"] for _, z in pairs))
        output[name] = data
    return output


def paired(rows, a, b):
    pairs = [(r, r["arms"][a], r["arms"][b]) for r in rows]
    common = [(x, y) for _, x, y in pairs if x["valid"] and y["valid"]]
    common_profiles = [(r, x, y) for r, x, y in pairs if x["profile"] and y["profile"]]
    conditional = np.asarray(
        [
            abs(y["time"] + y["origin"] - x["time"] - x["origin"])
            for r, x, y in common_profiles
            if r["T"] is not None
        ]
    )
    prob = np.asarray([abs(y["prob"] - x["prob"]) for r, x, y in common_profiles])
    shift = np.asarray([abs(x["emission"] - y["emission"]) for x, y in common])
    return dict(
        commonValid=len(common),
        medianAbsShiftSeconds=med(shift),
        shiftGeHalf=int((shift >= 0.5).sum()),
        gained=sum(y["valid"] and not x["valid"] for _, x, y in pairs),
        lost=sum(x["valid"] and not y["valid"] for _, x, y in pairs),
        hitGained=sum(y["hit"] and not x["hit"] for _, x, y in pairs),
        hitLost=sum(x["hit"] and not y["hit"] for _, x, y in pairs),
        newFP=sum(y["fp"] and not x["fp"] for _, x, y in pairs),
        commonProfiles=len(common_profiles),
        medianAbsMassShift=med(prob),
        classChange=sum(
            (x["prob"] >= 0.5) != (y["prob"] >= 0.5) for _, x, y in common_profiles
        ),
        pairedPositiveProfiles=len(conditional),
        medianAbsConditionalShiftSeconds=med(conditional),
        conditionalShiftGeHalf=int((conditional >= 0.5).sum()),
        onsetShiftGeQuarter=sum(
            abs(x["origin"] - y["origin"]) >= 0.25 for _, x, y in common_profiles
        ),
    )


def twin_margin(rows):
    result = {}
    for name in ARMS:
        for strat in (0, 2):
            gaps = []
            for a, b in zip(rows[strat::4], rows[strat + 1 :: 4], strict=True):
                assert (
                    a["T"]
                    and b["T"] is None
                    and a["seed"] == b["seed"]
                    and a["glove"] == b["glove"]
                )
                p = a["arms"][name]
                n = b["arms"][name]
                if p["profile"] and n["profile"]:
                    gaps.append(p["prob"] - n["prob"])
            result[name + ("_slow" if strat else "_fast")] = dict(
                pairs=len(gaps),
                greater=sum(g > 0 for g in gaps),
                ties=sum(g == 0 for g in gaps),
                medianMargin=med(gaps),
            )
    return result


def fidelity(materials):
    ref = json.loads((HERE.parent / "Observacion78" / "Realismo.json").read_text())[
        "metrics"
    ]
    ret = {}
    for k in (
        "red",
        "green",
        "blue",
        "near_ceiling_r",
        "texture_pct",
        "delta_green",
        "crease_contrast_pct",
        "delta_rg",
    ):
        f = "d18_" + k
        target = ref[f]["example"]
        ret[f] = {"example": target}
        for name in ARMS:
            values = np.array([s[name][f] for s in materials])
            ret[f][name] = dict(
                median=med(values),
                medianAbsDeviationFromExample=med(abs(values - target)),
            )
    return ret


def quality_pairs():
    with (
        np.load(HOME / "q79.npz", allow_pickle=False) as g,
        np.load(HOME / "perfiles79.npz", allow_pickle=False) as p,
    ):
        q = g["q"]
        fields = g["fields"].tolist()
        gate = g["base74"]
        av = p["available"]
        np.testing.assert_array_equal(g["arms"], p["arms"])
        np.testing.assert_array_equal(g["key"], p["key"])
        np.testing.assert_array_equal(av, np.isfinite(q[:, :, 0]))
    out = {}
    for i, arm in enumerate(ARMS):
        qs = [dict(zip(fields, vector, strict=True)) for vector in q[av[:, i], i]]
        assert sum(available(u) for u in qs) == gate[:, i].sum()
        out[arm] = dict(
            overClip=sum(int(u["clip"] > 0.22) for u in qs),
            passWhenIgnoringClip=sum(int(available(dict(u, clip=0.0))) for u in qs),
        )
    for i, a in enumerate(ARMS):
        for j, b in enumerate(ARMS[i + 1 :], i + 1):
            active = av[:, i] & av[:, j]
            x, y = q[active, i], q[active, j]
            changed = ~np.isclose(x, y, atol=1.0e-6, rtol=1.0e-6, equal_nan=True)
            out[a + "_" + b] = dict(
                lost=int((av[:, i] & ~av[:, j]).sum()),
                gained=int((av[:, j] & ~av[:, i]).sum()),
                both=int(active.sum()),
                changed=int(changed.any(1).sum()),
                wouldPassBefore=int(gate[:, i].sum()),
                wouldPassAfter=int(gate[:, j].sum()),
                gateLost=int((gate[:, i] & ~gate[:, j]).sum()),
                gateGained=int((~gate[:, i] & gate[:, j]).sum()),
                metrics={
                    f: dict(
                        changed=int(changed[:, k].sum()),
                        medianBefore=med(x[:, k]),
                        medianAfter=med(y[:, k]),
                        medianAbsShift=med(np.abs(x[:, k] - y[:, k])),
                    )
                    for k, f in enumerate(fields)
                },
            )
    return out


def zones(ds):
    raw = ds["raw"]
    assert np.array_equal(raw, ds["preCodec"][:, :, 0])
    assert np.array_equal(raw, ds["pix_original"])
    data = []
    for z in [-1, *range(13)]:
        sel = slice(None) if z == -1 else slice(z, z + 1)
        for c, name in enumerate("RGB"):
            hard = ds["fluxClip"][:, :, sel, :, c]
            textured = np.ptp(raw[:, :, sel, :, c], axis=-1) > 0
            row = dict(
                zone=z,
                channel=name,
                windows=int(textured.size),
                differentOriginally=int(textured.sum()),
                clip=float(hard.mean()),
                fullClip=float(hard.all(-1).mean()),
            )
            for i, arm in enumerate(ARMS):
                before = raw if arm == "original" else ds["preCodec"][:, :, i - 1]
                flat = np.ptp(before[:, :, sel, :, c], axis=-1) == 0
                decoded = ds["pix_" + arm][:, :, sel, :, c]
                row["flat_" + arm] = float(flat[textured].mean())
                row["near_" + arm] = float((decoded >= 250).mean())
                if arm == "calida" and hard.any():
                    row["clipNotNear"] = float((decoded[hard] < 250).mean())
            row.setdefault("clipNotNear", None)
            data.append(row)
    return data


if __name__ == "__main__":
    rows, ds, materials = read_data()
    assert len(rows) == 64 and len(materials) == 16
    zone = zones(ds)
    with (HERE / "camara_zonas79.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, zone[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(zone)
    report = dict(
        clips=len(rows),
        seeds=len(set(r["seed"] for r in rows)),
        rgbClips=len(ds["raw"]),
        materialClips=len(materials),
        quality=quality_pairs(),
        twins=twin_margin(rows),
        total=describe(rows),
        slow=describe([r for r in rows if (r["T"] or 0) >= 6]),
        glove=describe([r for r in rows if r["glove"]]),
        bare=describe([r for r in rows if not r["glove"]]),
        contrasts={
            a + "_" + b: paired(rows, a, b)
            for i, a in enumerate(ARMS)
            for b in ARMS[i + 1 :]
        },
        aggregate=zone[:3],
        matchExample=fidelity(materials),
        opencv=cv.__version__,
        manifest=hashlib.sha256("".join(r["key"] for r in rows).encode()).hexdigest(),
    )
    (HERE / "camara79.json").write_text(
        json.dumps(report, allow_nan=False, indent=1, ensure_ascii=False) + "\n"
    )
