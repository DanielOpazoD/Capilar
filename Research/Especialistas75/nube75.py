"""Informe agregado de ejecución. No escribe nombres de recursos ni identidades del proyecto."""

import json
from pathlib import Path

home = Path(__file__).resolve().parents[2] / "build" / "r75"


def read(name):
    return json.loads((home / name).read_text())


def report():
    active = read("actividad.json")
    runs = read("gpu/timing.json")
    assert active["networks"] == 33 and active["peak"] <= 9 and len(runs["stages"]) == 3
    prices = {"nvidia-rtx-pro-6000": 0.00088522, "nvidia-l4": 0.00029070}

    def estimate(key):
        return (
            sum(prices[c["gpu"]] * c["jobs"] * c[key] for c in runs["stages"])
            + 0.006 * runs["build"] / 60
        )

    return dict(
        **active,
        **runs,
        usdPerSecond=prices,
        buildPerMinute=0.006,
        usdByRun=estimate("seconds"),
        usdWithWait=estimate("client"),
        verified=all(
            (home / "nube" / (s + ".ok")).is_file()
            for s in ("verified", "removed", "restored")
        ),
    )


if __name__ == "__main__":
    r = report()
    print(r["usdByRun"], r["usdWithWait"], r["verified"])
    if r["verified"]:
        Path(__file__).with_name("Nube.json").write_text(json.dumps(r, indent=2) + "\n")
