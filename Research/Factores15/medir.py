"""Segunda pasada solo sobre los únicos vídeos elegibles. Sin acceso a etiquetas."""
import os
import sys
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Cobertura.evaluar import require, load
from Research.Pulp import run


def probe(root,source,name):
    original=load(root/source/(name+'.jsonl'))
    ids=[k for k,v in original.items() if v.get('limits')==['color_repetido']]
    paths=[root/'build'/name/(k+'.mp4') for k in ids]
    require(all(p.is_file() for p in paths),'Falta MP4')
    probes={}
    with ThreadPoolExecutor(int(os.getenv('THREADS',6))) as pool:
        for rows in pool.map(run.batch,[paths[i:i+4] for i in range(0,len(paths),4)]):
            for row in rows:
                k=row['id']
                probes[k]=row.pop('pauseProbe')
                require(original[k]==row,'Cambió la medición '+name+'/'+k)
    require(set(probes)==set(ids),'Falta candidato')
    return probes


if __name__=='__main__':
    run.binary=os.environ['BENCH']
    os.environ.update(CAPILAR_AUDIT='1',CAPILAR_PAUSAS='1')
    for key in ('CAPILAR_REFERENCE_215','EXPORT','PULP_DIAG','SUBSET'):
        os.environ.pop(key,None)
    root,source,dest=Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3])
    dest.mkdir(parents=True,exist_ok=True)
    for name in sys.argv[4:]:
        data=probe(root,source,name)
        (dest/f'{name}.json').write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
