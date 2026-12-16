"""Una predicción por vídeo. La referencia del simulador no entra en Swift."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json, os, sys, gzip, subprocess

def run(paths):
    output=subprocess.check_output([exe,*paths])
    if [json.loads(l)['id'] for l in output.splitlines()]!=[p.stem for p in paths]:
        raise ValueError('Salida incompleta o desordenada')
    return output

def process(name,paths):
    if not paths: raise ValueError('Sin archivos')
    Path('salida').mkdir(exist_ok=True)
    out=Path('salida',name+'.jsonl.gz')
    with ThreadPoolExecutor(int(os.getenv('THREADS','5'))) as pool, gzip.open(out.with_suffix('.tmp'),'wb',compresslevel=1) as f:
        for data in pool.map(run,[paths[i:i+16] for i in range(0,len(paths),16)]):
            f.write(data)
    out.with_suffix('.tmp').replace(out)
    print(name,len(paths),flush=True)

if __name__=='__main__':
    exe=Path.cwd()/'Probe.app/Contents/MacOS/Probe'
    for key in ('CAPILAR_REFERENCE_215','PULP_DIAG','CAPILAR_PAUSAS'):
        os.environ.pop(key,None)
    for name in sys.argv[1:]:
        if name.startswith('dev_'):
            root=Path('../r19')
            k=name[4:]
            rows=map(json.loads,(root/'salida'/(k+'.jsonl')).read_text().splitlines())
            files=[root/'build'/k/(r['id']+'.mp4') for r in rows if 't' in r]
        else:
            files=sorted(Path('build',name).glob('*.mp4'))
        process(name,files)
