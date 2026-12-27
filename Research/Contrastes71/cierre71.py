"""Resumen del piloto. Los identificadores y archivos operativos quedan fuera de la entrega."""

import json

from capas66 import save

from banco71 import HERE, ROOT


def report():
    root = ROOT / "nube"
    assert all((root / f"{s}.ok").is_file() for s in ("verified", "removed", "restored"))
    timing = json.loads((ROOT / "gpu/timing.json").read_text())
    duration = timing["stages"][0]
    assert len(timing["stages"]) == 1 and duration["jobs"] == 3
    rate = 0.00036522 + 0.000018 * 20 + 0.000002 * 80
    cost = rate * duration["jobs"] * duration["client"] + timing["build"] * 0.006 / 60.0
    summary = dict(
        restored=True,
        region="us-central1",
        accelerator="NVIDIA RTX PRO 6000 Blackwell Server Edition",
        tasks=3,
        maxTaskSeconds=900,
        retries=0,
        vCPUPerTask=20,
        GiBPerTask=80,
        perSecondUSD=rate,
        computeEstimateUSD=cost,
        training=json.loads((ROOT / "entrada.json").read_text()),
        **timing,
    )
    save(HERE / "Nube.json", summary)
    print(round(cost, 3), "USD de cómputo estimado", flush=True)


if __name__ == "__main__":
    report()
