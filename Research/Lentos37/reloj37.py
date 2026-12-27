"""Un instante de cruce, una curva local y una salida explícita de cruce futuro."""
from functools import lru_cache
import torch
from torch import nn
from torch.nn import functional as F

from banco37 import ROOT
from campos35 import AXIS
from red33 import Layer

SEEDS = (37123, 37139, 37157)
SCALES = (1., .80, .62)


def warp(z, m, scale, axis):
    """Cambiar el ritmo alrededor de t=0. Sin copiar una muestra oculta o fuera del soporte."""
    p = (axis[None, :]/scale[:, None] - .25) * 5.
    p = p.round().where((p-p.round()).abs() < .0001, p)
    i = p.floor().clamp(0, len(AXIS)-2).long()
    j = torch.arange(len(z), device=z.device)[:, None]
    w = (p-i.float()).clamp(0., 1.)
    a, b = (1.-w)*m[j, i], w*m[j, i+1]
    ok = ((a+b >= .75) & (p >= 0.) & (p <= len(AXIS)-1)).float()
    y = (z[j, i]*a[..., None] + z[j, i+1]*b[..., None])/(a+b).clamp_min(.75)[..., None]
    return y*ok[..., None], ok


class Local(nn.Module):
    def __init__(self, dim):
        super().__init__()
        h = 48
        self.register_buffer('axis', torch.tensor(AXIS))
        self.stem = nn.Sequential(nn.Conv1d(dim, h, 1), nn.BatchNorm1d(h), nn.SiLU(),
                                  Layer(h, 1), Layer(h, 2), Layer(h, 3))
        self.local = nn.Sequential(nn.Conv1d(3*h+1, h, 1), nn.BatchNorm1d(h), nn.SiLU(),
                                   Layer(h, 1), Layer(h, 4), Layer(h, 8), Layer(h, 3), Layer(h, 1))
        self.read = nn.Conv1d(h, 3, 1)
        self.global_read = nn.Sequential(nn.Linear(h*3, 64), nn.SiLU(), nn.Linear(64, 3))

    def forward(self, x, m):
        def pool(y, w):
            return (y*w[:, None]).sum(2)/w.sum(1, keepdim=True).clamp_min(1.)
        z = self.stem(x.transpose(1, 2))
        begin = m*(m.cumsum(1) <= 7.)
        end = m*((m.sum(1, keepdim=True)-m.cumsum(1)) < 7.)
        ctx = [pool(z, v)[:, :, None].expand_as(z) for v in (begin, end)]
        y = z + self.local(torch.cat([z, *ctx, m[:, None]], 1))
        out = self.read(y)
        g = self.global_read(torch.cat([pool(y, v) for v in (begin, end, m)], 1))
        return out[:, 0] - 80.*(1.-m), out[:, 1], F.logsigmoid(out[:, 2]), g


def loss(net, z, m, d, t, scale):
    hist, stage, debt, g = net(z, m)
    axis = net.axis
    elapsed = axis[None]/scale[:, None]
    mask = m * (t[:, None] > 0.).float()
    observed = ((elapsed*m).amax(1) >= t).float() * (t > 0.).float()
    bce = F.binary_cross_entropy_with_logits
    def mean(v, w):
        return (v*w).sum()/w.sum().clamp_min(1.)
    def hub(a, b):
        return F.smooth_l1_loss(a, b, beta=.28, reduction='none')
    def ce(a, b):
        return bce(a, b.float(), reduction='none')
    target = (-.5*((elapsed-t[:, None])/.23)**2 - 80.*(1.-m)).softmax(1)
    dist = -(hist.log_softmax(1)*target).sum(1)
    point = (hist.softmax(1)*elapsed).sum(1)
    focus = torch.exp(-.5*((elapsed-t[:, None])/1.20)**2)
    w = mask * (.32 + 2.*focus)
    phase = ce(stage, ((elapsed-t[:, None])/.18).sigmoid())
    logd = d.clamp(.0025, 1.).log()
    # Un cruce aún no ocurrido no fuerza masa sobre el último cuadro.
    fit = mean(dist+.94*hub(point, t), observed)
    states = ce(g[:, 1], observed) + .48*ce(g[:, 2], (d*m + 1.-m).amin(1) <= .01)
    events = bce(g[:, 0], (t > 0.).float()) + mean(states, (t > 0.).float())
    a, b = point.chunk(2)
    paired = mean(hub(a, b), observed.reshape(2, -1).prod(0))
    return .60*fit + .38*paired + events + mean(phase + .80*hub(debt, logd), w)


@lru_cache(3)
def network(seed):
    saved = torch.load(ROOT/'pesos'/f'local-{seed}.pt', map_location='cpu', weights_only=True)
    net = Local(len(saved['mu']))
    net.load_state_dict(saved['state'])
    return net.eval(), saved['mu'], saved['sd']
