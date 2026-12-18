"""Comparación cerrada de 72, siempre por la misma identidad y con todos los originales."""

import csv
from collections import Counter

from capas66 import save
from evaluar61 import score, stats
from evaluar70 import paired

from banco72 import HERE, TEST
from limites72 import audit
from lotes72 import LEGACY, table
from politica72 import checked, decide
from senales72 import describe


def batch(name, cfg):
    for r, base, p, h in table(name):
        v, s, q = p.get("reference"), p.get("signal"), p.get("trial")
        e, why = decide(v, s, q, h, cfg)
        a = describe(v, s, q, h) if h else None
        new = base or e
        assert not base or new is base
        if e:
            assert 0 < e["t90"] <= 9.90 and abs(e["at"] - v["start"] - 9.90) < 1e-7
        yield dict(
            name=name,
            r=r,
            base=score(r, base),
            new=score(r, new),
            extra=bool(e and not base),
            proposal=score(r, e),
            why=why,
            a=a,
            start=v and v["start"],
            h=h,
        )


def report(rows):
    def res(key, subset):
        return stats([(v["r"], v[key]) for v in subset])

    a = res("base", rows)
    b = res("new", rows)
    added = res("new", [v for v in rows if v["extra"]])
    changed = [v["r"]["key"] for v in rows if v["new"]["fp"] and not v["base"]["fp"]]
    for k in ("valid", "hit", "fp"):
        assert a[k] + added[k] == b[k]
    assert len(changed) == added["fp"]
    return dict(
        base=a,
        new=b,
        added=added,
        newFP=len(changed),
        identities=changed,
        hands=len({v["r"]["seed"] for v in rows}),
        eligible=sum(bool(v["h"]) for v in rows),
        rejected=dict(Counter(v["why"] for v in rows if not v["base"]["seconds"])),
    )


def branches(rows):
    """Criterios desnudos de laboratorio, todos bajo la misma primera criba de 71."""
    out = {}
    for k in ("rb", "green", "rgb", "todos", "mayoria"):
        pairs = []
        for r in rows:
            a = r["a"]
            e = None
            if a:
                total = sum(a[j] > 0 for j in ("rb", "green", "rgb"))
                if total >= 2 if k == "mayoria" else total == 3 if k == "todos" else a[k] > 0:
                    t = a["time"] if k in ("todos", "mayoria") else a[k + "T"]
                    e = dict(t90=t, at=r["start"] + 9.90)
            pairs.append((r["r"], score(r["r"], e)))
        out[k] = stats(pairs)
    return out


def diagnostics(rows):
    """Medir la ordenación del par en la intersección de lecturas, sin tratar pares como sujetos."""
    pairs = []
    for i in range(0, len(rows), 6):
        chunk = rows[i : i + 6]
        assert len({v["r"]["seed"] for v in chunk}) == 1
        for j in (0, 2):
            y, n = chunk[j : j + 2]
            assert y["r"]["T"] is not None and n["r"]["T"] is None
            if n["h"] and y["h"]:
                pairs.append((y, n))
    out = {}
    for k in ("rb", "green", "rgb", "z", "old"):

        def compare(pair):
            a, b = pair
            return a["a"][k] > b["a"][k]

        out[k] = sum(compare(p) for p in pairs)
    bynet = []
    for i in range(3):
        bynet.append([sum(y["h"]["z"][i][j] > n["h"]["z"][i][j] for y, n in pairs) for j in range(3)])
    return dict(
        pairs=len(pairs), hands=len({y["r"]["seed"] for y, n in pairs}), right=out, network=bynet
    )


def export(data):
    with (HERE / "Decisiones.csv").open("w", newline="") as f:
        w = csv.writer(f)
        keys = ("rb", "green", "rgb", "rbT", "greenT", "rgbT", "width", "gap")
        w.writerow(
            "serie id mano tipo modo t90_real retirada_real retirada_estimada t90_71 t90_72 fp_71 fp_72 agrega error_s motivo".split()
            + list(keys)
        )
        for v in data:
            r = v["r"]
            line = [
                v["name"],
                r["key"],
                r["seed"],
                r["case"],
                r.get("mode"),
                r["T"],
                r.get("start"),
                v["start"],
                v["base"]["seconds"],
                v["new"]["seconds"],
                int(v["base"]["fp"]),
                int(v["new"]["fp"]),
                int(v["extra"]),
                v["new"]["error"],
                "previo" if v["base"]["seconds"] else v["why"],
            ]
            line += [v["a"][j] if v["a"] else None for j in keys]
            w.writerow([round(x, 6) if isinstance(x, float) else x for x in line])


def main():
    cfg = checked()
    fresh = []
    sections = {}
    for name in TEST:
        part = list(batch(name, cfg))
        assert len(part) == 960
        fresh.extend(part)
        sections[name] = report(part)
    assert len({v["r"]["key"] for v in fresh}) == 1920
    m = report(fresh)
    assert m["base"]["crossings"] == 640 and m["base"]["controls"] == 1280
    data = dict(
        combined=m,
        groups=sections,
        paired=paired(fresh),
        pairs=diagnostics(fresh),
        branches=branches(fresh),
    )
    data["bounds"] = audit(fresh, cfg["calibration"])
    export(fresh)
    segments = {
        "6-7.5": lambda r: 6 <= r["T"] < 7.5,
        "7.5-9.5": lambda r: 7.5 <= r["T"] <= 9.5,
        "9+": lambda r: r["T"] >= 9,
        "guante": lambda r: r["glove"],
        "sinGuante": lambda r: not r["glove"],
        **{k: lambda r, k=k: r["mode"] == k for k in ("completa", "residual", "rebote")},
    }
    data["segments"] = {
        k: report([v for v in fresh if v["r"]["T"] is not None and select(v["r"])])
        for k, select in segments.items()
    }
    data["controls"] = {
        mode: report([v for v in fresh if not v["r"]["T"] and v["r"]["mode"] == mode])
        for mode in sorted({v["r"]["mode"] for v in fresh if not v["r"]["T"]})
    }
    print("Nuevos", m["base"], m["new"], flush=True)
    for name in LEGACY:
        z = report(list(batch(name, cfg)))
        sections[name] = z
        print(name, z["base"]["total"], z["added"]["valid"], z["newFP"], flush=True)
    stress = list(batch("reto", cfg))
    assert len(stress) == 1024
    data["stress"] = report(stress)
    data["stressBranches"] = branches(stress)
    data["byMode"] = {
        k: report([v for v in stress if v["r"]["mode"] == k])
        for k in sorted({v["r"]["mode"] for v in stress})
    }
    data["checks"] = dict(
        coverage=m["added"]["valid"] > 0,
        hits=m["added"]["hit"] > 0,
        error=m["added"]["mae"] is not None
        and m["added"]["mae"] < 0.5
        and m["new"]["mae"] <= m["base"]["mae"],
        clean=not any(v["newFP"] for v in sections.values()) and not data["stress"]["newFP"],
    )
    data["passes"] = all(data["checks"].values())
    save(HERE / "Resultados.json", data)
    print(data["checks"])


if __name__ == "__main__":
    main()
