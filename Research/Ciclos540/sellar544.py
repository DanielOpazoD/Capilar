from hashlib import sha256
import json, sys
from rutas544 import HERE


def manifest():
    paths = (
        list(HERE.glob("*.py"))
        + [
            HERE / n
            for n in (
                "Plan544.md",
                "Criterios544.md",
                "Contacto541.npz",
                "Rojo542.npy",
                "Desarrollo544.json",
            )
        ]
        + list((HERE / "nube").glob("**/*.*"))
    )
    paths += [
        HERE.parent / "Ciclos534" / n
        for n in "Arboles538.npz decision538.py diagnostico538.py identidad538.py inferir537.py lector538.py malla535.py metricas538.py optica538.py rutas538.py sensor534.py train537.py".split()
    ]
    paths += [HERE.parent / "Ciclos528" / n for n in ("optica528.py", "tejido529.py")]
    return {
        str(p.relative_to(HERE.parent)): sha256(p.read_bytes()).hexdigest()
        for p in sorted(paths)
        if p.suffix in (".py", ".npz", ".npy", ".json", ".md")
        and p.name != "panel544.py"
    }


def verify():
    expected = json.loads((HERE / "Sello544.json").read_text())
    if manifest() != expected:
        raise ValueError("Diferencia con la versión congelada")


if __name__ == "__main__":
    if sys.argv[1:] == ["freeze"]:
        with (HERE / "Sello544.json").open("x") as f:
            json.dump(manifest(), f, indent=2)
    else:
        verify()
