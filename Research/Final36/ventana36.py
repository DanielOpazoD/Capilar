"""Generar el informe interactivo sin conexión desde los agregados de Git."""
import json
from pathlib import Path
import sys


def create(output):
    root=Path(__file__).parent
    data=json.loads((root/'datos/resultado.json').read_text())
    fields={block:{t:{m:v[m] for m in ('prev','final')} for t,v in data[block].items()
                   if t.startswith(('t90_','t99_'))} for block in ['byTime','slow']}
    template=Path(__file__).with_suffix('.html').read_text()
    output.write_text(template.replace('/*RESULTADOS*/',json.dumps(fields,allow_nan=False)))


if __name__=='__main__':
    create(Path(sys.argv[1]))
