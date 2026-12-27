"""Prueba posterior en un único par extremo. No recalibra la política."""

from lector148 import Reader, registered, screen, optical
from bancos144 import ROOT, CACHE, read, write


def main():
    reader = Reader()
    twin = read(ROOT / "simulador/IntegridadGlobal.json")["byteIdenticalPairs"][0]
    folder = CACHE / "compresion" / str(twin["seed"])
    report = {}
    for setting in ("crf27", "crf18", "rgb0"):
        data = []
        for key in twin["keys"]:
            path = folder / setting / (key + ".mp4")
            z = reader.analyze(path)
            raw, step = registered(path)
            if raw is not None:
                x = optical(raw[None])
                x[:, :, :172] = 0
                a, m, obs, _ = screen(x, reader.policy)
                z.update(
                    margin=float(m[0]),
                    terminalRecovery=float(1 - obs["terminal"][0]),
                    persistent=bool(obs["persistent"][0]),
                )
            data.append(z)
        report[setting] = data
        print(setting, data, flush=True)
    write(ROOT / "r149/Compresion.json", report)


if __name__ == "__main__":
    main()
