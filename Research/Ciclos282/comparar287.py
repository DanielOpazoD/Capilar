"""Contabilidad por identidad, separado el segundo banco y el historial."""

from metricas287 import ROOT, KEYS, read, report, compare, matched, resample, strata
from collections import Counter
import numpy as np
import csv, json


def groups():
    data = {p.stem: read(p) for p in sorted((ROOT / "lecturas").glob("*.json"))}
    main = sum([data.pop("P" + k) for k in ("173", "deriva", "estres")], [])
    extra = data.pop("Restres")
    old = sum(data.values(), [])
    assert len(main) == 1920 and len({r["seed"] for r in main}) == 240
    assert len(extra) == 384 and len({r["seed"] for r in extra}) == 48
    assert len(old) == 31680 and len(data) == 45
    for k in ("key", "seed"):
        m, v, h = [{r[k] for r in z} for z in (main, extra, old)]
        assert not (m & v or m & h or v & h)
        if k == "key":
            assert len(m) == 1920 and len(v) == 384
    for r in main + extra + old:
        if r["244"]:
            assert r["256"]
        for k in KEYS:
            if r[k]:
                assert abs(r[k]["at"] - r[k]["onset"] - 9.9) < 0.0001
    return main, extra, old, data


def slowclock(rows, k):
    a = [r for r in rows if r[k] and 6 <= (r["T"] or 0) < 8 and not compare(r, k)[1]]
    if len(a) < 2:
        return None
    times = np.array([r["T"] for r in a])
    pred = np.array([r[k]["t90"] for r in a])
    return dict(
        slope=float(np.polyfit(times, pred, 1)[0]),
        bias=float((pred - times).mean()),
        p95=float(np.quantile(abs(pred - times), 0.95)),
        constantHits=int((abs(times - 7) < 0.5).sum()),
    )


def diagnosis(rows):
    r = [a for a in rows if "scores" in a]
    z = np.array([a["scores"] for a in r])
    assert np.isfinite(z).all() and ((0 <= z[:, :4]) & (z[:, :4] <= 1)).all()
    assert (z[:, 3] <= z[:, 1] + 1e-6).all()
    outcome = np.array([a["T"] is not None for a in r])
    return dict(
        profiles=len(z), brier=((z[:, :3] - outcome[:, None]) ** 2).mean(0).tolist()
    )


def analyze():
    main, extra, old, archive = groups()
    primary = strata(main)
    slow = primary["t2"]
    blocks = {
        **primary,
        "old": old,
        "oldSlow": strata(old)["t2"],
        "extra": extra,
        "extraBase": strata(extra)["base"],
        "extraAlto": strata(extra)["alto"],
        "combined": slow + strata(extra)["t2"],
    }
    for j in range(8):
        blocks["band" + str(j)] = [
            r for r in slow if 6 + 0.25 * j <= r["T"] < 6.25 + 0.25 * j
        ]
    perf = {k: {model: report(v, model) for model in KEYS} for k, v in blocks.items()}
    assert len(slow) == 480 and perf["total"]["244"]["positive"] == 864
    assert perf["extra"]["244"]["positive"] == 192 and len(blocks["combined"]) == 672
    assert perf["old"]["244"]["valid"] == 3373 and perf["old"]["244"]["fp"] == 5
    assert perf["old"]["256"]["fp"] == 5
    new = {
        b: {
            k: [r["key"] for r in v if compare(r, k)[1] and not compare(r, "244")[1]]
            for k in KEYS[1:]
        }
        for b, v in [("trial", main), ("confirm", extra), *archive.items()]
    }
    diff = {
        k: {
            b: matched(blocks[b], k)
            for b in (
                "t2",
                "total",
                "old",
                "oldSlow",
                "base",
                "alto",
                "extra",
                "combined",
            )
        }
        for k in KEYS[:-1]
    }

    def criteria(k, model):
        t, u = perf[k]["244"], perf[k][model]
        return dict(
            more=u["valid"] > t["valid"],
            hits=u["hit"] > t["hit"],
            precision=u["precision"] >= t["precision"],
            mae=u["mae"] <= t["mae"],
            large=u["large"] <= t["large"],
        )

    def assess(model):
        a, b = perf["total"]["244"], perf["total"][model]
        tests = dict(
            **criteria("t2", model),
            confirmation=all(criteria("extra", model).values()),
            zero=b["fp"] == perf["extra"][model]["fp"] == 0,
            new=not any(v[model] for v in new.values()),
            globalLarge=b["large"] <= a["large"],
            total=b["hit"] >= a["hit"],
            fast=perf["t0"][model]["hit"] >= perf["t0"]["244"]["hit"],
        )
        return dict(
            criteria=tests,
            confirmation=criteria("extra", model),
            passed=all(tests.values()),
            bootstrap={
                k: resample(blocks[k], "244", model) for k in ["total", "t2", "extra"]
            },
            matched={
                k: matched(blocks[k], "244", model)
                for k in ["total", "t2", "extra", "old"]
            },
        )

    assert perf["old"]["274"]["fp"] == 7
    assert perf["old"]["262"]["fp"] == 7 and perf["old"]["264"]["valid"] == 3392
    return dict(
        sets=perf,
        decisions={k: assess(k) for k in ("256", "274", "280", "286")},
        paired=diff,
        new=new,
        calibration=diagnosis(main),
        clocks={k: slowclock(main, k) for k in KEYS},
        missing=dict(Counter(r["via"] for r in slow if not r["286"])),
    )


def output():
    a = analyze()
    path = ROOT / "Resultado.json"
    if not path.exists():
        path.write_text(
            json.dumps(a, indent=1, ensure_ascii=False, allow_nan=False) + "\n"
        )
    assert read(path) == a
    main, extra, _, _ = groups()
    with (ROOT / "Tomas.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "banco",
                "clave",
                "mano_simulada",
                "grupo",
                "contraste",
                "T90_simulado_s",
                *KEYS,
                "FP_286",
                "error_286_s",
                "admisión",
                "inferior_s",
                "superior_s",
                "base_s",
                "propuesta_s",
                "escala_s",
                "bosque_cruce",
                "riesgo_común_precoz",
                "riesgo_común_tardío",
                "mínimo_282",
                "apoyo_final_282",
                "inicio_cruce",
                "último_cruce",
                "desfase_local",
                "dispersión_relojes",
                "déficit_final",
                "avance",
                "déficit_testigos",
                "margen_alternativas",
                "tiempo_óptica",
                "tiempo_red",
                "mediana_282",
                "margen_espacial",
                "masa_central",
                "primero_corregido",
                "último_corregido",
                "déficit_corregido",
                "corrección_local",
                "corrección_final",
                "T_isotónico",
                "exceso_integrado",
                "P_cruce_270",
                "P_cruce_276",
                "P_marcador_final",
                "P_mínima_276",
                "margen_cola",
                "peor_margen_hipótesis",
                "primer_cruce",
                "último_cruce",
                "T_óptico",
                "residuo_278",
                "residuo_sin_referencia",
                "residuo_276",
                "desviación_276",
                "riesgo_temporal",
                "riesgo_clasificación",
                "riesgo_común",
                "T_base",
                "T_276",
                "T_nivel",
                "T_propuesto",
                "T_forma",
                "avance",
                "sensibilidad_referencias",
                "marcador_detención",
                "P_cola_276",
            ]
        )
        for label, rows in [("examen", main), ("confirmación", extra)]:
            for r in rows:
                e, fp = compare(r, "286")
                w.writerow(
                    [
                        label,
                        r["key"],
                        r["seed"],
                        r["bank"],
                        r["contrast"],
                        r["T"],
                        *[round(r[k]["t90"], 6) if r[k] else None for k in KEYS],
                        int(fp),
                        round(e, 6) if np.isfinite(e) else None,
                        r["via"],
                        *((r["286"] or {}).get(x) for x in ["lo", "hi"]),
                        *r.get("retro", [None] * 28),
                        *r.get("scores", [None] * 25),
                    ]
                )
    for k in ["total", "t2", "base", "alto", "extra", "old", "oldSlow"]:
        print(
            k,
            [
                (m, v["valid"], v["hit"], round(v["mae"] or 0, 5), v["fp"])
                for m, v in a["sets"][k].items()
            ],
        )
    print({k: v["criteria"] for k, v in a["decisions"].items()})


if __name__ == "__main__":
    output()
