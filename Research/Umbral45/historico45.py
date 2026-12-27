"""Calcular las vistas con los pesos finales para la escala y las regresiones."""
from aprender45 import prepare
from arbol45 import infer,load
from banco45 import ROOT,save
from red45 import digests
import json
import sys


def run(name):
    directory = ROOT/'modelos'/name
    assert name in ('calibracion','breves')
    assert digests()==json.loads((directory/'pesos.json').read_text())
    data = prepare(name)
    infer([v for row in data for v in row['views']],load())
    save(ROOT/(name+'.json'),data)
    print(name,len(data),flush=True)


if __name__=='__main__':
    for name in sys.argv[1:]:
        run(name)
