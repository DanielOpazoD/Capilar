"""Construcción de pares de entrenamiento con una cámara que cambia el color local."""

import torch
from geometria614 import describe


def observe(z, q, pos):
    # Lo disponible para una sola captura. El centro carece de la etiqueta de tejido.
    raw = z[:, 20:, :13].mean(2)
    return torch.cat((describe(z, q, pos), raw), 2)


def camera(z):
    """Dos memorias causales con contexto anisótropo. Un procesador por familia."""
    from dominio596 import XY

    count = len(z) // 8
    if count * 8 != len(z) or z.shape[1:] != (121, 21, 3):
        raise ValueError("Se necesitan familias completas")
    dev = z.device

    def draw(a, b, *shape):
        return torch.rand((count, *shape), device=dev) * (b - a) + a

    # Respuesta temporal. El ajuste de cada cuadro solo ve cuadros anteriores.
    t = torch.arange(101, device=dev)
    lag = t[:, None] - t[None, :] - 1

    def history(tau):
        beta = torch.exp(-0.1 / tau)
        return (1 - beta) * beta.pow(lag.clamp_min(0)) * (lag >= 0)

    f = draw(0.1, 0.92, 1, 1)
    taps = f * history(draw(0.18, 1.3, 1, 1)) + (1 - f) * history(draw(1.3, 3.5, 1, 1))
    coords = torch.tensor(XY, device=dev, dtype=z.dtype)
    scaled = coords[None] / draw(0.14, 0.76, 1, 2)
    radii = (scaled[:, :, None] - scaled[:, None]).square().sum(3)
    neighborhood = (-0.5 * radii).softmax(2)
    strength = draw(0.035, 0.35, 1, 1, 1)
    ratios = torch.cat(
        (
            torch.ones_like(strength),
            draw(0.65, 1.35, 1, 1, 1),
            draw(0.32, 1.5, 1, 1, 1),
        ),
        3,
    )
    signal = z[:, 20:]
    smooth = neighborhood.repeat_interleave(8, 0)[:, None] @ signal
    memory = taps.repeat_interleave(8, 0) @ smooth.flatten(2)
    feedback = memory.reshape_as(signal) * (strength * ratios).repeat_interleave(8, 0)
    cap = draw(0.25, 0.85, 1, 1, 1).repeat_interleave(8, 0)
    out = z.clone()
    out[:, 20:] = signal - feedback.clamp(-cap, cap)
    return out


def pairs(z, q, pos, ideal):
    other = camera(z)
    x0 = observe(z, q, pos)
    x1 = observe(other, q, pos)
    tissue = ideal[:, :, :, 0].mean(2)
    environment = x0[:, :, 96] - tissue
    processor = x1[:, :, 96] - x0[:, :, 96]
    y0 = torch.stack((tissue, environment, torch.zeros_like(processor)), 2)
    y1 = torch.stack((tissue, environment, processor), 2)
    return torch.stack((x0, x1), 1), torch.stack((y0, y1), 1)
