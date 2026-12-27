"""Dos pares sintéticos para contrastar una cifra estable con la verdad del simulador."""
import json
from pathlib import Path
import shutil
from referencia36 import cut
from publicar39 import DIR,WORK,individual
from analizarC39 import read
import torch


def run(out):
    torch.set_num_threads(1)
    examples = individual(WORK/'ultima.csv','39C')
    rows = json.loads((WORK/'cierresC.json').read_text())
    measured = next(v for v in examples if None not in v['views']['f20'][1:])
    matched = next(r for r in rows if str(r['group'])==measured['id'] and r['T']==measured['t'])
    premature = next(r for r in rows if r['T'] and r['value'] and r['start']+r['T']>r['value']['at'])
    out.mkdir(exist_ok=True,parents=True)
    def time(x):
        return f'{x:.3f}'.replace('.',',')+' s'
    lines = ['# Prueba local del lector 39C','',
             'Ambas parejas proceden del simulador. El archivo corto termina en el cuadro de confirmación. El largo conserva la secuencia completa. Abre ambos con [Capilar 39C](../Capilar39C.command). El corte usa copia directa sin recodificar.','','La primera pareja corresponde a la primera mano en la que ambos lectores dieron una cifra a los 20 s de la retirada. La segunda muestra la primera confirmación prematura del examen C.','','| Ejemplo | T90 simulado | Cifra corta | Cifra larga | Confirmación desde la retirada |','|---|---:|---:|---:|---:|']
    for label,r in [('01',matched),('02',premature)]:
        source = WORK/r['bank']
        specs = json.loads((source/(str(r['group'])+'.json')).read_text())
        fps = next(v['fps'] for v in specs if v['key']==r['key'])
        short,full = out/(label+'-corto.mp4'),out/(label+'-completo.mp4')
        shutil.copyfile(source/'clips'/(r['key']+'.mp4'),full)
        event = r['value']
        cut(full,short,round(event['at']*fps)+1)
        a,b = read(short),read(full)
        assert a==b and a['t90_s']==event['t90']
        lines.append(f"| {label} | {time(r['T'])} | [{time(a['t90_s'])}]({short.name}) | [{time(b['t90_s'])}]({full.name}) | {time(event['at']-r['start'])} |")
    lines += ['','La estabilidad permite repetir una cifra. El segundo ejemplo muestra que puede repetirse también un error importante. Estos videos no representan pacientes ni validación clínica.']
    (out/'README.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    run(DIR.parents[2]/'outputs/Capilar-39/Ejemplos')
