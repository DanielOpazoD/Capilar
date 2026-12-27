"""Adaptador pareado del lector 172 para las tomas sintéticas de Capilar 162."""
from __future__ import annotations

import math
from pathlib import Path
import numpy as np
from preparar172 import CACHE, DIRECT, FIXTURES, HERE, MOV, REPORT, digest, load, require, save, write

REFERENCE = 6.380552340257332  # 7300019 completa, valor conocido de Capilar 150.
CONTROLS = ("Destello","brusca")


def number(value):
    require(not isinstance(value,(bool,np.bool_)) and isinstance(value,(int,float,np.number)),
            "Dato temporal inválido")
    result = float(value)
    require(math.isfinite(result), "Tiempo no finito")
    return result


def reading(reader, path: Path, direct: bool):
    # Fallar si el lector genera una excepción. No convertir errores técnicos
    # en abstenciones porque eso podría ocultar un falso positivo.
    response = reader.analyze(path,direct=direct)
    require(isinstance(response["confirmed"],(bool,np.bool_)), "Confirmación inválida")
    require(isinstance(response["reason"],str), "Motivo inválido")
    confirmed = bool(response["confirmed"])
    event = response["event"]
    entry = dict(confirmado=confirmed,estado="sin_confirmar",t90_s=None,
                 onset_s=None,at_s=None,motivo=response["reason"])
    if not confirmed:
        return entry
    require(isinstance(event,dict), "Confirmación sin evento")
    t90 = number(event["t90"])
    entry.update(onset_s=number(event["onset"]),at_s=number(event["at"]))
    if 0 < t90 < 8:
        entry.update(estado="puntual",t90_s=t90)
    elif 8 <= t90 <= 10:
        entry.update(estado="intervalo",motivo="T90 entre 8 y 10 s")
    else:
        entry.update(estado="fuera",motivo="Fuera del intervalo de medición")
    return entry


def delta(a, b, name):
    if a[name] is None or b[name] is None:
        return None
    return round(b[name]-a[name],6)


def paired(reader, path, name):
    require(name in FIXTURES, "Toma no prevista")
    a = reading(reader, path/DIRECT, True)
    b = reading(reader, path/MOV, False)
    result = dict(toma=name,cuadros=FIXTURES[name],control=name in CONTROLS,
                  directo=a,decodificado=b,misma_decision=a["confirmado"] == b["confirmado"],
                  delta_mov_menos_directo_s=delta(a,b,"t90_s"),
                  delta_onset_s=delta(a,b,"onset_s"),delta_at_s=delta(a,b,"at_s"))
    if name == "completa":
        result["referencia_simulada_s"] = REFERENCE
        for branch in (a,b):
            err = None if branch["t90_s"] is None else abs(branch["t90_s"]-REFERENCE)
            branch["error_absoluto_s"] = err
            branch["error_menor_de_medio_segundo"] = None if err is None else err < 0.5
    return result


def summarize(rows):
    require([r["toma"] for r in rows] == list(FIXTURES), "Faltan parejas o hay duplicados")
    totals = dict(parejas=len(rows),cuadros_por_rama=sum(r["cuadros"] for r in rows),
                  decisiones_concordantes=sum(r["misma_decision"] for r in rows),
                  pares_con_dos_cifras=sum(r["delta_mov_menos_directo_s"] is not None for r in rows))
    for key in ("directo","decodificado"):
        totals[key] = dict(confirmaciones=sum(r[key]["confirmado"] for r in rows),
                           cifras=sum(r[key]["estado"] == "puntual" for r in rows),
                           controles_confirmados=[r["toma"] for r in rows
                                                  if r["control"] and r[key]["confirmado"]])
    return totals


def fmt(value):
    return "—" if value is None else f"{value:.3f}".replace(".",",") + " s"


def label(branch):
    if branch["estado"] == "puntual":
        return fmt(branch["t90_s"])
    return branch["motivo"].replace("|"," / ").replace("\n"," ")


def markdown(report):
    t = report["resumen"]
    lines = ["# Capilar 172 · Comparación de las cinco tomas sintéticas",
             "",f"Se comprobaron {t['cuadros_por_rama']} cuadros por rama. "
             f"Las decisiones de confirmar o abstenerse coincidieron en {t['decisiones_concordantes']} de "
             f"{t['parejas']} tomas. Pares con dos cifras comparables · {t['pares_con_dos_cifras']}.",
             "", "| Toma | Directo | Tras H.264 | MOV menos directo |",
             "| --- | --- | --- | ---: |"]
    for row in report["tomas"]:
        lines.append(f"| {row['toma']} | {label(row['directo'])} | {label(row['decodificado'])} | "
                     f"{fmt(row['delta_mov_menos_directo_s'])} |")
    lines += ["", "El guion indica que falta al menos una cifra puntual. Las lecturas de 8 a 10 s "
              "conservan el intervalo. La diferencia incluye el efecto conjunto de la imagen y del "
              "modo elegido en el lector.", "", "## Controles y referencia", ""]
    for key, title in (("directo","Directo"),("decodificado","Tras H.264")):
        names = t[key]["controles_confirmados"]
        lines.append(f"- **{title}** confirmó {len(names)} de {len(CONTROLS)} controles" +
                     (" (" + ", ".join(names) + ")." if names else "."))
    complete = next(r for r in report["tomas"] if r["toma"]=="completa")
    lines += ["", f"La simulación completa 7300019 tiene T90 de {fmt(REFERENCE)}."]
    if complete["delta_mov_menos_directo_s"] is not None:
        a,b = complete["directo"],complete["decodificado"]
        lines += [f"El error absoluto directo fue {fmt(a['error_absoluto_s'])} "
                  f"y el de la rama MOV fue {fmt(b['error_absoluto_s'])}."]
        if a["t90_s"] < REFERENCE - .5 and b["t90_s"] < REFERENCE - .5:
            lines.append("Ambas lecturas se adelantaron más de medio segundo.")
        if complete["delta_onset_s"] == 0 and complete["delta_at_s"] == 0:
            lines.append(f"El inicio estimado coincidió en {fmt(a['onset_s'])} y el anuncio "
                         f"en {fmt(a['at_s'])} desde el comienzo de la toma.")
    lines += ["", "La toma completa y la detenida comparten mano y se eligieron como demostración. "
              "Estas pruebas comprueban interoperabilidad. No permiten estimar el rendimiento clínico "
              "ni sustituyen el examen externo de la ronda.",
              "", "[Protocolo](README.md) · [Resultados completos](Resultados172.json) · "
              "[Integridad de las entradas](Preparacion.json)", ""]
    return "\n".join(lines)


def main():
    load()
    seal = HERE.parent/"r173/Sello.json"
    fingerprint = digest(seal)
    from lector172 import Reader
    reader = Reader()
    rows = []
    for name in FIXTURES:
        row = paired(reader,CACHE/name,name)
        rows.append(row)
        print(name,label(row["directo"]),label(row["decodificado"]),flush=True)
    load()
    require(digest(seal)==fingerprint, "Cambió el sello del lector durante la comparación")
    report = dict(lector=172,sintetico=True,preparacion_sha256=digest(REPORT),sello_sha256=fingerprint,
                  rutas=dict(directo=dict(archivo=DIRECT,direct=True),
                             decodificado=dict(archivo=MOV,direct=False)),
                  resumen=summarize(rows),tomas=rows)
    save(HERE/"Resultados172.json",report)
    write(HERE/"Resultados172.md",markdown(report))


if __name__ == "__main__":
    main()
