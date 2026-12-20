"""Recalcular sin redondeo sólo si la cota permite cruzar el límite de acierto."""

from auditoria_cpu import reader, CACHE, ROOT, write, read, suffix


def main():
    rows = {r["key"]: r for tag in suffix.values() for r in read(f"Lecturas{tag}.json")}
    engine = reader()
    result = []
    for d in read("ArchivosCPU.json"):
        r = rows[d["key"]]
        if not r["event"] or r["T"] is None:
            continue
        e = abs(r["event"]["t90"] - r["T"])
        if abs(e - 0.5) > d["maxAbs"] + 1e-6:
            continue
        clip = CACHE / d["bank"] / r["arm"] / "clips" / (r["key"] + ".mp4")
        z = engine.analyze(clip)["event"]
        delta = max(abs(z[k] - r["event"][k]) for k in ("at", "onset", "t90"))
        assert abs(delta - d["maxAbs"]) < 1e-6
        result.append(dict(key=d["key"], bank=d["bank"], target=r["T"],
                           batch=r["event"]["t90"], cpu=z["t90"]))
    write(ROOT / "r143/LimiteCPU.json", result)
    print(result)


if __name__ == "__main__":
    main()
