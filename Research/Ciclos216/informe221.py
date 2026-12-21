"""Panel sin conexión y CSV por toma desde decisiones guardadas."""

from comparar221 import ROOT, read, group, series, compare
import numpy as np
import csv, json


def motion():
    rows = group("Movimiento")
    out = {}
    for label in ("original", "reverse"):
        valid = [r for r in rows if r[label]]
        result = dict(
            total=len(rows),
            visible=len(valid),
            supported=sum(r[label]["supported"] for r in valid),
        )
        if label == "original":
            err = [abs(r[label]["motion"] - r["reference"]) for r in valid]
            result.update(
                mae=float(np.mean(err)) if err else None, good=sum(e < 0.1 for e in err)
            )
        out[label] = result
    return out


def convert(x):
    if x is None:
        return ""
    return str(round(float(x), 6)).replace(".", ",")


def flatten(r):
    return (
        [r["key"], r["T"]]
        + [r[k]["t90"] if r[k] else None for k in ("214", "220")]
        + [r["route220"]]
        + [bool(compare(r, k)[1]) for k in ("214", "220")]
    )


def create():
    rows, panels, old = series()
    data = group("Resultado")
    groups = {"total": rows, **panels, **old}
    with (ROOT / "Tomas.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerow(
            ["Serie", "Mano simulada", "Clave", "T90 simulado (s)", "Ruta 220"]
            + [
                f"{k} {s}"
                for k in ["214", "220"]
                for s in (
                    "Fecha interna (s)",
                    "Fecha de confirmación desde retirada real (s)",
                    "Error firmado (s)",
                    "Falso positivo",
                )
            ]
        )
        for groupid, groupRows in groups.items():
            for r in groupRows:
                v = [groupid, r["seed"], r["key"], convert(r["T"]), r["route220"]]
                for k in ["214", "220"]:
                    if not r[k]:
                        v.extend(["", "", "", 0])
                        continue
                    e, fp = compare(r, k)
                    v.extend(
                        [
                            convert(r[k]["t90"]),
                            convert(r[k]["at"] - r["start"]),
                            convert(r[k]["t90"] - r["T"]) if np.isfinite(e) else "",
                            int(fp),
                        ]
                    )
                w.writerow(v)
    with (ROOT / "Cierres.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerow(
            [
                "Serie",
                "Clave",
                "T90 simulado (s)",
                "Cierres observados",
                "Fecha 211 (s)",
                "Confirmación 211 (s)",
                "Fecha 219 (s)",
                "Confirmación 219 (s)",
                "Cifra al usar referencia 1",
                "Cifra al usar referencia 2",
            ]
        )
        for i, r in enumerate(group("Prefijos")):
            line = ["221" if i < 640 else "frontera", r["key"], convert(r["T"]), r["n"]]
            for k in ("211", "219"):
                line.extend(
                    [convert(r[k]["t90"]), convert(r[k]["at"] - r["start"])]
                    if r[k]
                    else ["", ""]
                )
            w.writerow(
                line
                + [int(bool(r.get("ref" + str(j)))) if r["n"] else "" for j in range(2)]
            )
    obj = dict(
        criteria=data["criteria"],
        series={k: [flatten(r) for r in records] for k, records in groups.items()},
        motion=motion(),
        timing=data["progressive"]["total"],
        public=group("Publicos"),
    )
    s = (
        (ROOT / "Panel.in.html")
        .read_text()
        .replace(
            "__DATA__",
            json.dumps(
                obj, ensure_ascii=False, allow_nan=False, separators=(",", ":")
            ).replace("</", "<\\/"),
        )
    )
    (ROOT / "Panel.html").write_text(s)
    print("Movimiento", obj["motion"])


if __name__ == "__main__":
    create()
