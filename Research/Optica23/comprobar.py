"""Comprobación de extremo a extremo sobre una pareja por intervención."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys
from banco import generate, design
from lector import run


def verify(folder):
    truth = {r['key']:r for r in map(json.loads,(folder/'truth.jsonl').read_text().splitlines())}
    preds = {r['key']:r for r in map(json.loads,(folder/'lectura.jsonl').read_text().splitlines())}
    with TemporaryDirectory() as tmp:
        for row in design('prueba'):
            if row['group']!=0:
                continue
            key = row['key']
            current = generate((Path(tmp),row))
            if current!=truth[key]:
                raise ValueError('Generación no reproducida',key)
            if run(Path(tmp)/(key+'.mp4'))!=preds[key]:
                raise ValueError('Lectura no reproducida',key)
    print('10 vídeos regenerados con idénticos bytes, posiciones y lecturas.')


if __name__=='__main__':
    verify(Path(sys.argv[1]))
