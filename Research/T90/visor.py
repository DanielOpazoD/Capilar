"""Construye un visor sin conexión, sin vídeos ni dependencias externas."""
import csv
import json
from pathlib import Path
from desglose import OUT

def main():
    with (OUT/'celdas.csv').open() as f:
        d={}
        for r in csv.DictReader(f):
            key='|'.join(r[k] for k in ('p','fps','oculto_s','ruido_pct','bits','T_s'))
            values=[float(r[k]) if r[k] else None for k in ('sesgo_s','de_s','sesgo_visible_s','mae_s')]
            d.setdefault(key,[]).append([r['cola'],int(r['emitidas']),int(r['total']),*values])
    assert len(d)==5760 and all(len(v)==6 for v in d.values())
    template=Path(__file__).with_name('plantilla.html').read_text()
    (OUT/'Visor.html').write_text(template.replace('/*DATOS*/',json.dumps(d,separators=(',',':'))))

if __name__=='__main__':
    main()
