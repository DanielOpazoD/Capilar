"""Evaluación ciega. Cada proceso recibe únicamente rutas de vídeo."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

def process(files):
    output = subprocess.check_output([exe, *files], text=True)
    if [json.loads(line)['id'] for line in output.splitlines()] != [p.stem for p in files]:
        raise ValueError('Salida incompleta o desordenada')
    return output

if __name__ == '__main__':
    exe, dest, *names = sys.argv[1:]
    for key in ['CAPILAR_AUDIT', 'CAPILAR_TIMING', 'CAPILAR_REFERENCE_215', 'PULP_DIAG', 'CAPILAR_PAUSAS']:
        os.environ.pop(key, None)
    Path(dest).mkdir(exist_ok=True)
    for name in names:
        files = sorted(Path('build', name).glob('*.mp4'))
        if len(files) != (800 if name == 'general' else 400):
            raise ValueError(name)
        out = Path(dest, name + '.jsonl')
        with ThreadPoolExecutor(int(os.getenv('THREADS','6'))) as pool, out.with_suffix('.tmp').open('w') as f:
            for block in pool.map(process, [files[i:i+20] for i in range(0,len(files),20)]):
                f.write(block)
                f.flush()
        out.with_suffix('.tmp').replace(out)
        print(name, len(files), flush=True)
