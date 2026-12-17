"""Crear un caso sintético nuevo con los pesos de 65. No requiere cuenta ni acceso a Google."""

import argparse
import json
import secrets
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch
from banco62 import sim

from datos65 import HERE, OUT, save, signature
from fisica_gpu import mechanics
from generar65 import Material
from motor65 import render
from piel65 import plate


def local_library(seed):
    k = seed % 3
    training = json.loads((HERE / "Pesos65.json").read_text())
    net = Material(training["aggregate"], k)
    net.load_state_dict(
        {name: torch.tensor(arr, dtype=torch.float32) for name, arr in training["models"][k].items()},
        strict=True,
    )
    torch.manual_seed(seed * 97 + 651)
    with torch.no_grad():
        m, z, props, style = net.eval()(3, d=128, export=True)
        # d=128 permite un número impar de filas, se interpola el campo suave independientemente.
        return k, dict(
            albedo=m.numpy(),
            relief=z.numpy(),
            shape=props.numpy(),
            latent=style.numpy(),
            **mechanics(props, m.size(1), 128),
        )


def build(a, folder):
    assert 0 < a.seed < 10**9
    if not (0.9 <= a.t90 <= 9.8):
        raise ValueError("El T90 debe estar entre 0,9 y 9,8 segundos.")
    if a.fps not in (20, 24, 30) or a.ancho not in (108, 144, 180, 270, 360):
        raise ValueError("Escala no disponible")
    seed = 2200000 + a.seed
    style = local_library(a.seed)
    original = sim.series

    def series(name, num):
        for item in original(name, num):
            yield dict(item, width=a.ancho, fps=a.fps, start=round(item["start"] * a.fps) / a.fps)

    with patch.object(sim, "series", series):
        cfg, h = plate("giro" if a.brillo else "usual", seed, "movil", False, style)
    h.glove = a.guante
    h.color = np.array([0.10, 0.31, 0.56] if a.guante else [0.51, 0.24, 0.15])
    h.occlusion = {}
    h.sigma *= 0.60 if a.ancho >= 270 else 1.0
    if not a.brillo:
        cfg.update(shine62=0.0, spec=False, sweep=0.0)
    if a.estable:
        cfg.update(move=0.0, zoom51=0.0, roll51=0.0, tilt=0.0, depth62=0.0)
    goal = None if a.ley in ("nulo", "detenido") else a.t90
    light = {"suave": 0.0, "contacto": 0.65, "profunda": 0.92}[a.sombra]
    r = dict(
        cfg,
        contact65=light,
        crf=a.crf,
        key="Caso",
        law61=a.ley,
        virtual=a.t90,
        goal=goal,
        limit61=0.105,
    )
    folder.mkdir(parents=True, exist_ok=False)
    meta, cam, truth = render(folder, h, r, h, refine=True)
    file = folder / "Caso.mp4"
    assert meta["sha256"] == signature(file)
    t, d = truth
    curve = np.column_stack((t, d))
    np.savetxt(
        folder / "Curva.csv",
        curve[t >= 0],
        delimiter=",",
        header="desde_retirada_s,deficit_simulado",
        comments="",
        fmt="%.7f",
    )
    label = dict(
        uso="Investigación con imágenes simuladas",
        semilla=a.seed,
        modelo=style[0],
        T90=goal,
        ley=a.ley,
        guante=a.guante,
        sombra=a.sombra,
        brillo_intenso=a.brillo,
        camara_estable=a.estable,
        ancho=a.ancho,
        fps=a.fps,
        crf=a.crf,
        inicio_s=r["start"],
        dedos=h.n,
        indice_objetivo=h.target,
        tau_mecanica_s=h.p65["tau"].tolist(),
        pico_movimiento_px=cam.maxMotion,
        error_inverso_px=cam.maxResidual,
        sha256=meta["sha256"],
    )
    save(folder / "Referencia.json", label)
    print("Video sintético guardado en", file, flush=True)
    return file


def ask(msg, default):
    return input(msg + " [" + str(default) + "]  ").strip() or str(default)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=secrets.randbelow(1000000) + 1)
    p.add_argument("--t90", type=float, default=3.0)
    p.add_argument("--ancho", type=int, choices=[108, 144, 180, 270, 360], default=270)
    p.add_argument("--fps", type=int, choices=[20, 24, 30], default=30)
    p.add_argument("--crf", type=int, choices=range(14, 29), default=18)
    p.add_argument(
        "--ley", choices=["simple", "doble", "pausa", "detenido", "nulo"], default="simple"
    )
    p.add_argument("--sombra", choices=["suave", "contacto", "profunda"], default="suave")
    for key in ("guante", "brillo", "estable", "asistente"):
        p.add_argument("--" + key, action="store_true")
    p.add_argument("--carpeta", type=Path)
    a = p.parse_args()
    if a.asistente:
        print(
            "Capilar 65 · Simulador local de investigación\nPulsa Intro para aceptar la opción entre corchetes."
        )
        print(
            "1  Continuo    2  Dos fases    3  Con pausa    4  Detenido al 89,5 %    5  Sin recuperación"
        )
        while True:
            j = ask("Trayectoria", "1")
            if j in ["1", "2", "3", "4", "5"]:
                break
        a.ley = ["simple", "doble", "pausa", "detenido", "nulo"][int(j) - 1]
        if a.ley not in ("nulo", "detenido"):
            while True:
                try:
                    a.t90 = float(
                        ask("T90 simulado en segundos entre 0,9 y 9,8", 3).replace(",", ".")
                    )
                    if 0.9 <= a.t90 <= 9.8:
                        break
                except ValueError:
                    pass
        a.guante = ask("¿Operador con guante? s/n", "n").lower().startswith("s")
        a.brillo = ask("¿Reflejo intenso y giro? s/n", "n").lower().startswith("s")
        while True:
            level = ask("Sombra del operador    1  Suave    2  De contacto    3  Profunda", "1")
            if level in ("1", "2", "3"):
                a.sombra = ["suave", "contacto", "profunda"][int(level) - 1]
                break
        print("Generando el video en el Mac…")
    base = a.carpeta or OUT / "Casos"
    folder = base / f"mano-{a.seed}-{secrets.token_hex(3)}"
    torch.set_num_threads(2)
    file = build(a, folder)
    if a.asistente and sys.platform == "darwin":
        subprocess.run(["open", str(file)])


if __name__ == "__main__":
    main()
