"""Ablación exploratoria en la toma lenta que falló incluso con CRF 1."""
import json
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Curvas14.escenas import plan,render,Escena
from Research.Curvas14.evaluar import load,record,require
from Research.Optica11.recompresion import times


def run(root):
    src=root/'build/prueba/0380.mp4'
    lab=load(root/'build/prueba.csv')['0380']
    task=plan('prueba')[380]
    directory=root/'retirada'
    directory.mkdir(exist_ok=True)
    results=[]
    previous=Path.cwd()
    try:
        os.chdir(directory)
        normal=Escena.prepare
        for index,factor in enumerate([1,0.25,0.50,1.5,2]):
            def prepare(self,*args):
                lag,gain=normal(self,*args)
                return lag*factor,gain
            name='caso'+str(index)
            with patch.object(Escena,'prepare',prepare):
                item=render((name,*task[1:]))
            path=Path('build')/name/'0380.mp4'
            require(times(path)==times(src) and float(lab['release'])==item['release']
                    and float(lab['t90'])==item['t90'],'Cambió el reloj')
            if index==0:
                require(src.read_bytes()==path.read_bytes(),'No se reprodujo el original')
            b=json.loads(subprocess.check_output([os.environ['BENCH'],str(path)],text=True,
                                        env=dict(os.environ,CAPILAR_AUDIT='1')))
            r=record(lab,b) if 'seconds' in b else {}
            results.append(dict(factor=factor,lag=item['lag'],inicio_error=r.get('error_inicio'),
                        primer_color=b['peak']-b['onset'] if r else None,
                        final_error=r.get('error_final_antes'),cruce=b.get('seconds'),
                        cifra=b.get('point',False),fuera=r.get('salida_anterior') if b.get('point') else None,
                        limites=b.get('limits'),motivo=b.get('reason')))
    finally:
        os.chdir(previous)
    (root/'resultados/retirada-0380.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
    return results


if __name__=='__main__':
    for r in run(Path(sys.argv[1]).resolve()):
        print(r['factor'],r['primer_color'],r['inicio_error'],r['final_error'],r['cruce'],r['cifra'],r['fuera'])
