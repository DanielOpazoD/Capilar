"""Auditoría independiente de los avisos y de un destello sin recuperación."""
import json
from pathlib import Path
import sys

from datos import records,require,outside,reference
from evaluar import MAIN,CLOSE,check_model,entry,checked
from confirmacion import NEW
from destellos import challenge


def check(root):
    info=json.loads((root/'confirmacion.json').read_text())
    model=check_model(root)
    extra=list(records(root,'destellos'))
    jobs=challenge()
    require(len(extra)==len(jobs),'Faltan destellos')
    for row,(_,i,a) in zip(extra,jobs):
        l=row['lab']
        require(int(l['seed'])==a.seed and l['id']==f'{i:04d}' and l['registro']==a.kind
                and a.duration==float(l['t90'] or 0),'Desafío distinto')
    parity=checked(root,extra,model)
    selected=info['decision']['vias']
    proposals=[entry(row,model) for row in extra]
    errors=[r for r in proposals if r['via'] and selected[r['via']]['admitida'] and not r['en_margen']]
    require(not errors,'Propuesta incorrecta en la comprobación de luz')
    summaries={}
    for g in (*MAIN,*CLOSE,*NEW,'destellos'):
        batch=list(records(root,g)) if g!='destellos' else extra
        values=[v for v in batch if v['obs'].get('point')]
        alarms=[]
        for v in values:
            l,r=v['lab'],v['obs']
            if r.get('glareVotes',0)<3 or not r.get('learnedLight'):continue
            ok=l['registro']=='completo' and not outside(r['seconds'],reference(l))
            alarms.append(dict(id=l['id'],tipo=l['registro'],acierto=ok))
        controls=[r for r in batch if r['lab']['registro']=='control']
        summaries[g]=dict(cifras=len(values),doble_aviso=alarms,controles=len(controls),
          lecturas_falsas=sum('seconds' in r['obs'] for r in controls),
          cifras_falsas=sum(r['obs'].get('point',False) for r in controls))
    independent=sum([summaries[k]['doble_aviso'] for k in (*NEW,'destellos')],[])
    lost=sum(v['acierto'] for v in independent)
    prevented=len(independent)-lost
    net=info['resultados']['todas']['nuevas']['aciertos']-lost
    result=dict(series=summaries,vectores_swift=parity,propuestas_destellos=sum(bool(r['via']) for r in proposals),
                aciertos_que_se_perderian=lost,errores_que_se_evitarian=prevented,
                activar_abstencion=prevented>=2 and not lost and net>0)
    (root/'luz.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if k!='series'})
    return result


if __name__=='__main__':check(Path(sys.argv[1]))
