"""Recoger solo los pesos y las métricas auditadas, sin configuración de la cuenta."""

import json
import shutil

from datos432 import HERE, Z6
from verificar432 import verify


def collect():
    root = Z6 / "nube"
    data = json.loads((root / "cloud432.json").read_text())
    assert data["verified"] and data["cycle"] == 432 and data["peak"] >= 1
    data["trainingImage"] = (root / "prebuilt.ok").read_text()
    data["usdPerSecond"] = 0.0002907
    data["priorEstimateUSD"] = json.loads((root / "budget.json").read_text())["prior"]
    data["seriesEstimateUSD"] = data["priorEstimateUSD"] + data["usdWithWait"]
    if (root / "restored.ok").exists():
        data["restoration"] = json.loads((root / "restore.json").read_text())
        assert (
            data["restoration"]["serviceDelta"] == 0
            and data["restoration"]["roleDelta"] == 0
        )
    target = HERE / "nube"
    (target / "Nube.json").write_text(json.dumps(data, indent=2) + "\n")
    if not (target / "pesos").exists():
        shutil.copytree(root / "gpu", target / "pesos")
    print(verify(), "pasos", data["peak"], "GPU", data["usdWithWait"], "USD")


if __name__ == "__main__":
    collect()
