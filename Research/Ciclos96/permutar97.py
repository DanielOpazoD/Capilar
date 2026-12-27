"""Un restaurador local debe producir lo mismo en cada ventana permutada."""

from motor96 import ROOT, loadnets, write
from campo96 import profiles
import torch

torch.set_num_threads(1)


@torch.inference_mode()
def test():
    _, x, _, _ = profiles(88)
    v = torch.tensor(x[:16])
    perm = torch.randperm(38, generator=torch.Generator().manual_seed(9697))
    errors = []
    for m in loadnets(97):
        before = m(v)[2]
        shuffled = v[:, perm].clone()
        shuffled[:, :, 96:133] = 0
        after = m(shuffled)[2]
        errors.append(float((before[:, perm] - after).abs().max()) * 16)
    write(ROOT / "r97/Permutacion.json", errors)
    assert max(errors) < 1e-4
    print("Desvío máximo RGB con permutación y sin reloj previo", max(errors))


if __name__ == "__main__":
    test()
