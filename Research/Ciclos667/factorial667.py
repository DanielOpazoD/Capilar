"""Cuatro tejidos por dos luces, en contraste relativo de la cámara 570."""

import torch
from observacion576 import C, R


def render(n, seed, device="cpu", held=False):
    """No usa la clase de tejido para decidir dónde o cuándo cambia la luz.

    Salidas en orden familia × luz × tejido. Los objetivos de entrenamiento
    nunca forman parte de la entrada. La tercera coordenada de pose no existe.
    """
    gen = torch.Generator(device=device).manual_seed(seed)

    def draw(a=0.0, b=1.0, *shape):
        return a + (b - a) * torch.rand(n, 1, 1, *shape, device=device, generator=gen)

    def noise(*shape):
        return torch.randn(n, *shape, device=device, generator=gen)

    def cat(*args):
        return torch.cat(args, -1)

    xy = torch.cat(
        [torch.as_tensor(u, device=device, dtype=torch.float32) for u in (C, R)]
    )
    x, y = xy.T
    core = (torch.arange(21, device=device) < 13).float()
    t = (
        torch.cat(
            [torch.arange(-40, -20, device=device), torch.arange(101, device=device)]
        )[None, :, None]
        / 10
    )
    post = (t >= 0).float()
    a, b = draw(-3.14, 3.14), draw(-3.14, 3.14)
    u = draw(0.67, 1.93)
    mix = draw(0.05, 0.9)
    duration = torch.where(draw() < 0.6, draw(6, 7.997), draw(1, 6))
    late = draw(8.003, 11.5)

    def level(d):
        r = t.relu() / d
        return 1 - 10 ** (-(mix * r**u + (1 - mix) * r ** (2.3 - 0.58 * u)))

    p = level(duration)
    stop = torch.minimum(p, draw(0.80, 0.89995))
    phase = torch.stack([p, stop, level(late), p * 0], 1)
    axis = x * a.sin() + y * a.cos()
    delay = draw(0, 0.85) * axis
    patch = draw(0.45, 1.7) * (1 + draw(0.02, 0.27) * axis)
    signature = cat(draw(-0.93, -0.48), draw(-0.65, 0.30), draw(0.55, 1.26))
    remaining = (1 - phase) * (1 - delay[:, None] * phase) * post[:, None]
    remaining = (
        remaining * torch.tensor([1, 1, 1, 0], device=device)[None, :, None, None]
    )
    tissue = (remaining * core * patch[:, None])[..., None] * signature[:, None, None]
    # Común a los ocho escenarios, incluido el caso sin blanqueamiento.
    freq = draw(0.8, 3.7)
    pitch = draw(0.003, 0.16) * torch.sin(t * freq + a) + draw(
        -0.22, 0.22
    ) * post * torch.exp(-t.relu() / draw(1, 5))
    roll = draw(0.003, 0.14) * torch.cos(t * freq * 1.22 + b)
    pos = cat(pitch, roll)
    motion = ((pitch + 0.31 * roll) * patch * core * draw(0.35, 2.2))[
        ..., None
    ] * signature[:, None]
    global_light = 0.27 * torch.sin(0.9 * freq * t + b) * (1 + 0.26 * axis)
    drift = (
        global_light[..., None]
        * cat(draw(-0.32, 0.32), draw(-0.25, 0.25), draw(0.6, 1.2))[:, None]
    )
    k = draw(-0.55, 0.55)
    glow = torch.exp(
        -draw(1, 7) * ((x - 0.5 * (t * 0.67 + b).sin()) ** 2 + (y - k) ** 2)
    )
    glint = glow * draw(0.02, 0.32)
    drift = (
        drift
        + glint[..., None]
        * cat(draw(-0.6, 0.32), draw(-0.3, 0.6), draw(0.4, 1.3))[:, None]
    )
    # Segunda exposición. En desarrollo hay sombra, giro proyectado y
    # cambios cromáticos locales. Se reservan borde móvil y memoria de cámara.
    if held:
        edge = torch.sigmoid(
            draw(10, 24) * (axis + 0.58 * torch.sin(t * draw(0.3, 1.5) + a))
        )
        profile = (
            edge
            * torch.sigmoid((t - draw(1, 7)) * draw(2, 8))
            * post
            * draw(-0.76, 0.76)
        )
        light = (
            profile[..., None]
            * cat(draw(-1, 1), draw(-1, 1), draw(0.45, 1.25))[:, None]
        )
    else:
        lobe = torch.exp(
            -draw(1, 5) * ((x - k) ** 2 + (y - 0.27 * (t * 0.51 + b).cos()) ** 2)
        )
        footprint = torch.where(draw() < 0.6, core * (0.7 + 0.3 * lobe), lobe)
        decay = post * torch.exp(-t.relu() / draw(0.6, 6))
        ramp = post * (1 - torch.exp(-(t - draw(0.2, 6.8)).relu() / draw(0.2, 3)))
        profile = (
            torch.where(draw() < 0.5, decay, ramp)
            * draw(-0.65, 0.82)
            * footprint
            * patch
        )
        light = (
            profile[..., None] * (signature + draw(-0.36, 0.36, 3).squeeze(1))[:, None]
        )
    fields = torch.stack((drift, drift + light), 1)
    z = tissue[:, None] + motion[:, None, None] + fields[:, :, None]
    if held:
        # Arrastre solo dentro de cada ventana, nunca a través de la presión.
        prev = torch.cat(
            [z[:, :, :, :1], z[:, :, :, :19], z[:, :, :, 20:21], z[:, :, :, 20:-1]], 3
        )
        z = z + draw(0.16, 0.62)[:, :, :, None, None, None] * (prev - z)
    z = z + (noise(121, 21, 3) * draw(0.004, 0.042, 1))[:, None, None]
    z = z - z[:, :, :, :10].median(3, keepdim=True).values
    q = noise(121, 21) * draw(0.02, 0.17) - glint
    q = q - q[:, :10].median(1, keepdim=True).values
    q = q[:, None, None].expand(-1, 2, 4, -1, -1)
    pos = pos - pos[:, :1] + noise(121, 2) * 0.0003
    pos = pos.masked_fill(draw() < 0.05, float("nan"))[:, None, None].expand(
        -1, 2, 4, -1, -1
    )
    event = cat(
        duration,
        torch.full_like(p[:, :1], float("inf")),
        late,
        torch.full_like(p[:, :1], float("inf")),
    )
    event = event.expand(-1, 2, -1)

    def central(v):
        return v[..., 20:, :13, 0].mean(-1)

    red = central(tissue)[:, None].expand(-1, 2, -1, -1)
    move = central(motion - motion[:, :10].median(1, keepdim=True).values)[
        :, None, None
    ].expand_as(red)
    other = central(z) - red - move
    labels = torch.stack(
        (red, move, other, phase[:, :, 20:, 0][:, None].expand_as(red)), -1
    )
    return tuple(v.flatten(0, 2) for v in (z, q, pos, event, labels))
