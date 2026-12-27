"""Sensibilidad descriptiva a una segunda codificación. Análisis posterior a la evaluación."""
from concurrent.futures import ThreadPoolExecutor
import csv
import json
import math
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Identidad.evaluar import PRESERVED,require

# Selección deliberada a partir de la evaluación fallida, antes de la réplica.
GROUPS={'altas':['0096','0394','0484','0949','0983','1198'],
        'errores':['0513','0842','1070','1162'],'luces':['0273','0887'],
        'intervalo':['0948']}


def times(path):
    frames=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','frame=best_effort_timestamp_time','-of','json',path],text=True)
    return [r['best_effort_timestamp_time'] for r in json.loads(frames)['frames']]


def recode(task):
    name,k,crf=task
    source=Path('build',name,k+'.mp4')
    dest=Path('build',name+'-crf'+str(crf),k+'.mp4')
    subprocess.run(['ffmpeg','-nostdin','-v','error','-i',source,'-an','-c:v','libx264',
        '-threads','1','-preset','medium','-pix_fmt','yuv420p','-crf',str(crf),
        '-fps_mode','passthrough','-y',dest],check=True)
    original=times(source)
    require(len(original)>0 and original==times(dest),'Cambió el reloj de '+k)
    return str(dest)


def process(task):
    version,path=task
    binary=Path('src',version,'build/Pulp.app/Contents/MacOS/Pulp')
    raw=subprocess.check_output([binary,path],env=dict(os.environ,CAPILAR_AUDIT='1'),text=True)
    row=json.loads(raw)
    require(row['id']==Path(path).stem,'Identificador distinto')
    return row


def reduce_result(row,lab):
    if 'seconds' not in row:
        return dict(salida='rechazo',motivo=row['reason'])
    result=dict(salida='cifra' if row['point'] else 'intervalo',
                aviso=row.get('glareVotes',0)>=3,limites=row['limits'])
    if row['point'] and lab['t90']:
        fps,z=float(lab['fps']),float(lab['release'])
        reference=float(lab['t90'])-(math.ceil(z*fps)/fps-z)
        result['error_s']=float(format(row['seconds'],'.2f'))-reference
        result['en_margen']=abs(result['error_s'])<=max(.15,.05*reference)
    return result


def main():
    os.chdir(Path(sys.argv[1]).resolve())
    name='replica' if '--replica' in sys.argv else 'prueba'
    groups=GROUPS
    if name=='replica':
        scores=json.loads(Path('resultados/cierre-replica.json').read_text())['cierre']
        groups={'altas':[r['id'] for r in scores['altas']]}
    ids=[k for group in groups.values() for k in group]
    with Path('build',name+'.csv').open() as f:
        labels={r['id']:r for r in csv.DictReader(f)}
    for crf in [18,26]:
        Path('build',name+'-crf'+str(crf)).mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        paths=list(pool.map(recode,[(name,k,crf) for crf in [18,26] for k in ids]))
        data=list(pool.map(process,[(v,p) for p in paths for v in ('antes','cierre')]))
    reports=[]
    for path,a,b in zip(paths,data[::2],data[1::2]):
        k=a['id']
        if 'seconds' in b:
            require(all(a.get(q)==b.get(q) for q in PRESERVED),'Medición alterada '+k)
        reports.append(dict(id=k,grupo=next(k1 for k1,v in groups.items() if k in v),
                       calidad=Path(path).parent.name.split('-')[-1],antes=reduce_result(a,labels[k]),
                       cierre=reduce_result(b,labels[k])))
    Path('resultados').mkdir(exist_ok=True)
    dest='recompresion-replica' if name=='replica' else 'recompresion'
    Path('resultados',dest+'.json').write_text(json.dumps(reports,ensure_ascii=False,
        sort_keys=True,indent=2,allow_nan=False)+'\n')
    print('Comprobadas',len(reports),'copias con el mismo reloj del vídeo original.')


if __name__=='__main__':
    main()
