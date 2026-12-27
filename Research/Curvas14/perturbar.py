"""Falsación de propuestas de alta mediante copias del mismo flujo de vídeo."""
from pathlib import Path
import json
import os
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Curvas14.evaluar import load,require
from Research.Optica11.recompresion import times


def simulate(root,series):
    src=root/'build'/series
    out=root/'perturbacion'/series
    out.mkdir(exist_ok=True,parents=True)
    labels=load(root/'build'/(series+'.csv'))
    candidate=load(root/'test'/(series+'.jsonl'))
    rows=[]
    for k,r in candidate.items():
        if r.get('curveStatus')!='apoyo_experimental':
            continue
        lab=labels[k]
        if lab['registro']!='completo':
            continue
        source=src/(k+'.mp4')
        ts=list(map(float,times(source)))
        truth=float(lab['t90'])
        release=float(lab['release'])
        for name,factor in [('corte',1),('escala',1.3),('compresion',1),('rapida',.7),('doble',2)]:
            path=out/(name+'-'+k+'.mp4')
            start=['-itsscale',str(factor)] if factor!=1 else []
            end=[]
            # Cortar antes de un cuadro clave. Con cuadros B, limitar por
            # tiempo de decodificación puede dejar huecos de presentación.
            if name=='corte' or (name=='doble' and ts[-1]*factor>=39):
                limit=release+.8*truth if name=='corte' else 39.9
                meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
                    '-show_entries','frame=key_frame','-of','json',source],text=True))
                keys=[i for i,r in enumerate(meta['frames']) if r['key_frame'] and ts[i]*factor<limit]
                require(keys and keys[-1]>0,'Sin grupo de cuadros completo')
                end=['-frames:v',str(keys[-1])]
            encoder=(['-c:v','libx264','-crf','26','-threads','1','-fps_mode','passthrough']
                     if name=='compresion' else ['-c:v','copy'])
            subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y',*start,'-i',str(source),
                            *end,*encoder,'-an','-video_track_timescale','90000',str(path)],check=True)
            t=list(map(float,times(path)))
            require(len(t)>0 and len(t)<=len(ts) and
                    max(abs(a-b*factor) for a,b in zip(t,ts))<.002,'Reloj inesperado '+name+' '+k)
            if name=='corte':
                require(release<t[-1]<release+truth,'El vídeo no quedó cortado antes del T90')
            else:
                if name=='doble' and end:
                    require(35<t[-1]<40 and t[-1]>(release+truth)*factor,'Recorte tras el cruce')
                else:
                    require(len(ts)==len(t),'Cuadros perdidos')
            raw=subprocess.check_output([os.environ['BENCH'],str(path)],
                        env=dict(os.environ,CAPILAR_AUDIT='1'),text=True)
            v=json.loads(raw)
            target=(release+truth)*factor-next(x for x in t if x>=release*factor)
            point=v.get('point',False) or v.get('curveStatus')=='apoyo_experimental'
            c=v.get('seconds')
            deviation=None if c is None or name=='corte' else c-r['seconds']*factor
            accurate=(None if not point or name=='corte' else
                      max(abs(round(c,2)-target),abs(c-target))<=max(.15,.05*target))
            rows.append(dict(id=k,copia=name,factor=factor,ultimo_cuadro=t[-1],original=r['seconds'],lectura=c is not None,
                    propuesta=v.get('curveStatus')=='apoyo_experimental',puntual_previa=v.get('point',False),
                    cruce_interno=c,referencia=target,desviacion_de_escala=deviation,
                    cifra_en_margen=accurate,limites=v.get('limits'),motivo=v.get('reason')))
    return rows


if __name__=='__main__':
    root=Path(sys.argv[1])
    for name in sys.argv[2:]:
        rows=simulate(root,name)
        (root/'resultados'/('perturbacion-'+name+'.json')).write_text(json.dumps(
            rows,sort_keys=True,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
        print(name,[(r['id'],r['copia'],r['propuesta'],r['puntual_previa'],r['cifra_en_margen'])
              for r in rows])
