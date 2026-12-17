"""Resultados pareados, cobertura, errores compartidos y efecto de cada decisión."""
from collections import Counter,defaultdict
from pathlib import Path
import csv,json,sys
import numpy as np
from banco51 import ROOT,HERE,OUT
from evaluar51 import overview,compare,ARMS
from combinaciones51 import grid
from sitio51 import identity,lateral

def read(name):
    r = json.loads((ROOT/f'resultados-{name}.json').read_text())
    if name=='piloto':
        geo = json.loads((ROOT/'sitios-piloto.json').read_text())
        for x in r:
            x['site'] = geo.get(x['key'])
    return r

def selection(rows):
    a = defaultdict(lambda:np.zeros(6))
    for r in rows:
        for j,k in enumerate(('50','51')):
            p = r['predictions'][k]
            if p['ok']:
                a[r['seed']][j*3:j*3+3] += [p['error'],1.,p['hit']]
    z = np.stack(list(a.values()))
    n = len(z)
    d = np.random.default_rng(5115).multinomial(n,np.full(n,1./n),size=5000)@z
    d = d[(d[:,1]>0)&(d[:,4]>0)]
    ci = lambda x:np.percentile(x,[2.5,97.5]).tolist()
    return dict(mae_ci=ci(d[:,3]/d[:,4]-d[:,0]/d[:,1]),accuracy_ci=ci(d[:,5]/d[:,4]-d[:,2]/d[:,1]))

def arm(rows,k):
    sel = [r['predictions'][k] for r in rows]
    ok = [u for u in sel if u['ok']]
    v = [u['error'] for u in ok]
    before = [u for u in ok if u['late']<5.]
    return dict(valid=len(ok),hits=sum(u['hit'] for u in ok),
       later=sum(u['fp'] and not u['early'] for u in sel),early=sum(u['early'] for u in sel),
       mae=float(np.mean(v)) if v else None,large=sum(x>=1. for x in v),
       under5=len(before),hits_under5=sum(u['hit'] for u in before))

def groups(rows):
    out = {}
    for k,fn in [
        ('todos',lambda r:True),('con reflejo',lambda r:r['spec']),('sin reflejo',lambda r:not r['spec']),
        ('con giro',lambda r:r['rotation']),('sin giro',lambda r:not r['rotation']),
        ('guante',lambda r:r['glove']),('mano desnuda',lambda r:not r['glove']),
        ('dos dedos',lambda r:r['n']==2),('tres dedos',lambda r:r['n']==3),
        ('lateral',lambda r:abs(r['shift'])>.01),('centrada',lambda r:abs(r['shift'])<=.01),
        ('cámara automática',lambda r:r['auto']),('cámara fija',lambda r:not r['auto']),
        ('continua',lambda r:r['variant']=='normal'),('con pausa',lambda r:r['variant']=='reanuda'),
        ('detenido 89 %',lambda r:r['variant']=='parcial'),('brillo solo',lambda r:r['variant']=='nulo'),
        ('aún activo',lambda r:r['variant']=='activo')]:
        subset = [r for r in rows if fn(r)]
        out[k] = subset
    for i,j in ((0,3),(3,4),(4,5),(5,6),(6,8),(8,10),(6,10)):
        out[f'{i}–<{j} s'] = [r for r in rows if r['T'] and i<=r['T']<j]
    for w in (108,144,180):
        out[f'{w} px'] = [r for r in rows if r['width']==w]
    return {key:dict(n=len(g),hands=len(set(r['seed'] for r in g)),positive=sum(bool(r['T']) for r in g),
                  **{k:arm(g,k) for k in ARMS}) for key,g in out.items()}

def changes(rows):
    result = Counter()
    missed = Counter()
    for r in rows:
        a,b = [r['predictions'][k] for k in ('50','51')]
        if b['fp']:
            result['heredado' if a['fp'] else 'falso_nuevo'] += 1
        if a['ok'] and b['ok']:
            result[['ambos_fallan','solo_51','solo_50','ambos_aciertan'][int(a['hit'])*2+int(b['hit'])]] += 1
        if not a['value'] and b['ok']:
            result['nuevo_acierto' if b['hit'] else 'nuevo_error'] += 1
        if r['T'] and not b['value']:
            missed[r['why']] += 1
    return dict(reclasificacion=dict(result),rechazos=dict(missed))

def failures(rows):
    report = {}
    for label in ['error','acierto','falso','previos','adicionales']:
        def use(r):
            p = r['predictions']['51']
            return {'error':p['ok'] and not p['hit'],'acierto':p['hit'],'falso':p['fp'],
                 'previos':p['ok'] and r['why']=='ajuste','adicionales':p['ok'] and r['why']=='adicional'}[label]
        items = [r for r in rows if use(r)]
        e = [r['predictions']['51']['error'] for r in items if r['predictions']['51']['ok']]
        site = [r for r in items if r.get('site')]
        report[label] = dict(n=len(items),mae=float(np.mean(e)) if e else None,
             delay=sum(r['variant']=='reanuda' for r in items),glare=sum(r['spec'] for r in items),
             maps=len(site),far=sum(r['site']['optico']['relative']>=.25 for r in site),
             near=sum(r['site']['optico']['relative']<.25 for r in site),
             drift=sum(r['site']['optico']['drift']>=.1 for r in site),
             before=sum(bool(r['T']) and r['predictions']['51']['value']['t90']<r['T'] for r in items))
    return report

def assessment(name,rows):
    main = overview(rows,ARMS)
    pair = compare(rows,'51','50')
    pair2 = compare(rows,'51','anatomico')
    promoted = (pair['gained']>0 and pair['lost']==0 and pair['newfp']==0 and
         main['51']['hits']>main['50']['hits'] and pair['maes'][1]<pair['maes'][0] and
         main['51']['mae']<main['50']['mae'])
    out = dict(n=len(rows),hands=len(set(r['seed'] for r in rows)),summary=main,changes=changes(rows),
             differences=pair,site_comparison=pair2,selection=selection(rows),
             meets=promoted,clocks=dict(correction=grid(rows),late=grid(rows,0,False)))
    if name!='desafio':
        out.update(groups=groups(rows),errors=failures(rows),lateral=lateral(rows))
        strata = {'total':rows,'con giro':[r for r in rows if r['rotation']],
                  'sin giro':[r for r in rows if not r['rotation']],
                  'con reflejo':[r for r in rows if r['spec']],'sin reflejo':[r for r in rows if not r['spec']],
                  'usadas':[r for r in rows if r['why'] in ('ajuste','adicional')]}
        out['identity'] = {k:identity(s) for k,s in strata.items()}
        out['nulo'] = sum(r['variant']=='nulo' and r['clocks'] is not None for r in rows)
    if name=='examen':
        out['checked'] = sum(bool(r['checked']) for r in rows)
    return out

def exports(rows,report):
    with (OUT/'Mediciones.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        fields = ['seed','key','variant','shift','glove','n','rotation','auto','spec','width','crf','start','T','location','why']
        labels = ['mano','video','escenario','presion_lateral','guante','dedos','giro','automatico','reflejo',
                 'ancho','crf','retiro_real_s','t90_real_s','mapa','decision']
        writer.writerow(labels+[f'{a}_{k}' for a in ARMS for k in ['t90','emision','error','acierto','falso','prematuro']]+
             ['error_anatomico_radios','error_optico_radios','deriva_optica_radios','centro_siempre_en_dedo','corte_verificado'])
        for r in rows:
            a = [r[k] for k in fields]
            for k in ARMS:
                p = r['predictions'][k]
                v = p['value']
                a += [v['t90'] if v else None,v['at']-v['onset'] if v else None,p['error'],p['hit'],p['fp'],p['early']]
            geo = r.get('site')
            a += ([geo['anatomia']['relative'],geo['optico']['relative'],geo['optico']['drift'],geo['optico']['center_ok']]
                  if geo else [None]*4)
            writer.writerow(a+[bool(r['checked']) if r['predictions']['51']['value'] else None])
    with (OUT/'Combinaciones.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(['banco','cohorte','combinacion','n','error_medio','sesgo','aciertos','error_al_menos_1s'])
        for name,rep in report.items():
            for period,obj in rep['clocks'].items():
                for combo,v in obj['means'].items():
                    writer.writerow([name,period,combo]+[v[k] for k in ('n','mae','bias','hits','large')])
    with (OUT/'Subgrupos.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(['grupo','lector','manos','tomas','cruces','validas','aciertos','falsos_sin_cruce',
                         'prematuros','error_medio_s','error_al_menos_1s','antes_5s','aciertos_antes_5s'])
        for label,g in report['examen']['groups'].items():
            for k in ARMS:
                writer.writerow([label,k,g['hands'],g['n'],g['positive'],*g[k].values()])

def main(names):
    OUT.mkdir(parents=True,exist_ok=True)
    report = {}
    (HERE/'datos').mkdir(exist_ok=True)
    for name in names:
        rows = read(name)
        report[name] = assessment(name,rows)
        text = json.dumps(report[name],ensure_ascii=False,indent=1,allow_nan=False)+'\n'
        (HERE/'datos'/(name+'.json')).write_text(text)
        print(name,report[name]['meets'],report[name]['changes'])
        if name=='examen':
            exports(rows,report)
    for file in ('variantes-luz','falsacion'):
        d = json.loads((ROOT/(file+'.json')).read_text())
        (HERE/'datos'/(file+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=1,allow_nan=False)+'\n')

if __name__=='__main__':
    main(sys.argv[1:] or ['piloto','desafio','examen'])
