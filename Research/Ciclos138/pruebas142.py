"""Validar el orden causal y la interfaz sin tocar el examen."""

from unittest.mock import patch
from bancos138 import ROOT, CACHE, source, prev, load_np, write, read
from confirmar139 import evidence, confirm, witnesses
from desarrollo139 import stack
from inferir140 import infer, load
from proyeccion138 import free
from lector142 import Reader, screen, finish
import numpy as np
import torch


def forbidden(*args, **kwargs):
    raise AssertionError("se llamó al reloj sin confirmación")


def audit():
    torch.set_num_threads(1)
    policy = read(ROOT / "r141/Politica.json")
    z = stack("140")
    ref = np.load(CACHE / "testigos.npy")
    accept, _ = confirm(evidence(z, ref), policy["gate"])
    shuffled = dict(z)
    for k in ["exp", "neural", "hybrid", "weight"]:
        shuffled[k] = np.full_like(z[k], np.nan)
    after, _ = confirm(evidence(shuffled, ref), policy["gate"])
    np.testing.assert_array_equal(after, accept)
    flips = int((accept != after).sum())
    del z, shuffled
    x = np.load(source("137") / "x.npy")[:24]
    s = witnesses(x)
    v = np.load(prev.folder("137") / "134.npz")["exists"]
    np.testing.assert_allclose(s[:, 4:], v[:24], atol=1e-5)
    raw = infer(x, True)
    max_diff = 0
    for j in (5, 16, 22, 31):
        changed = x.copy()
        changed[:, j:, 172:] += 1.2
        test = infer(changed, True)
        for k in (
            "level",
            "stable",
            "vote",
            "sigma",
            "exp",
            "neural",
            "hybrid",
            "weight",
        ):
            a = raw[k][:, :, :j]
            b = test[k][:, :, :j]
            np.testing.assert_allclose(a, b, atol=1e-5)
            max_diff = max(max_diff, float(abs(a - b).max()))
        np.testing.assert_allclose(
            free(raw["level"].mean(1))[0][:, :j],
            free(test["level"].mean(1))[0][:, :j],
            atol=1e-5,
        )
    for idx, model in enumerate(load()):
        if idx < 6:
            continue
        a = torch.tensor(x[:5])
        b = a.clone()
        b[:, :, 192:] += ((1 - model.mask) * 2).expand(len(b), 38, 13, 4).flatten(2)
        with torch.no_grad():
            for before, after in zip(model(a), model(b)):
                torch.testing.assert_close(before, after)
    # El detector debe funcionar con todas las proyecciones y relojes bloqueados.
    with patch("r140.red140.Net.project", forbidden), patch(
        "lector142.review", forbidden
    ):
        actual = screen(x, policy)
        y = x.copy()
        y[:, :, :172] = np.nan
        np.testing.assert_array_equal(actual[0], screen(y, policy)[0])
        reader = object.__new__(Reader)
        reader.policy = policy
        with patch(
            "lector142.observe", return_value=(np.zeros((39, 150, 4), "f"), 0.0)
        ):
            assert not reader.analyze("nulo")["confirmed"]
    events, clocks = finish(np.zeros(4, bool), None, None, None, policy)
    assert events == clocks == [None] * 4
    result = dict(
        profiles=len(accept),
        changed=flips,
        prefixDifference=max_diff,
        partitions=6,
        projectionsDisabled=True,
        proposalBlocked=True,
    )
    write(ROOT / "r141/Pruebas.json", result)
    print(result)


if __name__ == "__main__":
    audit()
