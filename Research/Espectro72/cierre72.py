"""Tiempo de entrenamiento medido sobre los mismos intervalos UTC. Estimación separada del coste."""

import json

from capas66 import save

from banco72 import HERE, ROOT


def read(p):
    return json.loads(p.read_text())


def report():
    root = ROOT / "nube"
    assert all((root / f"{s}.ok").exists() for s in ("verified", "removed", "restored"))
    details = read(ROOT / "gpu/timing.json")
    cards = read(HERE / "Entrenamiento.json")
    assert len(cards) == 9 and len(details["stages"]) == 3
    overlap = min(c["end"] for c in cards) - max(c["begin"] for c in cards)
    duration = max(c["end"] for c in cards) - min(c["begin"] for c in cards)
    per = [c["end"] - c["begin"] for c in cards]
    simultaneous = max(sum(c["begin"] <= a["begin"] < c["end"] for c in cards) for a in cards)
    cost = details["build"] * 0.006 / 60
    for row in details["stages"]:
        gpu = {"nvidia-rtx-pro-6000": 0.00036522, "nvidia-l4": 0.0001867}[row["gpu"]]
        row["rate"] = gpu + 0.000018 * row["cpu"] + 0.000002 * row["mem"]
        cost += row["rate"] * row["jobs"] * row["client"]
    summary = dict(
        restored=True,
        tasks=9,
        maxTaskSeconds=900,
        retries=0,
        computeEstimateUSD=cost,
        peak=simultaneous,
        overlapSeconds=max(overlap, 0),
        windowSeconds=duration,
        trainGPUSeconds=sum(per),
        examples=sum(c["examples"] for c in cards),
        training=read(ROOT / "entrada.json"),
        **details,
    )
    save(HERE / "Nube.json", summary)
    print(simultaneous, overlap, duration, cost)


if __name__ == "__main__":
    report()
