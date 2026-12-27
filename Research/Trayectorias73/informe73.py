"""Visor local de parejas simuladas y resultados, sin enviar imágenes a servicios externos."""

import base64
import csv
import json
import shutil
import sys

import cv2
import numpy as np
import torch
from banco72 import fields, series
from capas66 import save
from paquete71 import sensors
from reposo69 import decode
from textura71 import extract

from banco73 import HERE, ROOT
from evaluar_b73 import NEW
from lector_b73 import LectorB73
from prefijo73 import traces
from relectura73 import read, source

OUT = HERE.parents[2] / "outputs/Capilar-73"


def examples(partial):
    torch.set_num_threads(1)
    cv2.setNumThreads(1)
    reader = LectorB73()
    gru = [m for m in reader.models73 if m.family == 0]
    with ((ROOT if partial else HERE) / "ComparacionB.csv").open() as f:
        rows = [v for v in csv.DictReader(f) if v["serie"] != "reto"]
    index = {v["id"]: v for v in rows}
    replays = {
        v["key"]: v
        for v in read(
            ROOT / "parcial-replay.json" if partial else HERE / "Relectura.json"
        )
    }

    def sample(r, sim, alternate=False):
        path, m, j = source(r)
        rr, h, *_ = sim[j]
        assert rr["key"] == m["key"]
        label = "Cruce simulado" if m["T"] else "Detención"
        va = r["t90_73"]
        vb = r["t90_73B"]
        if alternate:
            rr = dict(rr, flare=0)
            path = ROOT / "sin-rebote" / path.name
            label = "Sin rebote"
            vb = replays[r["id"]]["withoutBounce"]["t90"]
            va = None
        obs = reader.observar(*decode(path))
        raw, xy = extract(path, obs["seg"], obs["points"], diagnostic=True)
        q = obs["obs"]
        values = sensors(raw[None], q["clean"], q["vis"])
        if not alternate:
            with np.load(
                path.parents[2] / "puntos" / r["serie"] / (r["mano"] + ".npz"),
                allow_pickle=False,
            ) as f:
                np.testing.assert_allclose(
                    f["native"][j, 0, :, :, :3], raw[..., :3], atol=0.03
                )
        off = obs["seg"]["start"] - m["start"]
        dr = fields(h, rr, np.arange(-1, 301) / 30)[3]
        trace = traces(gru, values)[0]
        return dict(
            label=label,
            truth=m["T"],
            a=float(va) if va else None,
            b=float(vb) if vb else None,
            start=m["start"],
            offset=off,
            xy=xy.round(3).tolist(),
            ideal=np.round(100 * (1 - dr[1:]), 3).tolist(),
            trace=(100 * (1 - trace.astype(float))).round(3).tolist(),
            video=base64.b64encode(path.read_bytes()).decode("ascii"),
            glove=m["glove"],
            reason=r["estado"]
            if not alternate
            else replays[r["id"]]["withoutBounce"]["why"],
        )

    def paired(v, title, why, alternate=False):
        path, m, j = source(v)
        sim = list(series(v["serie"], m["seed"]))
        j = j // 2 * 2
        assert j in (0, 2)
        left = index[sim[j][0]["key"]]
        right = left if alternate else index[sim[j + 1][0]["key"]]
        a, b = sample(left, sim), sample(right, sim, alternate)
        if alternate:
            a["label"] = "Con rebote"
            assert a["truth"] == b["truth"]
        return dict(
            title=title, why=why, members=[a, b], seed=m["seed"], bank=v["cohorte"]
        )

    if partial:
        pairs = [
            paired(
                next(
                    r
                    for r in rows
                    if r["cohorte"] == "examen"
                    and r["modo"] == "residual"
                    and r["adicional"] == "1"
                ),
                "Un acierto de 73B",
                "Las dos curvas empiezan juntas. Solo una llega al 90 %. El visor permite comparar la recuperación simulada con lo que estiman las redes recurrentes.",
            ),
            paired(
                next(
                    r
                    for r in rows
                    if r["cohorte"] == "segunda"
                    and r["fp_73"] == "1"
                    and r["fp_71"] == "0"
                ),
                "Una falsa alarma evitada",
                "El primer modelo asignó 6,55 s a una detención. La distribución del instante de cruce era demasiado amplia y 73B retiró la cifra.",
            ),
            paired(
                next(
                    r
                    for r in rows
                    if r["cohorte"] == "examen"
                    and r["modo"] == "rebote"
                    and r["adicional"] == "1"
                ),
                "El mismo T90 sin rebote",
                "Al quitar el rebote posterior, 73B se abstuvo por color residual. El cruce fue idéntico en ambos videos. Esta dependencia sigue sin resolverse.",
                True,
            ),
            paired(
                next(
                    r
                    for r in rows
                    if r["cohorte"] == "examen"
                    and float(r["T90_real"] or 0) >= 9.25
                    and not r["t90_73B"]
                    and r["inicio_estimado"]
                    and index[rows[rows.index(r) + 1]["id"]]["inicio_estimado"]
                ),
                "Más de nueve segundos",
                "Al acercarse a los 10 s hay pocas imágenes después del cruce. Compara ambas trayectorias y amplía el último tramo. El lector se abstuvo en el video con cruce.",
            ),
        ]
    else:
        candidates = [
            (r, n)
            for r, n in zip(rows, rows[1:])
            if r["cohorte"] in NEW
            and r["T90_real"]
            and r["inicio_estimado"]
            and n["inicio_estimado"]
        ]
        best = next((r for r, n in candidates if r["adicional"] == "1"), None)
        if best:
            title = "Cifra nueva en la confirmación"
            body = (
                "Es la primera cifra añadida en el conjunto independiente. Su error absoluto fue de "
                + f"{float(best['error_73B']):.2f}".replace(".", ",")
                + " s. El video contiguo conserva la escena y detiene la recuperación."
            )
        else:
            best = next(r for r, n in candidates if r["acierto_71"] == "1")
            title = "Un resultado conservado"
            body = "La referencia ya había acertado este T90 en la confirmación. La segunda regla conserva todas las decisiones previas."
        pairs = [paired(best, title, body)]
        bad = max(
            (r for r, n in candidates if r["error_71"] and float(r["t90_71"]) < 5.5),
            key=lambda r: float(r["error_71"]),
        )
        msg = (
            "El reloj anterior dio "
            + f"{float(bad['t90_71']):.2f}".replace(".", ",")
            + " s frente a "
            + f"{float(bad['T90_real']):.2f}".replace(".", ",")
            + " s simulados. La revisión temporal conserva todas las cifras originales menores de 5,5 s y dejó pasar este error."
        )
        pairs.append(paired(bad, "Una medición demasiado corta", msg))
    save(ROOT / ("pares-previos.json" if partial else "pares-nuevos.json"), pairs)
    print([a["title"] for a in pairs], flush=True)


def render():
    OUT.mkdir(exist_ok=True, parents=True)
    groups = read(HERE / "Confirmacion.json")
    original = read(HERE / "Resultados.json")

    def trim(d):
        return {
            k: {
                "summary": g["combined"],
                "stress": g["groups"].get("reto"),
                "segments": g.get("segments", {}),
            }
            for k, g in d["results"].items()
            if k in ("historico", "segunda", "inicial", "examen", "confirmacion")
        }

    data = dict(
        a=trim(original),
        b=trim(groups),
        cases=read(ROOT / "pares-nuevos.json") + read(ROOT / "pares-previos.json"),
        access=read(HERE / "Acceso.json")["cohorts"],
        passed=groups["passed"],
        clocks=read(HERE / "Reloj.json"),
        joint=read(HERE / "Integracion.json")["results"],
    )
    html = (
        (HERE / "visor.html")
        .read_text()
        .replace(
            "/*DATOS*/",
            json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace(
                "</", "<\\/"
            ),
        )
    )
    (OUT / "Capilar-73.html").write_text(html)
    if "--solo-visor" in sys.argv:
        return
    for p in [
        "README.md",
        "Plan.md",
        "PlanB.md",
        "Seleccion.md",
        "Rendimiento.csv",
        "RendimientoB.csv",
        "ComparacionB.csv",
        "Acceso.json",
        "Relectura.json",
        "Reloj.json",
        "Reloj.md",
        "TiemposIndividuales.json",
        "ContrasteB.json",
        "Integracion.json",
        "SegundaLectura.csv",
        "Nube.json",
        "Confirmacion.json",
        "Resultados.json",
        "Contraste.json",
        "Pares-examen.json",
        "Prefijo-examen.json",
    ]:
        shutil.copy2(HERE / p, OUT / p)


if __name__ == "__main__":
    if "--previa" in sys.argv:
        examples(True)
    elif "--caso" in sys.argv:
        examples(False)
    else:
        render()
