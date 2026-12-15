"""Recrear los errores puntuales cambiando solo el CRF en la codificación inicial."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Curvas14.escenas import plan, render
from Research.Curvas14.evaluar import evaluate,load,require,record
from Research.Optica11.recompresion import times


def run(root,g):
    rows,_=evaluate(root,g)
    tasks=plan(g)
    labels=load(root/'build'/f'{g}.csv')
    data=[]
    directory=root/'codificacion'/g
    directory.mkdir(parents=True,exist_ok=True)
    cwd=Path.cwd()
    try:
        os.chdir(directory)
        for x in rows:
            if not (x['antes'] and x['fuera']): continue
            k=x['id']
            src=root/'build'/g/(k+'.mp4')
            for crf in (None,1,18):
                name='original' if crf is None else 'crf'+str(crf)
                item=tasks[int(k)]
                popen=subprocess.Popen
                used=[]
                def encode(args,*pos,**kwargs):
                    args=list(args)
                    require(args[0]=='ffmpeg' and args.count('-crf')==1,'Codificador')
                    i=args.index('-crf')+1
                    if crf is not None: args[i]=str(crf)
                    used.append(int(args[i]))
                    return popen(args,*pos,**kwargs)
                with patch.object(subprocess,'Popen',encode):
                    render((name,*item[1:]))
                dest=Path('build')/name/(k+'.mp4')
                if crf is None:
                    require(dest.read_bytes()==src.read_bytes(),'No se reprodujo el original')
                require(times(dest)==times(src) and len(used)==1,'Reloj de la toma')
                v=json.loads(subprocess.check_output([os.environ['BENCH'],str(dest)],
                        env=dict(os.environ,CAPILAR_AUDIT='1'),text=True))
                hit='seconds' in v
                r=record(labels[k],v) if hit else None
                data.append(dict(id=k,variante=name,crf=used[0],referencia=x['referencia'],
                    inicio_error=r['error_inicio'] if r else None,final_error=r['error_final_antes'] if r else None,
                    cruce=v.get('seconds'),cifra=v.get('point',False),repetido=v.get('repeated'),
                    fuera=r['salida_anterior'] if r and v['point'] else None,limites=v.get('limits'),
                    motivo=v.get('reason'),sha256=hashlib.sha256(dest.read_bytes()).hexdigest()))
    finally:
        os.chdir(cwd)
    (root/'resultados'/('compresion-'+g+'.json')).write_text(json.dumps(data,ensure_ascii=False,
                                               indent=2,allow_nan=False)+'\n')
    return data


if __name__=='__main__':
    for g in sys.argv[2:]:
        for r in run(Path(sys.argv[1]).resolve(),g):
            print(g,r['id'],r['crf'],r['cifra'],r['fuera'],r['cruce'],r['inicio_error'])
