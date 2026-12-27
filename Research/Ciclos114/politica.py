"""Decisiones deterministas por video. No consulta otros sujetos ni etiquetas."""

import numpy as np
from r114.cruce import veto, evidence
from r115.calidad import quality
from r117.riesgo import propose


def stages(origin, anchor, graph, start, data, p, proposal=None):
    stop = veto(origin, anchor, graph, data[110])
    near, high, low, alert, severe = quality(data["common"]["sat"])
    # Un canal cerca del límite activa un aviso. Solo dos canales con recorte
    # extenso descartan automáticamente un cruce medido por color.
    s114 = [None if bad else old for bad, old in zip(stop, graph)]
    s115 = [None if bad else old for bad, old in zip(severe, s114)]
    support = np.ones(len(start))
    if 116 in data:
        support = evidence(data[116])
    # Corroboración de las lecturas discordantes cuando el color está comprometido.
    discord = np.array([not (a and b) for a, b in zip(origin, anchor)])
    uncertain = ((alert & discord) | severe) & (support < 0.50)
    s116 = (
        [None if bad else old for bad, old in zip(uncertain, s114)]
        if 116 in data
        else s115
    )
    pred = proposal if proposal is not None else propose(data, p["models"])
    date = pred["date"]
    margin = pred["q"] - np.array(p["cuts"])[pred["band"]]
    fresh = (
        pred["ok"] & (margin > 0) & ~severe & (support >= np.where(alert, 0.72, 0.52))
    )
    revised = []
    reasons = []
    for i, (before, current) in enumerate(zip(graph, s116)):
        t = float(date[i])
        time = float(start[i] + 9.9)
        if current:
            timed = t + start[i] - current["onset"]
            old = current["t90"]
            if abs(timed - old) < 1.25 and 0 < timed < 9.8 and 0.8 < t < 9.6:
                alpha = p["blend"] * (1.0 - pred["joint"][i])
                change = float(np.clip(alpha * (timed - old), -0.42, 0.42))
                result = dict(onset=current["onset"], at=time, t90=old + change)
                why = "fecha revisada"
            else:
                # Si el proceso comprueba el final, el anuncio no puede ser anterior.
                result = dict(current, at=max(current["at"], time))
                why = "fecha conservada"
        elif not before and fresh[i]:
            result = dict(onset=float(start[i]), at=time, t90=t)
            why = "cruce adicional"
        else:
            result = None
            why = (
                "dos canales recortados"
                if severe[i]
                else "cruce sin corroborar"
                if stop[i]
                else "referencia discordante"
                if uncertain[i]
                else "sin evidencia suficiente"
            )
        revised.append(result)
        reasons.append(why)
    return dict(v114=s114, v115=s115, v116=s116, event=revised), reasons, pred


def common(v, sat, x):
    return dict(v=v, sat=sat, refs=x[:, :, 178:192], rest=x[:, 0, 172:175])
