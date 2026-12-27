"""Reproduce las tablas del diagnóstico a partir del CSV sin bibliotecas externas."""

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent


def read():
    with (HERE / "Observaciones.csv").open() as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in (
            "T",
            "inicio",
            "retirada",
            "sd",
            "persistencia",
            "deficit",
            "real",
            "fecha",
            "mediana",
            "pcruce",
            "t136",
            "t154",
            "t166",
            "t172",
            "t178",
        ):
            r[k] = float(r[k]) if r[k] else None
        r["cause"] = (
            ("ambos" if r["persistencia"] <= 0 else "escala")
            if r["sd"] >= 0.026
            else ("persistencia" if r["persistencia"] <= 0 else "pasa")
        )
        r["reject"] = r["geometria"] == "1" and r["cause"] != "pasa"
        r["extra"] = (
            r["geometria"] != "0" and r["cause"] != "pasa" and r["corrobora"] == "1"
        )
        if r["banco"] == "179":
            assert bool(r["t178"]) == (
                r["geometria"] == "1" and r["cause"] == "pasa" and r["corrobora"] == "1"
            )
    return rows


def measures(rows, field="fecha"):
    rr = [r for r in rows if r[field] is not None]
    pos = [r for r in rr if r["T"] is not None]
    negative = [r for r in rr if r["T"] is None]
    errors = [abs(r["T"] - r[field]) for r in pos]
    return {
        "positive": len(pos),
        "hands": len({r["mano"] for r in pos}),
        "controls": len(negative),
        "premature": sum(r["T"] + r["inicio"] > r["retirada"] + 9.9000001 for r in pos),
        "hit": sum(v < 0.5 for v in errors),
        "large": sum(v >= 1 for v in errors),
        "mae": mean(errors) if errors else None,
    }


def summarize(rr):
    result = measures(rr)
    pos = [r["pcruce"] for r in rr if r["T"] is not None]
    neg = [r["pcruce"] for r in rr if r["T"] is None]
    result["auc"] = (
        mean((x > y) + 0.5 * (x == y) for x in pos for y in neg)
        if pos and neg
        else None
    )
    result["keepingCorroboration"] = measures([r for r in rr if r["corrobora"] == "1"])
    result["otherReaders"] = {
        k: measures(rr, k) for k in ["t136", "t154", "t166", "t172", "mediana"]
    }
    for kind in ["positive", "negative"]:
        a = [r for r in rr if (r["T"] is not None) == (kind == "positive")]
        if not a:
            continue
        err = [r["deficit"] - r["real"] for r in a]
        result[kind + "Signal"] = {
            "meanSD": mean(r["sd"] for r in a),
            "belowThreshold": sum(r["deficit"] <= 0.1 for r in a),
            "truthBelow": sum(r["real"] <= 0.1 for r in a),
            "tailMAE": mean(abs(d) for d in err),
            "bias": mean(err),
            "medianP": median(r["pcruce"] for r in a),
            "tailDecisionErrors": sum(
                (r["deficit"] <= 0.10) != (r["real"] <= 0.10) for r in a
            ),
        }
    return result


def compare(rr):
    # Misma mano, T y control. Cuenta los cambios netos además de los pares discordantes.
    result = {}
    for family, slots in [("estres", [0, 2, 4, 6]), ("deriva", [0, 2])]:
        by = defaultdict(dict)
        for r in rr:
            if r["grupo"] == family and r["T"] is not None:
                by[r["mano"]][int(r["toma"])] = r
        out = {}
        for j in slots:
            pairs = [(v[0], v[j]) for v in by.values() if 0 in v and j in v]
            assert all(b["T"] == c["T"] for b, c in pairs)
            out[str(j)] = {
                "complete": len(pairs),
                "condition": pairs[0][1]["condicion"],
                "netNew": sum(not x["reject"] and y["reject"] for x, y in pairs),
                "netLost": sum(x["reject"] and not y["reject"] for x, y in pairs),
                "rejection": sum(y["reject"] for x, y in pairs),
                "measured": sum(bool(y["t178"]) for x, y in pairs),
                "error": mean(abs(y["deficit"] - y["real"]) for x, y in pairs),
                "changeSD": mean(y["sd"] - x["sd"] for x, y in pairs),
                "changePersistence": mean(
                    y["persistencia"] - x["persistencia"] for x, y in pairs
                ),
            }
        result[family] = out
    return result


def adjacent(rr):
    index = {r["id"]: r for r in rr}
    data = [(index[r["pareja"]], r) for r in rr if r["pareja"] in index]
    assert all(
        pos["T"] is not None and neg["T"] is None and pos["mano"] == neg["mano"]
        for pos, neg in data
    )

    def contrast(subset):
        return {
            "n": len(subset),
            "higher": sum(x["pcruce"] > y["pcruce"] for x, y in subset),
            "equal": sum(x["pcruce"] == y["pcruce"] for x, y in subset),
            "lower": sum(x["pcruce"] < y["pcruce"] for x, y in subset),
            "medianGap": median(x["pcruce"] - y["pcruce"] for x, y in subset)
            if subset
            else None,
            "hands": len({x["mano"] for x, y in subset}),
            "bothFiltered": sum(x["reject"] and y["reject"] for x, y in subset),
        }

    groups = {
        "todas": contrast(data),
        "rechazadas": contrast([(x, y) for x, y in data if x["reject"]]),
    }
    for k in ("ambos", "escala", "persistencia"):
        groups[k] = contrast(
            [(x, y) for x, y in data if x["reject"] and x["cause"] == k]
        )
    return groups


def generate():
    allrows = read()
    assert len({r["id"] for r in allrows}) == len(allrows)
    rr = [r for r in allrows if r["banco"] == "179"]
    rejects = [r for r in rr if r["reject"]]
    base = [r for r in rr if r["geometria"] == "1"]
    assert (
        len(rr) == 1914
        and measures(rejects)["positive"] == 572
        and measures(rr, "t178")["hit"] == 152
    )
    result = {
        "all": summarize(rejects),
        "passing": summarize([r for r in base if not r["reject"]]),
    }
    causes = ["escala", "persistencia", "ambos"]
    result["cause"] = {
        k: summarize([r for r in rejects if r["cause"] == k]) for k in causes
    }
    result["historical"] = {}
    result["historicalControls"] = []
    for bank in ["155", "161", "167", "179"]:
        extra = [r for r in allrows if r["banco"] == bank and r["extra"]]
        result["historical"][bank] = {
            k: measures([r for r in extra if r["cause"] == k]) for k in causes
        }
        result["historicalControls"].extend(
            [
                {
                    k: r[k]
                    for k in (
                        "banco",
                        "grupo",
                        "mano",
                        "toma",
                        "modo",
                        "cause",
                        "pcruce",
                        "sd",
                        "persistencia",
                        "fecha",
                    )
                }
                for r in extra
                if r["T"] is None
            ]
        )
    result["groups"] = {}
    for field in (
        "grupo",
        "guante",
        "modo",
        "duracion",
        "camara",
        "contraste",
        "dedos",
        "crf",
    ):
        group = defaultdict(list)
        for r in rr:
            if field == "duracion":
                if r["T"] is None:
                    continue
                key = next(
                    s
                    for t, s in [(3, "0-3"), (6, "3-6"), (8, "6-8"), (11, "8+")]
                    if r["T"] < t
                )
            else:
                key = r[field]
            group[key].append(r)
        result["groups"][field] = {
            k: {
                "profiles": len(a),
                "positive": sum(r["T"] is not None for r in a),
                "rejected": measures([r for r in a if r["reject"]]),
                "measured": measures(a, "t178"),
            }
            for k, a in sorted(group.items())
        }
    result["pairs"] = compare(rr)
    result["lowContrastStress"] = {}
    for v in sorted({r["contraste"] for r in rr}):
        g = [
            r
            for r in rr
            if r["grupo"] == "estres" and r["contraste"] == v and r["T"] is not None
        ]
        result["lowContrastStress"][v] = {
            "total": measures(g),
            "rejected": measures([r for r in g if r["reject"]]),
            "measured": measures(g, "t178"),
        }
    assert result["lowContrastStress"]["1.0"]["measured"]["positive"] == 0
    assert sum(v["measured"]["hit"] for v in result["lowContrastStress"].values()) == 56
    assert (
        sum(v["measured"]["positive"] for v in result["lowContrastStress"].values())
        == 59
    )
    result["missingByGeometry"] = measures([r for r in rr if r["geometria"] == "0"])
    result["opticalAlone"] = measures([r for r in base if not r["reject"]])
    assert result["all"]["keepingCorroboration"]["positive"] == 17
    assert len(result["historicalControls"]) == 7
    assert all(
        not r["extra"] or r["inicio"] + (r["T"] or 0) <= r["retirada"] + 9.9000001
        for r in allrows
    )
    result["contrast"] = adjacent(rr)
    result["pairedAlternatives"] = {
        k: measures([r for r in rejects if r["corrobora"] == "1"], k)
        for k in ["t136", "mediana", "fecha"]
    }
    return result


if __name__ == "__main__":
    report = generate()
    path = HERE / "Resultados.json"
    if "--guardar" in sys.argv:
        path.write_text(
            json.dumps(report, ensure_ascii=False, indent=1, allow_nan=False) + "\n"
        )
    else:
        assert json.loads(path.read_text()) == report
    print(
        "Recuperaciones rechazadas",
        report["all"]["positive"],
        "controles rechazados",
        report["all"]["controls"],
    )
