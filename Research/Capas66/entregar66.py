"""Recoger informes agregados. Los videos de personas son privados y no entran en el informe."""

import json
import shutil

from banco66 import seeds
from capas66 import HERE, OUT, ROOT, save
from evaluar66 import manifest


def read(p):
    return json.loads(p.read_text())


def main():
    sets = ["entrena", "verifica", "ajuste", "estable", "examen", "camara"]
    config = read(HERE / "Politica.json")
    assert manifest() == config["sources"]
    item = dict(policy=config["policy"], run=read(HERE / "Nube.json"), sets={})
    seen = set()
    digests = set()
    for name in sets:
        rows = read(ROOT / f"{name}.json")
        people = {r["seed"] for r in rows}
        files = {r["sha"] for r in rows}
        assert len(files) == len(rows)
        assert people == set(seeds(name)) and not (seen & people) and not (digests & files)
        seen.update(people)
        digests.update(files)
        item["sets"][name] = dict(
            hands=len(people),
            files=len(rows),
            samples=sum(r["frames"] for r in rows),
            minFPS=min(r["fps"] for r in rows),
            maxFPS=max(r["fps"] for r in rows),
        )
        if name not in ("entrena", "verifica"):
            item[name] = dict(reader=read(ROOT / f"{name}-resultado.json"))
            if name != "estable":
                item[name]["maps"] = read(ROOT / f"{name}-mapas.json")
    for key, p in [
        ("networkPrefixes", "causal"),
        ("renderPrefixes", "Prefijos"),
        ("abstentions", "Abstenciones"),
        ("initialContact", "Inicio"),
        ("previous", "Revision65"),
        ("optical", "oraculo-estable"),
    ]:
        item[key] = read(ROOT / (p + ".json"))
    item["uniqueHands"] = len(seen)
    item["uniqueFilms"] = len(digests)
    item["recommend"] = (
        all(item[n]["reader"]["pass"] for n in ("examen", "camara"))
        and config["policy"]["removed"] > 0
    )
    save(HERE / "Resultados.json", item)
    OUT.mkdir(parents=True, exist_ok=True)
    for f in (
        "Resultados.json",
        "Ver-Capas-66.command",
        "Entrenamiento.json",
        "Nube.json",
        "Politica.json",
    ):
        shutil.copy2(HERE / f, OUT / f)
    if (HERE / "README.md").exists():
        shutil.copy2(HERE / "README.md", OUT / "Estudio.md")
    print("Manos", len(seen), "MP4", len(digests), "Candidata", item["recommend"])


if __name__ == "__main__":
    main()
