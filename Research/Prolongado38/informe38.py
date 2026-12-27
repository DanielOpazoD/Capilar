"""Genera un documento interactivo local con los experimentos sintéticos de Capilar 38."""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def make(dest, folder):
    def load(name):
        return json.loads((folder/f'{name}.json').read_text())
    study = load('resultado')
    replica = load('replica')
    bundle = {'main':{ref:{k:study[ref][k] for k in ('pooled','windows','paired','absent')}
                      for ref in ('t90','t99')},'extra':replica,'safety':study['all_safety'],
              'pairs':load('pares'),'horizons':load('horizontes')}
    page = (HERE/'informe38.html').read_text(encoding='utf-8')
    payload = json.dumps(bundle,ensure_ascii=False,allow_nan=False,separators=(',',':'))
    assert page.count('__DATOS__')==1
    dest.write_text(page.replace('__DATOS__',payload.replace('<',r'\u003c')),encoding='utf-8')


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('dest',type=Path)
    cli.add_argument('--datos',type=Path,default=HERE/'datos')
    opt = cli.parse_args()
    make(opt.dest,opt.datos)
