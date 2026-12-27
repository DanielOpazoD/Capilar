"""Dos ritmos del mismo caso por paso. Solo mira formación histórica."""
import time
import numpy as np
import torch
from entrenar36 import prepare
from reloj37 import SEEDS, ROOT, Local, loss, warp


def train(data, mu, sd, seed, dev, epochs=25):
    dest = ROOT/'pesos'/f'local-{seed}.pt'
    if dest.exists():
        return
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    z, m, t, d = data
    net = Local(len(mu)).to(dev)
    opt = torch.optim.AdamW(net.parameters(), lr=.0033, weight_decay=.016)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs, eta_min=.00012)
    start = time.monotonic()
    for epoch in range(epochs):
        order = rng.permutation(len(t))
        for j in range(0, len(t), 160):
            batch = order[j:j+160]
            n = len(batch)
            ids = torch.as_tensor(np.tile(batch, 2), device=dev)
            windows = rng.choice(4, 2*n, p=[.09, .16, .29, .46])
            k = torch.as_tensor(windows, device=dev)
            stretch = np.r_[rng.uniform(.82, 1.49, n), rng.uniform(.55, 1.09, n)]
            stretch[rng.random(2*n) < .20] = 1.
            mask = m[k, ids]
            # El anclaje óptico nunca puede usar cola posterior a la vista.
            scale = torch.minimum(torch.tensor(stretch, dtype=torch.float32, device=dev),
                                  net.axis[-1]/(net.axis*mask).amax(1).clamp_min(1.))
            z0 = torch.cat([z[k, ids].float(), d[ids, :, None]], 2)
            warped, valid = warp(z0, mask, scale, net.axis)
            a = warped[:, :, :-1]
            a = (a*(1.+.032*torch.randn_like(a[:, :1])) + .015*torch.randn_like(a))*valid[:, :, None]
            opt.zero_grad(set_to_none=True)
            v = loss(net, a, valid, warped[:, :, -1], t[ids], scale)
            v.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(), 2.)
            opt.step()
        sched.step()
        if epoch % 5 == 0 or epoch == epochs-1:
            print(seed, epoch+1, float(v.detach()), round(time.monotonic()-start, 1), flush=True)
    if not torch.isfinite(v).item():
        raise ValueError('Pérdida no finita')
    torch.save(dict(seed=seed, mu=mu, sd=sd, state=net.cpu().state_dict()), dest.with_suffix('.part'))
    dest.with_suffix('.part').replace(dest)


if __name__ == '__main__':
    torch.set_num_threads(2)
    device = 'mps' if torch.backends.mps.is_available() else 'cpu'
    (ROOT/'pesos').mkdir(parents=True, exist_ok=True)
    training = prepare(device)
    for s in SEEDS:
        train(*training, s, device)
