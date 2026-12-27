"""Opción de laboratorio para comprobar una segunda opinión. Mantiene todas las lecturas previas de 62."""
from pathlib import Path
import sys,subprocess
import numpy as np
import torch
import lector62
from combinar62 import agree,check
from confirmar62 import arm
from decision62 import estimate,accept
from reposo62 import vet
from inferir62 import GROUPS,weights,prior,old,LEGACY,forward
from lectura61 import summary

def audit(path):
    check()
    main=lector62.audit(path)
    event,decision=lector62.run(path,lector62.SELECTED)
    if event or not old.allow(decision['why']):return main
    obs,_=lector62.observe(path)
    if obs is None or not 0<obs['at']-obs['onset']<=10.:return main
    z={k:np.asarray(obs[k])[None] for k in ('x','q','rest','support')}
    g=vet(z)
    if not g['ok'][0]:return main
    a=summary(prior(z['x'],'cpu'))
    if a['score'][0]<LEGACY['threshold']:return main
    p=arm()
    b=estimate(forward(z['x'],weights(GROUPS[p['family']])))
    if accept(b,g,p)[0] or not agree(a,b,g)[0]:return main
    t=.5*(a['estimate'][0]+b['estimate'][0])
    if not 0.<t<=obs['at']-obs['onset']:return main
    return (main+'\n\nSolo investigación · Acuerdo complementario de 61 y 62.\n'
            f"Hipótesis de T90 de {t:.2f} s. Diferencia entre los relojes de {abs(a['estimate'][0]-b['estimate'][0]):.2f} s. "
            f"Retirada en {obs['onset']:.2f} s. Se observaron {obs['at']-obs['onset']:.2f} s tras la retirada. "
            'La concordancia entre modelos no es un intervalo de confianza.')
def main(argv):
    if len(argv)>1:raise ValueError('Selecciona una sola película.')
    if not argv:
        name=subprocess.check_output(['osascript','-e','try\nreturn POSIX path of (choose file with prompt "Capilar 62 · Consenso · Video autorizado de investigación" of type {"public.movie"})\non error number -128\nreturn ""\nend try'],text=True).strip()
        if not name:return
    else:name=argv[0]
    path=Path(name).expanduser().resolve()
    if not path.is_file():raise ValueError('No se encontró la película.')
    torch.set_num_threads(1)
    result='Laboratorio local · No usar para decisiones clínicas.\n\n'+audit(path)
    print(result)
    if not argv:subprocess.run(['osascript','-e','on run args\ndisplay dialog (item 1 of args) with title "Capilar 62 · Consenso" buttons {"Cerrar"} default button "Cerrar"\nend run','--',result],check=True)
if __name__=='__main__':
    try:main(sys.argv[1:])
    except (ValueError,RuntimeError,FileNotFoundError,subprocess.CalledProcessError) as e:
        sys.exit('Sin lectura. '+str(e))
