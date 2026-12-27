"""Salida de Terminal para el selector de archivos del Mac."""
import argparse
from pathlib import Path
import torch
from analizar38 import read


def seconds(value):
    return f'{value:.2f}'.replace('.',',')+' s'


def describe(result):
    if 't90_s' not in result:
        cause = result.get('motivo','señal insuficiente')
        if cause in ('la rama de fracción aún admite un cruce futuro','el color aún puede estar recuperándose'):
            cause = 'el color aún podría estar recuperándose al final del video'
        return f'No hay una cifra confirmada.\nMotivo probable — {cause}.'
    lo,hi = result['banda_descriptiva_s']
    return '\n'.join([
        'T90 estimado del pulpejo    '+seconds(result['t90_s']),
        'Banda orientativa           '+seconds(lo)+' a '+seconds(hi),
        '',
        'Momentos dentro del video',
        'Inicio de retirada          '+seconds(result['retirada_s']),
        'Recuperación del 90 %       '+seconds(result['cruce_en_archivo_s']),
        '',
        'La banda se ajustó con simulaciones. Puede fallar en grabaciones reales.',
        'Esta prueba no indica cuándo detener la grabación.'
    ])


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('video',type=Path)
    args = cli.parse_args()
    torch.set_num_threads(1)
    print()
    print(describe(read(args.video,confirm=True)))
