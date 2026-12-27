"""Resultados auditables y entrega. Nunca incluir imágenes particulares."""

import csv
import shutil

from banco67 import HERE, OUT, ROOT, save
from evaluar67 import bootstrap, metrics
from relevo67 import POLICY, manifest, read

TEST = ("examen", "camara", "replica")


def pooled(rows):
    def m(a):
        return {k: metrics(a, k) for k in ("base", "first", "zonas")}

    slow = [r for r in rows if r["case"] == "lento"]
    out = dict(
        total=m(rows),
        hands=len(rows) // 6,
        slow=m(slow),
        extra=m([r for r in rows if r["new"]]),
        uncertainty=bootstrap(rows),
        slowUncertainty=bootstrap(slow),
    )
    for axis in ["condition", "glove", "fingers", "law", "case", "reason"]:
        out[axis] = {
            str(k): m([r for r in slow if r[axis] == k]) for k in sorted({r[axis] for r in slow})
        }
    out["bands"] = {str(n): m([r for r in slow if n <= r["T"] < n + 1]) for n in (6, 7, 8, 9)}
    out["addedTimes"] = [
        dict(
            seed=r["seed"],
            condition=r["condition"],
            glove=r["glove"],
            T=r["T"],
            estimate=r["zonas"]["seconds"],
            error=r["zonas"]["error"],
            at=r["at"] - r["start"],
            fp=r["newFP"],
        )
        for r in rows
        if r["new"]
    ]
    return out


def aggregate(data):
    result = {}
    for k in [
        "e",
        "still",
        "raw",
        "outlier",
        "rawOutlier",
        "late",
        "rawLate",
        "initial",
        "onset",
        "local",
        "ids",
    ]:
        n = sum(r[k]["n"] for r in data)
        result[k] = dict(n=n, mean=sum(r[k]["n"] * r[k]["mean"] for r in data) / n)
    return result


def produce():
    cfg = read(POLICY)
    assert cfg["sources"] == manifest()
    report = dict(
        policy=cfg["rule"],
        groups={},
        sets={},
        network=read(ROOT / "Prefijos.json"),
        perturbations=read(ROOT / "Perturbaciones.json"),
        cloud=read(HERE / "Nube.json"),
    )
    seeds = set()
    files = set()
    hold = []
    for name in ("entrena", "verifica", "puente", "ajuste", *TEST):
        meta = read(ROOT / (name + ".json"))
        ids = {r["seed"] for r in meta}
        hashes = {r["sha"] for r in meta}
        assert not ids & seeds and not hashes & files and len(hashes) == len(meta)
        seeds.update(ids)
        files.update(hashes)
        report["sets"][name] = dict(
            hands=len(ids),
            films=len(meta),
            samples=sum(r["frames"] for r in meta),
            identicalPairs=sum(r.get("shared", 0) for r in meta),
        )
        if name not in (*TEST, "ajuste"):
            continue
        group = read(ROOT / f"{name}-estable.json")
        original = read(ROOT / f"{name}-resultados.json")
        records = read(ROOT / f"{name}-conservadas.json")
        assert [v["key"] for v in records] == [v["key"] for v in meta]
        assert not original["lost"]
        for r in records:
            if r["base"]["seconds"] is not None:
                assert r["base"] == r["first"] == r["zonas"]
                assert r["at"] == r["priorAt"] and r["onset"] == r["priorOnset"]
            if r["new"]:
                assert r["first"]["seconds"] == r["zonas"]["seconds"]
        group.update(
            track=read(ROOT / f"{name}-rastreo.json"),
            crop=read(ROOT / f"{name}-recorte.json"),
            origin=read(ROOT / f"{name}-ancla.json"),
            initialFP=original["newErrors"],
            firstPass=original["pass"],
            fixed=original["total"]["fijo"],
            twins=original["twins"],
        )
        report["groups"][name] = group
        if name in TEST:
            hold.extend(records)
    report.update(uniqueHands=len(seeds), uniqueVideos=len(files))
    overall = pooled(hold)
    data = [report["groups"][name]["track"] for name in TEST]
    overall["track"] = aggregate(data)
    overall["twins"] = dict(
        wins=sum(v["pairs"]["largerEnd"] for v in data),
        n=sum(v["pairs"]["n"] for v in data),
        maxPre=max(v["pairs"]["maxBefore"] for v in data),
    )
    report["groups"]["all"] = overall
    report["passed"] = all(report["groups"][k]["pass"] for k in TEST) and not any(
        v["fp"] for v in report["perturbations"]
    )
    report["versions"] = dict(base="63 protegido", first="67 inicial", zonas="67 con cinco orígenes")
    print("Manos y videos", len(seeds), len(files), "Pasa", report["passed"])
    print("Total", overall["total"])
    print("Lento", overall["slow"])
    print("Nuevos", overall["extra"]["zonas"])
    contrast = read(HERE / "Contraste.json")
    assert contrast["anclado"]["total"] == overall["total"]["zonas"]
    assert contrast["anclado"]["slow"] == overall["slow"]["zonas"]
    report["opticalAudit"] = contrast
    replay = read(HERE / "Reproduccion.json")
    assert replay["videos"] == len(hold) and not replay["differences"] and replay["maxDelta"] < 0.001
    report["replay"] = replay
    save(HERE / "Resultados.json", report)
    # Mantener la partición para que una fila pueda verificarse en el registro de la prueba original.
    merged = []
    for name in TEST:
        with (OUT / f"{name}-estable.csv").open(encoding="utf-8-sig", newline="") as f:
            merged.extend({"particion": name, **row} for row in csv.DictReader(f))
    assert len(merged) == len(hold)
    for line, original in zip(merged, hold, strict=True):
        assert line["sha"] == original["sha"]
        assert line["estable_fp"] == str(original["zonas"]["fp"])
        assert line["estable_hit"] == str(original["zonas"]["hit"])
    with (OUT / "Evaluacion-67.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, list(merged[0]))
        w.writeheader()
        w.writerows(merged)
    for f in (
        "Resultados.json",
        "Contraste.json",
        "Reproduccion.json",
        "Nube.json",
        "Politica.json",
        "Entrenamiento.json",
        "Ver-Zonas-67.command",
        "Plan.md",
        "Adenda.md",
        "Replicar.md",
    ):
        shutil.copy2(HERE / f, OUT / f)
    if (HERE / "README.md").exists():
        shutil.copy2(HERE / "README.md", OUT / "Estudio.md")


if __name__ == "__main__":
    produce()
