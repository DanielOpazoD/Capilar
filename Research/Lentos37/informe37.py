"""Informe transportable con los resultados agregados y sin conexión a internet."""
import json
from pathlib import Path
import sys


def make(dest):
    here = Path(__file__).parent
    data = json.loads((here/'datos/resultado.json').read_text())
    summary = {k:{a:data[k][a] for a in ('pooled','windows','delta','absent','new')} for k in ('t99','t90')}
    summary.update(safety={a:data['safety'][a] for a in ('control','antes','incompleto')},
                   totals=data['totals'])
    text = Path(__file__).with_suffix('.html').read_text()
    dest.write_text(text.replace('/*RESULTADOS*/',json.dumps(summary,allow_nan=False)),encoding='utf-8')


if __name__ == '__main__':
    make(Path(sys.argv[1]))
