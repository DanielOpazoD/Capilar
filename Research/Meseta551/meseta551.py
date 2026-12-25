"""Prueba exploratoria con las trayectorias subyacentes de 550. Sin lector de video."""

import csv
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BANK = HERE.parents[1] / "build/ciclos546"
FPS = 30
H = 8 * FPS
EPS = 1e-10


def first(y, level):
    if level <= 0:
        return None
    indices = np.flatnonzero(y >= level - EPS)
    return int(indices[0]) if indices.size else None


def relative(y, cut):
    tail = y[cut - int(0.38 * FPS) : cut + 1]
    return first(y[: cut + 1], 0.9 * np.median(tail))


def stable(zones, weights, win, spatial):
    """Primer cuadro de confirmación con las muestras vistas hasta ese cuadro."""
    y = zones @ weights
    # En estas simulaciones monótonas el rango coincide con el cambio entre extremos.
    assert np.diff(zones, axis=0).min() >= -EPS
    valid = (y[win:] > EPS) & ((y[win:] - y[:-win]) <= 0.02 * y[win:] + EPS)
    if spatial:
        local = (zones[win:] > EPS) & (
            (zones[win:] - zones[:-win]) <= 0.02 * zones[win:] + EPS
        )
        valid &= (local @ weights) >= 0.9 - EPS
    ticks = np.flatnonzero(valid)
    return int(ticks[0]) + win if ticks.size else None


def read():
    with (HERE.parent / "Ciclos546/Tomas550.csv").open() as inp:
        entries = list(csv.DictReader(inp))
    assert len(entries) == 1728
    ends = {}
    for r in entries:
        key = (r["panel"], r["mano"])
        cut = round(float(r["fin"]) * FPS)
        assert ends.setdefault(key, cut) == cut
    assert len(ends) == 192
    for (group, seed), cut in sorted(ends.items()):
        folder = BANK / group / "banco"
        meta = json.loads((folder / "meta" / (seed + ".json")).read_text())
        rows = {r["case"]: r for r in meta if r["crf"] == 0}
        assert len(meta) == 9 and rows["nula"]["recovery"] is None
        assert all(r["recovery"] == rows[r["case"]]["recovery"] for r in meta)
        with np.load(folder / "zonas" / (seed + ".npz")) as z:
            w = z["weights"]
            assert w.shape == (13,) and abs(w.sum() - 1) < 1e-7
            curves = {k: z[k] for k in ("llega", "detenida")}
            for k, a in curves.items():
                assert a.shape == (301, 13)
                assert np.allclose(a @ w, rows[k]["recovery"], rtol=0, atol=1e-7)
        yield group, seed, cut, rows, curves, w


def trial(group, seed, cut, rows, zones, w):
    y = np.array(rows["llega"]["recovery"])
    stopped = np.array(rows["detenida"]["recovery"])
    t = first(y, 0.9)
    assert t == round(rows["llega"]["T"] * FPS) and first(stopped, 0.9) is None
    level = rows["detenida"]["limit"]
    assert stopped[-1] == level and level in (0.89, 0.895)
    stop = first(stopped, level)
    rel = first(stopped, level * 0.9)
    assert rel <= stop
    d = {
        "panel": group,
        "mano": seed,
        "corte": cut,
        "t90": t,
        "relativo_corto": relative(y, cut),
        "relativo_8s": relative(y, H),
        "tope": level,
        "inicio_tope": stop,
        "t90_tope": rel,
    }

    # Curva de menor ganancia, bloqueo y pausa. Conservar el mismo t=0 en todos.
    if group != "ondas":
        k = first(y, 0.88)
        low = 0.88 * y
        fixed = np.minimum(y, 0.88)
        # Pausa de 30 intervalos completos, luego continuación desde el mismo fotograma.
        pause = np.r_[fixed[: k + 1], np.full(FPS, 0.88), y[k + 1 :]][: len(y)]
        assert first(low, 0.9 * 0.88) == t
        # Tres curvas rápidas superan 88 y 90 en un mismo cuadro.
        after_pause = max(k + 1, t) + FPS
        assert first(fixed, 0.9) is None and first(pause, 0.9) == after_pause
        assert np.array_equal(pause[: k + FPS + 1], fixed[: k + FPS + 1])
        d.update(
            inicio_88=k,
            relativo_88=first(fixed, 0.9 * 0.88),
            t90_ganancia=t,
            t90_reanuda=after_pause,
        )
    for case, z in zones.items():
        for win in (15, 30, 45):
            for spatial in (False, True):
                col = f"{case}_{win}_{'zonas' if spatial else 'global'}"
                tick = stable(z[: H + 1], w, win, spatial)
                assert stable(z[: cut + 1], w, win, spatial) == (
                    tick if tick is not None and tick <= cut else None
                )
                d[col] = tick
                if tick is not None:
                    trajectory = z @ w
                    d[col + "_cambia"] = int(
                        trajectory[-1] - trajectory[tick]
                        >= 0.02 * trajectory[tick] - EPS
                    )
    # Análisis secundario. Estimar la amplitud solo cuando se activa el aviso espacial.
    if group != "ondas":
        tick = d["llega_30_zonas"]
        assert tick == stable(0.88 * zones["llega"][: H + 1], w, FPS, True)
        if tick is not None:
            d["t90_relativo_al_aviso"] = relative(low, tick)
            assert d["t90_relativo_al_aviso"] == relative(y, tick)
        # El control sin recuperación del objetivo nunca proporciona denominador.
        blank = np.zeros(H + 1)
        assert relative(blank, H) is None
        assert stable(blank[:, None], np.ones(1), FPS, True) is None
    return d


def seconds(values):
    return round(float(np.median(values)) / FPS, 3) if len(values) else None


def summarize(rows):
    stats = {"manos": len(rows)}
    lead = [r["inicio_tope"] - r["t90_tope"] for r in rows]
    stats["anticipacion_mediana_tope_s"] = seconds(lead)
    if rows[0]["panel"] != "ondas":
        stats["anticipacion_mediana_88_s"] = seconds(
            [r["inicio_88"] - r["relativo_88"] for r in rows]
        )
        stats["pares_88_iguales_hasta_1s_con_reanudacion_visible_a_8s"] = sum(
            r["t90_reanuda"] <= H for r in rows
        )
        selected = [r for r in rows if "t90_relativo_al_aviso" in r]
        errors = [abs(r["t90_relativo_al_aviso"] - r["t90"]) for r in selected]
        stats["ganancia_secundario"] = {
            "avisos": len(errors),
            "error_abs_mediano_s": seconds(errors),
            "error_abs_medio_s": round(float(np.mean(errors)) / FPS, 3)
            if errors
            else None,
            "error_abs_max_s": round(max(errors) / FPS, 3) if errors else None,
            "error_menor_05_s": sum(x < FPS / 2 for x in errors),
            "t90_desde_6_s": sum(r["t90"] >= 6 * FPS for r in rows),
            "avisos_desde_6_s": sum(r["t90"] >= 6 * FPS for r in selected),
        }
    for suffix in ("corto", "8s"):
        col = "relativo_" + suffix
        known = [r for r in rows if r["t90"] <= (H if suffix == "8s" else r["corte"])]
        lag = [r["t90"] - r[col] for r in known if r.get(col) is not None]
        stats[suffix] = {
            "visibles": len(known),
            "mediana_adelanto_s": seconds(lag),
            "adelanto_al_menos_medio_s": sum(x >= 15 for x in lag),
            "sin_cruce_aun": len(rows) - len(known),
            "cifra_antes_del_cruce": sum(
                r[col] is not None for r in rows if r not in known
            ),
        }
    stats["estabilidad"] = {}
    for case in ("llega", "detenida"):
        for win in (15, 30, 45):
            for how in ("global", "zonas"):
                col = f"{case}_{win}_{how}"
                found = [r for r in rows if r.get(col) is not None]
                short = [r for r in found if r[col] <= r["corte"]]
                stats["estabilidad"][col] = {
                    "a8": len(found),
                    "cambia": sum(r[col + "_cambia"] for r in found),
                    "cortos": len(short),
                    "cambia_corto": sum(r[col + "_cambia"] for r in short),
                    # El desplazamiento se refiere al inicio de la ventana, no al aviso.
                    "inicio_menos_evento_s": seconds(
                        [
                            r[col]
                            - win
                            - r["t90" if case == "llega" else "inicio_tope"]
                            for r in found
                        ]
                    ),
                }
    return stats


if __name__ == "__main__":
    data = [trial(*args) for args in read()]
    report = {}
    for name, subset in (
        ("ordinario", {"examen", "replica"}),
        ("limite", {"ondas"}),
        ("examen", {"examen"}),
        ("replica", {"replica"}),
    ):
        report[name] = summarize([r for r in data if r["panel"] in subset])
    assert report["ordinario"]["manos"] == 160 and report["limite"]["manos"] == 32
    assert report["ordinario"]["corto"]["visibles"] == 111
    (HERE / "Resultados551.json").write_text(json.dumps(report, indent=2) + "\n")
    with (HERE / "Curvas551.csv").open("w") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=list(dict.fromkeys(k for r in data for k in r)),
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(data)
    print(json.dumps(report["ordinario"], indent=2))
