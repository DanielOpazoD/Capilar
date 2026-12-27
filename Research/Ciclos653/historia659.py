"""Comparación secundaria del color contra el estimador 609 anterior a la ronda."""

import os

import numpy as np
import torch
from reconstruir610 import restore

import banco653 as b
import optica659 as o
from inferir654 import maps
from sintesis659 import group, mean, write


def pair(z, q, pos, device):
    old = restore(z, q, pos, device=device)[1]["red"]
    now = maps(z, q, pos, device=device)[1]
    return old, now


def run(device):
    torch.set_num_threads(1)
    table = []
    for stage in o.STAGES:
        sources = {}
        for split, plan in o.STAGES[stage].items():
            ids = o.seeds(*plan)
            sources[split] = ids, o._reference(o._cache(b.WORK, split), ids)
        for camera in b.CAMERAS:
            scores = []
            for split, (ids, target) in sources.items():
                key = split + camera
                scores.append(
                    o.measure(
                        key,
                        ids,
                        target,
                        b.rows(key),
                        b.blocks(key, size=1024),
                        pair,
                        device=device,
                    )
                )
                print(key, flush=True)
            for row in o.summarize(stage, camera, np.concatenate(scores)):
                if row["metodo"] != "regional":
                    continue
                item = {
                    k: row[k] for k in ("etapa", "camara", "caso", "ventanaS", "tomas")
                }
                for metric in o.METRICS:
                    key = "delta" + metric[3:] + "Control"
                    item[metric + "609"] = row[metric] - row[key]
                    item[metric + "654"] = row[metric]
                    for suffix in ("", "Inf95", "Sup95"):
                        item["cambio" + metric[3:] + suffix] = row[key + suffix]
                table.append(item)
    write(b.WORK / "Historico659.csv", table)
    for k, v in group(table, ("caso", "ventanaS"), 6):
        if k["ventanaS"] == "0-10":
            print(
                k["caso"],
                *[
                    round(mean(v, m + x, "tomas"), 6)
                    for m in o.METRICS
                    for x in ("609", "654")
                ],
            )


if __name__ == "__main__":
    run(os.getenv("CAPILAR_654", "cpu"))
