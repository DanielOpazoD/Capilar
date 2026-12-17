"""Laboratorio macOS. La decisión del lector de referencia y la hipótesis se muestran separadas."""
from pathlib import Path
import sys,subprocess,json
import numpy as np
import torch
from leer60 import checked
from candidato60 import run
from elegido60 import tag,SELECTED
from pixeles61 import observe
from inferir62 import HERE,old,weights,forward,GROUPS
from reposo62 import check2 as check,vet as guard
from decision62 import accept,estimate

def audit(path):
    check()
    config=json.loads((HERE/'Politica.json').read_text())
    if config['base60']!=tag() or SELECTED!='60':raise ValueError('Cambió el lector de referencia.')
    base={}
    result=checked(path,base)
    if 'event' in base:return result+'\nSe conserva la decisión de Capilar 60.'
    e,d=run(path,SELECTED)
    if e or not old.allow(d['why']):
        return result+'\nLa revisión de 62 quedó bloqueada por el control anterior.'
    obs,msg=observe(path)
    if obs is None:return result+'\nCapilar 62 · '+msg+'.'
    z={k:np.asarray(obs[k])[None] for k in ('x','q','rest','support')}
    g=guard(z)
    if not g['ok'][0]:
        return result+'\nCapilar 62 · No se pudo corroborar el cambio de color con la falange y el reposo.'
    policy=config['selected']
    raw=forward(z['x'],weights(GROUPS[policy['family']]))
    pred=estimate(raw)
    if not accept(pred,g,policy)[0]:
        return result+'\nCapilar 62 · No se puede confirmar el cruce del 90 %.'
    t=pred['estimate'][0]
    if not 0<t<=obs['at']-obs['onset']<=10.:raise ValueError('Fuera del tiempo observado.')
    return (result+'\n\nCapilar 62 · Hipótesis experimental con comprobación de reposo.\n'
            f"T90 de {t:.2f} s. Retirada detectada en {obs['onset']:.2f} s del video. "
            f"Se observaron {obs['at']-obs['onset']:.2f} s desde la retirada.\n"
            f"Dispersión entre modelos de {pred['sd'][0]:.2f} s. Sin intervalo clínicamente validado.")
def main(argv):
    if len(argv)>1:raise ValueError('Selecciona una sola película.')
    if not argv:
        name=subprocess.check_output(['osascript','-e','try\nreturn POSIX path of (choose file with prompt "Capilar 62 · Video autorizado de investigación" of type {"public.movie"})\non error number -128\nreturn ""\nend try'],text=True).strip()
        if not name:return
    else:name=argv[0]
    path=Path(name).expanduser().resolve()
    if not path.is_file():raise ValueError('No se encontró la película.')
    torch.set_num_threads(1)
    result='Laboratorio local · No usar para decisiones clínicas.\n\n'+audit(path)
    print(result)
    if not argv:subprocess.run(['osascript','-e','on run args\ndisplay dialog (item 1 of args) with title "Capilar 62" buttons {"Cerrar"} default button "Cerrar"\nend run','--',result],check=True)
if __name__=='__main__':
    try:main(sys.argv[1:])
    except (ValueError,RuntimeError,FileNotFoundError,subprocess.CalledProcessError) as e:
        sys.exit('Sin lectura. '+str(e))
