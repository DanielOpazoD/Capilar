"""Controles negativos de información prohibida y conexiones cruzadas."""

import banco69
import banco70
import banco71
import torch
from capas66 import save, sha
from confirmar69 import FRESH

from banco72 import HERE, ROOT, SETS
from entrenar72 import prepare
from inferir72 import load
from lotes72 import read
from red72 import Net, columns, loss


def split():
    old = {
        i
        for p in (
            *banco69.SETS.values(),
            *FRESH.values(),
            *banco70.SETS.values(),
            *banco71.SETS.values(),
        )
        for i in p
    }
    ids = [i for part in SETS.values() for i in part]
    assert len(ids) == len(set(ids)) and old.isdisjoint(ids)
    train = read(banco71.HERE / "Nube.json")["training"]
    assert sha(ROOT / "banco72.npz") == train["sha256"]
    return dict(newHands=len(ids), otherHands=len(old), overlap=0, bank=train["sha256"])


def check():
    torch.set_num_threads(2)
    torch.manual_seed(7227)
    batch = prepare("cpu", ROOT)["verifica"]
    x, y, g = [a[:12] for a in batch]
    result = []
    for i, m in enumerate(load()):
        selected = columns(i % 3)
        assert m.bands.tolist() == selected
        mask = [j for j in range(24) if j not in selected]
        changed = x.clone()
        changed[..., mask] = 300 * torch.randn_like(x[..., mask])
        with torch.inference_mode():
            a = m(x)
            b = m(changed)
            assert all(torch.equal(c, d) for c, d in zip(a, b, strict=True))
            assert all((a[j].diff(dim=1) >= 0).all() for j in (1, 2, 3))
            solo = m(x[1:2])
            for r, s in zip(solo, a, strict=True):
                torch.testing.assert_close(r, s[1:2], rtol=3e-5, atol=2e-5)
        u = x.clone().requires_grad_()
        pred = m(u)
        grad = torch.autograd.grad((pred[0] + pred[2][:, 1]).sum(), u)[0]
        assert torch.count_nonzero(grad[..., mask]) == 0
        assert (grad[..., selected].abs().sum((0, 1, 2)) > 0).all()
        v = Net(i).train()
        opt = loss(v, x, y, g)
        opt.backward()
        assert torch.isfinite(opt) and all(
            p.grad is not None and torch.isfinite(p.grad).all() for p in v.parameters()
        )
        result.append(
            dict(
                index=i,
                columns=selected,
                changed=len(mask),
                maxDifference=0,
                forbiddenGradient=0,
                single=True,
                quantiles=True,
                backward=True,
            )
        )
    save(HERE / "Aislamiento.json", dict(split=split(), readers=result, movies=len(x)))
    print("Aislamiento", len(result))


if __name__ == "__main__":
    check()
