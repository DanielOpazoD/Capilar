"""Generar la comparación HTML local desde los recuentos agregados."""
import csv
import json
from pathlib import Path
import sys

folder=Path(__file__).resolve().parent
with (folder/'resultados/evaluacion.csv').open() as stream:
    rows={r['lote']:r for r in csv.DictReader(stream)}
page=(folder/'panel.html').read_text()
Path(sys.argv[1]).write_text(page.replace('@@DATA@@',json.dumps(rows,ensure_ascii=False)))
