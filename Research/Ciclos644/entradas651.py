"""Preparar solo las señales del segundo experimento, sin entrar en sus resultados."""

import torch

import banco651
import huella647
import inferir645

if __name__ == "__main__":
    torch.set_num_threads(1)
    for series in banco651.EXTRA:
        for camera in banco651.CAMERAS:
            bank = series + camera
            huella647.run(bank)
            inferir645.infer(bank)
