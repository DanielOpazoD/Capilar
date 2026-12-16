"""Tabla autónoma para revisar por fuente, duración y origen temporal del error."""
from pathlib import Path
import json,sys
here=Path(__file__).parent
objects=[json.loads((here/(name+'.json')).read_text()) for name in ('ensayo','confirmacion')]
template=(here/'informe.html.in').read_text()
data=json.dumps(objects,ensure_ascii=False,allow_nan=False,separators=(',',':')).replace('<',r'\u003c')
Path(sys.argv[1]).write_text(template.replace('/*DATOS*/[]',data))
