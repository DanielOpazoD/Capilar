"""Panel local de comparación. Sólo usa datos agregados de las evaluaciones."""
from pathlib import Path
import json
import sys


def build(out):
    def data(name):
        return json.loads((out/(name+'.json')).read_text())
    source=Path(__file__).with_name('resumen27.html').read_text()
    summary=dict(main=data('Resultados')['examen'],optical=data('Focos'),
                 precision=data('Precision'),light=data('Visibilidad')['all'])
    text=source.replace('/*REPORT*/',json.dumps(summary,ensure_ascii=False,allow_nan=False))
    for file in ['Focos.html','Laboratorio.html','Examen.html','Visibilidad.csv','Examen.csv','Focos.csv']:
        if not (out/file).is_file():
            raise ValueError('Falta el resultado '+file)
    (out/'Capilar.html').write_text(text)


if __name__=='__main__':
    build(Path(sys.argv[1]))
