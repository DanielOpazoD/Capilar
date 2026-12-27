"""Extensión de entrada espacial que conserva intactos los lectores sellados."""

from functools import lru_cache
from importlib import import_module
from datos import ROOT, read, sha
import motor
from espacial import expand


def stamp(k):
    state = motor.stamp(k)
    for name in ("espacial.py", "iterar.py", "cadena.py", "banco86.py"):
        state[name] = sha(ROOT / name)
    return state


def verify(k):
    from sellar83 import verify as previous

    previous()
    if k < 86:
        return motor.verify(k)
    if stamp(k) != read(motor.folder(k) / "Sello.json"):
        raise ValueError("Cambió el ciclo " + str(k))


@lru_cache
def fixed(k):
    verify(k)
    return (
        motor.loadnets(k),
        read(motor.folder(k) / "Politica.json"),
        import_module(f"r{k}.regla"),
    )


def infer(module, nets, a):
    x = module.inputs(a) if hasattr(module, "inputs") else expand(a.x, a.rgb)
    return motor.predict(nets, x)


def run(k, a):
    if k < 86:
        return motor.run(k, a)
    nets, p, mod = fixed(k)
    before, _ = run(p["previous"], a)
    return mod.apply(a, before, infer(mod, nets, a), p)
