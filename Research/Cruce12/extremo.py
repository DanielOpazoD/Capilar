"""Descomposición descriptiva del error. El motor no usa la referencia ni los fotogramas clave."""
from concurrent.futures import ThreadPoolExecutor
import json
import math
from pathlib import Path
from statistics import mean, correlation, StatisticsError
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Cruce12.evaluar import VARIANTS,require,load,incorrect


def phase(path,time):
    frames=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-skip_frame','nokey','-show_entries','frame=best_effort_timestamp_time','-of','json',path],
        text=True)
    times=[float(v['best_effort_timestamp_time']) for v in json.loads(frames)['frames']]
    for left,right in zip(times,times[1:]):
        if left<=time<right:
            return (time-left)/(right-left)
    # No estimar la longitud del último grupo truncado.
    return None


def ranks(values):
    ordered=sorted(values)
    return [ordered.index(x)+(ordered.count(x)-1)/2 for x in values]


def spearman(entries,name):
    valid=[v for v in entries if v.get(name) is not None]
    rho=None
    if len(valid)>=3:
        try:
            rho=correlation(ranks([v['error'] for v in valid]),ranks([v[name] for v in valid]))
        except StatisticsError:
            pass
    return dict(n=len(valid),rho=rho)


def decompose(job):
    lab,v,path=job
    release=float(lab['release'])
    hz=float(lab['fps'])
    origin=math.ceil(release*hz)/hz
    target=release+float(lab['t90'])
    reference=target-origin
    start=v['onset']-origin
    end=v['end']-target
    error=v['seconds']-reference
    require(abs(end-start-error)<1e-7,'Los errores no se suman')
    # Inversa de la pendiente en el 90 % de la curva auxiliar normalizada,
    # en segundos por unidad de fracción. La forma se estima con todo el vídeo.
    inverse=v['fit']/(0.1*math.log(10)*v['power']) if v.get('power',0)>0 and 'fit' in v else None
    return dict(id=v['id'],inicio=start,fin=end,error=error,
        fuera=incorrect((lab,reference,origin,None,v),4),pendiente_inversa=inverse,
        fase_entre_claves=phase(path,target),repetido=v.get('repeated'),
        error_ajuste=v['fit']-reference if 'fit' in v else None)


def analyze(root,name):
    labs=load(root/'build'/(name+'.csv'))
    records=load(root/'entrega'/(name+'.jsonl'))
    require(labs.keys()==records.keys(),'IDs')
    jobs=[(labs[k],r,root/'build'/name/(k+'.mp4')) for k,r in records.items()
          if r.get('point') and labs[k]['registro']=='completo']
    with ThreadPoolExecutor(2) as pool:
        rows=list(pool.map(decompose,jobs))
    errors=[v for v in rows if v['fuera']]
    return dict(cifras=len(rows),fuera=len(errors),tardios=sum(v['error']>0 for v in errors),
                origen_correcto=sum(abs(v['inicio'])<1e-6 for v in errors),
                retraso_fin_medio=mean(v['fin'] for v in errors) if errors else None,
                max_abs_fin=max((abs(v['fin']) for v in errors),default=None),
                correlacion_error={q:spearman(rows,q) for q in ['pendiente_inversa','repetido','fase_entre_claves']},
                casos=errors)


if __name__=='__main__':
    root=Path(sys.argv[1]).resolve()
    require((root/'resultados'/'entrega.json').is_file() or
            (root/'resultados'/'confirmacion.json').is_file(),'Cerrar la evaluación antes de explorar')
    report={q:analyze(root,q) for q in VARIANTS}
    (root/'resultados/extremo.json').write_text(json.dumps(report,sort_keys=True,indent=2,
                                                   ensure_ascii=False,allow_nan=False)+'\n')
    for key,r in report.items():
        print(key,r['cifras'],r['fuera'],r['tardios'],r['origen_correcto'],r['max_abs_fin'])
