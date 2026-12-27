"""Visor de la réplica. Los ejemplos son ilustraciones elegidas tras decidir."""

import json

import numpy as np

from confirmar612 import CONFIRM
from patron608 import family602
from reconstruir610 import HERE, WORK, optics, restore
from replica612r import apply


def illustration(bank, row, title):
    seed = int(row["grupo"])
    cause = row["caso"]
    mode = "otrasLuces" if bank == "cambio612" else CONFIRM[bank][2]
    fam, ideal = family602(mode, seed)
    index = int(row["id"].split(".")[1])
    scene = fam[index]
    assert scene[0] == cause
    z, q, pos = [a.astype("f")[None] for a in scene[3:6]]
    _, colors = restore(z, q, pos)
    raw, plane = optics(z)
    x = {"observado": raw[0], "plano": plane[0], "red": colors["red"][0], "ideal": ideal[index]}
    sample = {k: row[k] for k in ("id", "caso", "verdad")}
    sample.update(serie=bank, nombre=title)
    for k, v in x.items():
        sample[k] = np.round(-np.median(v[:, :, 0], axis=1).astype(float), 6).tolist()
    return sample


def samples():
    out = []

    def add(bank, cause, kind, title, pair=False):
        rows = json.loads((WORK / f"{bank}.json").read_text())
        d, b = apply(bank, "612R")
        yes = np.isfinite(d)
        old = np.isfinite(b)
        case = np.array([r["caso"] == cause for r in rows])
        if pair:
            case &= np.array(
                [r["grupo"] == int(out[-1]["id"].split(".")[0]) for r in rows]
            )
        sel = {
            "rescued": ~old & yes,
            "avoided": old & ~yes,
            "kept": yes & old,
            "skipped": ~yes,
            "all": np.ones(len(d), bool),
            "incident": np.array([r["id"] == "6402955.6" for r in rows]),
        }[kind]
        ids = np.flatnonzero(sel & case)
        if not len(ids):
            return
        i = ids[len(ids) // 2]
        item = illustration(bank, rows[i], f"{len(out) + 1:02d} · {title}")
        for key, values in [("base", b), ("actual", d)]:
            item[key] = float(values[i]) if np.isfinite(values[i]) else None
        out.append(item)

    add("cambio612", "mixta", "incident", "El fallo que motivó la revisión")
    add("centralR", "mixta", "avoided", "Alarma evitada")
    add("luzR", "llega", "rescued", "Medición recuperada")
    add("centralR", "mixta", "kept", "Alarma persistente")
    add("centralR", "llega", "avoided", "Abstención nueva")
    add("centralR", "sombra", "skipped", "Sombra aislada")
    add("parR", "llega", "all", "Tejido del par")
    add("parR", "copia", "all", "Copia del mismo par", True)
    for k in ("observado", "plano", "red", "actual", "base"):
        assert out[-2][k] == out[-1][k]
    return out


def render(work=WORK):
    results = json.loads((work / "Resultados612R.json").read_text())
    assert results["total"]["completa"] and set(results["total"]["series"]) == set(
        CONFIRM
    )
    template = (HERE / "panel612.html.in").read_text()
    template = (
        template.replace("Capilar 612", "Capilar 612R")
        .replace('"612"', '"612R"')
        .replace(">612<", ">612R<")
    )
    template = template.replace(
        "const banks={",
        'const banks={centralR:"Principal",luzR:"Dos fuentes de luz",parR:"Copias ópticas",swiftR:"Captura Swift",cambio612:"Prueba anterior",',
    )
    template = template.replace(
        'text("why",causes[r.caso]?.[1]||"");',
        """text("why", r.serie==="cambio612" ? "612 informó 5,92 s. El tejido llegó al 81,75 %. Esta toma motivó la revisión y queda fuera de la confirmación." : causes[r.caso]?.[1]||"");""",
    )
    template = template.replace(
        "Resultados frente a 607", "Confirmación frente a 607"
    ).replace(
        "La cámara recoge cambios del tejido y de la luz. La red intenta separar ambos efectos. En estas escenas podemos comparar su reconstrucción con el color que programó el simulador.",
        "La red estima el color que tendría el tejido sin cambios de iluminación. Para recuperar una toma descartada, 612R comprueba además el retorno al reposo de 9 a 10 s. El tiempo informado sigue siendo el T90.",
    )
    data = json.dumps(
        {
            "samples": json.loads((work / "Ejemplos612R.json").read_text()),
            "results": results,
        },
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )
    (HERE / "Capilar612R.html").write_text(
        template.replace("/*DATOS612*/", data.replace("<", r"\u003c"))
    )


if __name__ == "__main__":
    (WORK / "Ejemplos612R.json").write_text(
        json.dumps(samples(), indent=1, ensure_ascii=False, allow_nan=False) + "\n"
    )
    render()
