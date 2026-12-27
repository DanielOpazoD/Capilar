"""Informe reproducible del piloto sin información de cuenta, proyecto o identidades."""
from datetime import datetime
import json
import math
from comparar import BASE, HERE, equivalent
from contraste_gpu import verified

def read(p):
    return json.loads(p.read_text())


def total(model, name):
    scores = [r[name] for r in model['folds']]
    n = sum(v['n'] for v in scores)
    return dict(n=n,hits=sum(v['hits'] for v in scores), fp=sum(v['fp'] for v in scores),
                mae=sum(v['ae'] for v in scores)/n)


def elapsed(start, end):
    # Las marcas se guardaron al enviar la orden y en cuanto las salidas quedaron en disco.
    path=BASE/'vivo'
    return (path/(end+'.ok')).stat().st_mtime-(path/(start+'.ok')).stat().st_mtime


def batch():
    a,b=[read(BASE/('lote-'+d)/'lote.json') for d in ('metal','cuda')]
    if any(a[k]!=b[k] for k in ('models','script','model','bank')):
        raise ValueError('Programas distintos.')
    if a['models']!=1920 or a['device']!='mps' or b['device']!='cuda':
        raise ValueError('Cálculo incorrecto.')
    rows={}
    for d,report in [('metal',a),('cuda',b)]:
        if [v['order'] for v in report['seeds']] != [0,618171]:
            raise ValueError('Orden no comprobado.')
        for v in report['seeds']:
            if [k['test'] for k in v['folds']]!=[4,0,1,2,3]:
                raise ValueError('Replicación incompleta.')
            for r in v['folds']:
                if sorted(r['train']+[r['selection'],r['test']])!=list(range(5)):
                    raise ValueError('Separación por manos incompleta.')
                if len(r['timings'])!=3 or any(m['epochs_s'][-1][0]!=64 for m in r['timings']):
                    raise ValueError('Faltan redes.')
        rows[d]=dict(training_s=sum(z['train_s'] for z in report['seeds']),
                     program_s=report['wall_s'],
                     results=[total(s,'trained') for s in report['seeds']])
    rows['metal']['total_s']=float((BASE/'vivo/lote-mac-total').read_text())
    rows['cuda']['submission_s']=float((BASE/'vivo/lote-done.ok').read_text())
    rows['cuda']['download_s']=float((BASE/'vivo/download-lote.ok').read_text())
    rows['cuda']['total_s']=elapsed('lote-start','download-lote')
    return rows


def aggregate():
    work = BASE/'vivo'
    local, shell, job = [read(work/(n+'-nuevo.json')) for n in ('mac','shell','run')]
    for x in (local,shell,job):
        equivalent(read(HERE/'Mac.json'),x['result'])
    gpu = read(work/'tiempos-gpu.json')
    gpu['first_total_s']=elapsed('gpu-start','retrieved')
    gpu['repeat_total_s']=elapsed('repeat-start','repeat-retrieved')
    cuda, metal = [verified(BASE/d) for d in ('cuda','metal')]
    if total(cuda,'prior') != total(metal,'prior'):
        raise ValueError('Basales diferentes.')
    timing = {}
    for d,v in [('cuda',cuda),('metal',metal)]:
        timing[d] = dict(model=v['device'],version=v['torch'],train_s=v['training_s'],program_s=v['wall_s'],
                         prior=total(v,'prior'),trained=total(v,'trained'),
                         deltas=[r['trained']['hits']-r['prior']['hits'] for r in v['folds']])
    tasks = read(work/'builds2.json')
    builds = []
    for x in tasks:
        if x['status']!='SUCCESS':
            raise ValueError('Revisar compilación.')
        duration = (datetime.fromisoformat(x['finishTime'])-datetime.fromisoformat(x['startTime'])).total_seconds()
        builds.append(dict(seconds=duration,phase=x['tags'][1] if len(x['tags'])>1 else 'cpu'))
    if sorted(b['phase'] for b in builds)!=['basegpu','cpu','entrenar']:
        raise ValueError('Revisar cuántas imágenes se generaron.')
    costs = dict(build_usd=sum(math.ceil(b['seconds']/60)*.006 for b in builds),
                 cpu_usd=5*max(60,math.ceil(job['done_s']))*.000020,
                 gpu_usd=max(60,math.ceil(gpu['gpu-done']))*(.00036522+20*.000018+80*.000002))
    if 'repeat_done_s' in gpu:
        costs['repeat_gpu_usd'] = max(60,math.ceil(gpu['repeat_done_s']))*(.00036522+20*.000018+80*.000002)
    grouped=batch()
    costs['batch_usd']=max(60,math.ceil(grouped['cuda']['submission_s']))*(.00036522+20*.000018+80*.000002)
    costs['list_estimate_usd'] = sum(costs.values())
    costs['note'] = 'Escenario de lista redondeado. Se incluye la espera del cliente. Sin créditos, cuotas gratuitas, almacenamiento, red, impuestos ni conversión. No es un cargo observado.'
    aggregate = dict(inference=dict(mac=local,shell=shell,job=job,scp_s=float((work/'subida.txt').read_text())),
                     training=timing,cloud=gpu,builds=builds,estimate=costs,batch=grouped,
                     second=read(BASE/'lote-cuda'/'replica.json'),adaptation=read(BASE/'lote-cuda'/'ajuste.json'),
                     new=read(BASE/'cuda'/'independiente.json'))
    (HERE/'Comparacion.json').write_text(json.dumps(aggregate,indent=2,allow_nan=False,ensure_ascii=False)+'\n')
    print(json.dumps([timing,costs],indent=2))

if __name__=='__main__':
    aggregate()
