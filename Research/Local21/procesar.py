"""Medir bloques publicados por generate. La salida se compara después del cierre."""
import gzip,json,sys,time,subprocess,os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

def run(paths):
    out=subprocess.check_output([exe,*paths])
    if [json.loads(l)['id'] for l in out.splitlines()]!=[p.stem for p in paths]:
        raise ValueError('Orden incorrecto')
    return out

if __name__=='__main__':
    exe=Path(sys.argv[1]).resolve()
    for k in ['CAPILAR_REFERENCE_215','PULP_DIAG','CAPILAR_PAUSAS']:
        os.environ.pop(k,None)
    for folder in map(Path,sys.argv[2:]):
        out=folder/'salida/original.jsonl.gz'
        out.parent.mkdir(parents=True,exist_ok=True)
        with gzip.open(out.with_suffix('.tmp'),'wb',compresslevel=1) as f, ThreadPoolExecutor(4) as pool:
            for start in range(0,800,100):
                log=folder/'gen.log'
                limit=time.monotonic()+900
                while not (folder/'build/original.csv').exists():
                    s=log.read_text() if log.exists() else ''
                    if 'Traceback' in s or time.monotonic()>limit: raise ValueError('Error al generar')
                    if f'original {start+100}\n' in s:break
                    time.sleep(2)
                paths=[folder/'build/original'/f'{i:04d}.mp4' for i in range(start,start+100)]
                for data in pool.map(run,[paths[i:i+10] for i in range(0,100,10)]): f.write(data)
                print(folder.name,start+100,flush=True)
        out.with_suffix('.tmp').replace(out)
