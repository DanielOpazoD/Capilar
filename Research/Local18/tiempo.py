"""Comparación secuencial. Ejecutar sin otros ensayos o compilaciones."""
import json
import os
import re
from pathlib import Path
from statistics import median
from subprocess import run

REPO = Path(__file__).resolve().parents[2]
FIX = REPO/'iPhone/Fixtures'
GROUPS = {
    'habitual': [FIX/'Ejemplo.mp4', REPO/'Resources/Pulpejo.mp4', FIX/'Destello.mp4'],
    'largo': [FIX/'Lento.mp4', Path('bordes/cuadros901.mp4'), Path('bordes/rotado.mp4')],
    'audio_extendido': [Path('bordes/audio.mp4'), Path('bordes/audio1.mp4')],
    'otros': [Path(f'bordes/{k}.mp4') for k in ['desfase','negro','variable','120fps','240fps','cuadros900','rafaga']]
}

def bench(binary, files):
    env = dict(os.environ, CAPILAR_TIMING='1')
    for key in ['CAPILAR_AUDIT','CAPILAR_REFERENCE_215','PULP_DIAG','CAPILAR_PAUSAS']:
        env.pop(key,None)
    r = run(['/usr/bin/time','-l',binary,FIX/'Ejemplo.mp4',*files],
            env=env,text=True,capture_output=True,check=True)
    peak = int(re.search(r'(\d+)\s+peak memory footprint',r.stderr).group(1))
    rows = list(map(json.loads,r.stdout.splitlines()))[1:]
    if [x['id'] for x in rows]!=[p.stem for p in files]:
        raise ValueError('Faltan análisis')
    times = {x['id']:x.pop('ms') for x in rows}
    return rows, {'ms':times,'mib':peak/(1024**2)}

def main():
    binaries = ['base18','seguro18']
    files = sum(GROUPS.values(),[])
    seen = {}
    runs = {b:[] for b in binaries}
    for i in range(6):
        for b in binaries[::1 if i%2==0 else -1]:
            rows,metrics = bench(Path(b+'.app/Contents/MacOS/Bench'),files)
            for row in rows:
                if seen.setdefault(row['id'],row)!=row:
                    raise ValueError('Cambio en '+row['id'])
            runs[b].append(metrics)
    def timing(rs,group):
        return median(sum(r['ms'][p.stem] for p in group)/len(group) for r in rs)
    summary = {}
    for b,rs in runs.items():
        summary[b] = {k:timing(rs,g) for k,g in dict(GROUPS,total=files).items()}
        summary[b]['pico_mib'] = max(r['mib'] for r in rs)
        summary[b]['por_video'] = {p.stem:timing(rs,[p]) for p in files}
    print(json.dumps(dict(resumen=summary, rondas=runs),indent=2))

if __name__=='__main__':
    main()
