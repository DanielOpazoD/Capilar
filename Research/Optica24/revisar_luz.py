from pathlib import Path
import json
import sys
from puntuar24 import join,stats,pose_score
w = Path(sys.argv[1])
rows = join(w/'confirmacion',w/'revisionLuz/confirmacion.jsonl',864)
d = dict(pose=pose_score(rows),selector=stats(rows,'value'),continua=stats(rows,'adapted'))
Path(sys.argv[2]).write_text(json.dumps(d,indent=2)+'\n')
