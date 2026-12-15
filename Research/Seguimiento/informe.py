"""Informe autónomo. Incrusta solo tablas agregadas de simulaciones."""
import csv
import json
from pathlib import Path
import sys

source=Path(sys.argv[1])
template=Path(__file__).with_name('panel.html').read_text()
def rows(name):
    with (source/(name+'.csv')).open() as stream:return list(csv.DictReader(stream))
data={key:rows(key) for key in ('tramos','codificacion','cortes','controles','senales','motivos','riesgo')}
payload=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
Path(sys.argv[2]).write_text(template.replace('@@DATOS@@',payload))
