"""Lectura experimental, solo en el equipo. No transforma un rechazo en una medida clínica."""
from pathlib import Path
import json,sys,subprocess
import torch
from leer60 import checked
from candidato60 import run
from elegido60 import tag,SELECTED
from pixeles61 import observe
from resolver61 import HERE,weights,seal,allow,read_net
from lectura61 import optical,summary,choose

def audit(path):
    if (HERE/'candado.sha256').read_text().strip()!=seal():
        raise ValueError('El código o los pesos difieren del experimento.')
    config=json.loads((HERE/'Politica.json').read_text())
    if config['base60']!=tag() or SELECTED!='60':raise ValueError('Cambió el lector de base.')
    base={}
    result=checked(path,base)
    if 'event' in base:return result+'\nSe conserva la decisión de Capilar 60.'
    e,d=run(path,SELECTED)
    if e or not allow(d['why']):
        return result+'\nLa revisión de imágenes queda bloqueada por el control anterior.'
    data,msg=observe(path)
    if data is None:return result+'\nSecuencias 61 · '+msg+'.'
    arm=config['selected']
    key=arm['family']
    names=weights()
    if key=='pares':names=names[12:]
    elif key=='conjunto':names=names[:12]
    else:
        start=4*['temporal','atencion','optica'].index(key)
        names=names[start:start+4]
    import numpy as np
    g=optical(**{k:np.asarray(data[k])[None] for k in ('x','q','rest','support')})
    if not g['ok'][0]:
        return result+'\nSecuencias 61 · No se pudo verificar la referencia o el cambio de color.'
    pred=summary(read_net(data['x'][None],names,device='cpu'))
    if not choose(pred,g,arm)[0]:
        return result+'\nSecuencias 61 · La evidencia de cruce sigue siendo insuficiente.'
    t=pred['estimate'][0]
    if not 0<t<=data['at']-data['onset']<=10.:raise ValueError('Decisión fuera del tiempo observado.')
    return (result+f"\n\nSolo para estudiar la discrepancia · Candidato 61\n"
            f"Hipótesis de T90 de {t:.2f} s. Retirada detectada en {data['onset']:.2f} s. "
            f"Se observaron {data['at']-data['onset']:.2f} s desde la retirada.\n"
            f"Dispersión entre modelos de {pred['sd'][0]:.2f} s. Sin intervalo clínicamente validado.")

def main(argv):
    if len(argv)>1:raise ValueError('Selecciona una sola película.')
    if not argv:
        name=subprocess.check_output(['osascript','-e','try\nreturn POSIX path of (choose file with prompt "Capilar 61 · Video autorizado de investigación" of type {"public.movie"})\non error number -128\nreturn ""\nend try'],text=True).strip()
        if not name:return
    else:name=argv[0]
    path=Path(name).expanduser().resolve()
    if not path.is_file():raise ValueError('No se encontró la película.')
    torch.set_num_threads(1)
    result='Laboratorio local · No usar para decisiones clínicas.\n\n'+audit(path)
    print(result)
    if not argv:subprocess.run(['osascript','-e','on run args\ndisplay dialog (item 1 of args) with title "Capilar 61" buttons {"Cerrar"} default button "Cerrar"\nend run','--',result],check=True)
if __name__=='__main__':
    try:main(sys.argv[1:])
    except (ValueError,RuntimeError,FileNotFoundError,subprocess.CalledProcessError) as e:
        sys.exit('Sin lectura. '+str(e))
