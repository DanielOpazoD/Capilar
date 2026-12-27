"""Laboratorio de investigación. Ninguna película se transmite a la nube."""
from pathlib import Path
import sys,subprocess
import torch,numpy as np
from leer60 import checked
from candidato60 import run
from elegido60 import SELECTED
from campo63 import read
from inferir63 import HERE,old,legacy,baseline,predict,paths
from ajustar63 import STAGES
from proteccion63 import check,protect,second_lock
from decision63 import apply63,evidence
import json

def audit(path):
    p=check()
    protection=json.loads((HERE/'Proteccion.json').read_text())
    if not protection['passes'] or protection['lock']!=second_lock():
        raise ValueError('No se pudo verificar la protección de 63.')
    assert SELECTED=='60'
    base={}
    message=checked(path,base)
    if 'event' in base:return message+'\nSe conserva la lectura previa.'
    e,d=run(path,SELECTED)
    if e or not old.allow(d['why']):return message+'\nEl control anterior impide otra lectura.'
    obs,reason=read(path)
    if obs is None:return 'Sin T90 confirmado. '+reason.capitalize()+'.'
    if not 0.<obs['at']-obs['onset']<=10.:return 'Sin T90 confirmado. Fuera del tiempo observado.'
    z={k:np.asarray(obs[k])[None] for k in ('x','rest','q','support','zr','z','qr')}
    z['index']=np.array([0])
    rows=[dict(base=None,why=d['why'],at=obs['at'],onset=obs['onset'])]
    prior,a,b=baseline(rows,z,legacy(z,'cpu'))
    if prior[0]:
        return f"Capilar 62 con consenso · Se conserva la hipótesis de {prior[0]['t90']:.2f} s. Retirada en {obs['onset']:.2f} s."
    raw=[predict(z['z'],paths(stage)) for stage in STAGES]
    q=evidence(z,a,b,raw)
    original=apply63(rows,z,prior,q,p)
    proposed=protect(z,raw[1],q,prior,original)[0]
    if original[0] and not proposed:
        return 'Sin T90 confirmado. El reflejo altera el color durante la recuperación.'
    if not proposed:
        if not q['coverage'][0]:reason='Falta color visible cerca del posible cruce.'
        elif not .8<=q['estimate'][0]<=p['horizon']:reason='El tiempo propuesto queda fuera del rango de rescate evaluado.'
        elif q['confirm'][0]>p['tolerance']:reason='El seguimiento no confirma una vuelta sostenida al color de reposo.'
        else:reason='No se puede fechar la recuperación con suficiente concordancia.'
        return 'Sin T90 confirmado. '+reason
    info=json.loads((HERE/'Resultados.json').read_text())
    if not info['passes']:return 'Sin T90 confirmado. La rama 63 permanece en evaluación.'
    t=proposed['t90']
    return (f"Capilar 63 · Hipótesis experimental de T90 de {t:.2f} s.\n"
        f"Retirada detectada en {obs['onset']:.2f} s del video. El lector usó {obs['at']-obs['onset']:.2f} s posteriores.\n"
        f"El tramo que corrobora el retorno comienza a los {q['stable'][0]:.2f} s desde la retirada.\n"
        f"Diferencia máxima entre estimaciones de {q['spread'][0]:.2f} s. Esa diferencia no equivale a un intervalo de confianza.")

def main(argv):
    if len(argv)>1:raise ValueError('Selecciona un solo video.')
    if argv:name=argv[0]
    else:
        script='try\nreturn POSIX path of (choose file with prompt "Capilar 63 · Video autorizado para investigación" of type {"public.movie"})\non error number -128\nreturn ""\nend try'
        name=subprocess.check_output(['osascript','-e',script],text=True).strip()
        if not name:return
    path=Path(name).expanduser().resolve()
    if not path.is_file():raise ValueError('No se encontró el video.')
    torch.set_num_threads(2)
    text='Laboratorio local · Solo investigación. Sin validación clínica.\n\n'+audit(path)
    print(text)
    if not argv:
        script='on run args\ndisplay dialog (item 1 of args) with title "Capilar 63" buttons {"Cerrar"} default button "Cerrar"\nend run'
        subprocess.run(['osascript','-e',script,'--',text],check=True)
if __name__=='__main__':
    try:main(sys.argv[1:])
    except (OSError,ValueError,RuntimeError,subprocess.CalledProcessError) as e:sys.exit('Sin lectura. '+str(e))
