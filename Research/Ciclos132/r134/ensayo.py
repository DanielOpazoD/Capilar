"""Contratos sobre ejemplos de entrenamiento. No abre los exámenes."""

from pathlib import Path
import torch
from entrenar134 import prepare
from red134 import Net, loss, draw

if __name__ == "__main__":
    torch.set_num_threads(1)
    torch.manual_seed(132)
    data = prepare("cpu", Path(__file__).resolve().parents[3] / "build/ciclos132/134")
    x, y = draw(*data["entrena"], 12)
    for i in (0, 3, 6, 9):
        m = Net(i)
        z = loss(m, x, y)
        z.backward()
        assert torch.isfinite(z)
        assert all(
            p.grad is None or torch.isfinite(p.grad).all() for p in m.parameters()
        )
        m.eval()
        with torch.no_grad():
            u = m(x)
            assert u[14].shape == u[15].shape == (12, 38, 39)
            assert (u[15] > 0).all() and u[16].shape == (12, 39)
            a = x.clone()
            a[:, 18:] += 2
            v = m(a)
            for k in [0, 1, 2, 3, 14, 15, 20, 21]:
                torch.testing.assert_close(
                    v[k][:, :18], u[k][:, :18], atol=1e-5, rtol=1e-6
                )
            a = x.clone()
            a[:, :, :172] = -3
            for b, c in zip(m(a), u):
                torch.testing.assert_close(b, c)
        print(i, float(z.detach()), flush=True)
