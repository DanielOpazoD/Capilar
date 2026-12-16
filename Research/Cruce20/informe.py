"""Informe local y autónomo. Las únicas entradas son los dos resúmenes sintéticos."""
from pathlib import Path
import json, sys

root=Path(__file__).parent
lots=[json.loads((root/(k+'.json')).read_text()) for k in ('primera','segunda')]
template=(root/'informe.html.in').read_text()
data=json.dumps(lots,ensure_ascii=False,allow_nan=False,separators=(',',':')).replace('<',r'\u003c')
Path(sys.argv[1]).write_text(template.replace('/*RESULTADOS*/[]',data))
