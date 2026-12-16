"""Informe HTML local. Solo datos simulados del segundo banco de intervenciones."""
from pathlib import Path
import sys,json
source=Path(sys.argv[1])
fields=json.loads((source/'campos.json').read_text())
labels=json.loads((source/'pares.json').read_text())
for l in labels:
    d=fields[str(l['scene'])][l['variant']]
    if d:
        d.update({k:l[k] for k in ('operator','finger','family','target')})
out=Path(sys.argv[2])
out.write_text(Path(__file__).with_name('informe.html.in').read_text().replace('/*SIM*/{}',json.dumps(fields,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')))
