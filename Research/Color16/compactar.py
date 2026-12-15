"""Guardar solo las entradas de entrenamiento de simulaciones históricas sin video."""
import gzip
import json
from pathlib import Path
import sys

from datos import training,require


def save(source,dest):
    examples=training(source)
    require(len(examples)==2194,'Historias incompletas')
    packed=[]
    for s in examples:
        origin,key=s.key.split('/')
        require(origin.split('_')[0] in ('13','14','15') and key.isnumeric(),'Origen no esperado')
        a={k:s.lab[k] for k in ['id','registro','seed','fps','phase','release','t90','brillo'] if k in s.lab}
        b={k:s.raw[k] for k in ['id','seconds','onset','end','lo','hi','state','point','colorFeatures']}
        packed.append(json.dumps(dict(origen=origin,lab=a,obs=b),sort_keys=True,separators=(',',':')))
    dest.write_bytes(gzip.compress(('\n'.join(packed)+'\n').encode(),mtime=0))


if __name__=='__main__':
    save(Path(sys.argv[1]),Path(sys.argv[2]))
