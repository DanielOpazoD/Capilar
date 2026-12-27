"""Comparación ciega. El motor Swift jamás recibe etiquetas ni semillas."""
from pathlib import Path
import collections
import csv
import json
import math
import statistics as st
import sys

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT/'build/estabilidad'
sys.path.insert(0, str(ROOT/'Research/Palmar'))
import audit

GROUPS = ('banco','sala','campo')
LEVELS = (.5,.63,.8,.9)

def write(path,rows):
    with path.open('w',newline='') as stream:
        output=csv.DictWriter(stream,fieldnames=rows[0],lineterminator='\n')
        output.writeheader()
        output.writerows(rows)

def load(group, folder):
    labels = BASE/('build' if group in ('adversos','grabacion','confirmacion','cortes') else 'origen/build')/(group+'.csv')
    truth = audit.read(labels)
    actual = audit.preds(BASE/folder/(group+'.jsonl'))
    assert len(truth)==len(actual)
    return truth, actual

def reference(row, level=.9):
    # Primer movimiento observable en el cuadro siguiente al inicio continuo.
    step=(1-float(row.get('phase','0')))/float(row['fps'])
    assert level==.9 or 'phase' not in row
    fraction=1 if level==.9 else (-math.log10(1-level))**(1/float(row['power']))
    return float(row['t90'])*fraction-step

def score(x, lo, hi, target):
    assert 0<=lo<x<hi
    return max((x-target)/(x-lo),(target-x)/(hi-x))

def calibrate():
    by_method = {k:{} for k in ('t50','t63','t80','t90','ajuste')}
    for name in GROUPS:
        labels,pred = load(name+'7','cal')
        for r in labels:
            p=pred[r['id']]
            if not int(r['expected']) or 'seconds' not in p or p['rescued']:
                continue
            key=(name,r['seed'])
            scores = [score(x,l,h,reference(r,level)) for (x,l,h,_,_),level in zip(p['crossings'],LEVELS)]
            for level, value in zip(LEVELS,scores):
                by_method['t'+str(round(level*100))].setdefault(key,[]).append(value)
            if 'fit' in p:
                value=score(p['fit'],p['fitRawLo'],p['fitRawHi'],reference(r))
                by_method['ajuste'].setdefault(key,[]).append(value)
    results=[]
    for method,scenes in by_method.items():
        worst=sorted(max(s) for s in scenes.values())
        rank=math.ceil(.90*(len(worst)+1))
        factor=max(1,math.ceil(100*worst[rank-1])/100)
        results.append(dict(metodo=method,escenas=len(scenes),rango=rank,
                            puntuacion=round(worst[rank-1],6),factor=factor))
    write(BASE/'calibracion.csv',results)
    for r in results:
        print(r)

def data(group):
    labels, new = load(group,'despues')
    old = audit.preds(BASE/'antes'/(group+'.jsonl'))
    assert set(new)==set(old)
    # El simulador adverso usa retirada entre cuadros. La auditoría original
    # supone fase cero y se usa solo para las tres familias ordinarias.
    normal=group not in ('adversos','confirmacion','cortes')
    audit_old=audit.score(labels,old) if normal else [None]*len(labels)
    audit_new=audit.score(labels,new) if normal else [None]*len(labels)
    for r,a,b in zip(labels,audit_old,audit_new):
        i=r['id']
        prev,p=old[i],new[i]
        if 'seconds' in prev and 'seconds' in p:
            assert all(prev[k]==p[k] for k in ('onset','peak','seconds','first','coords'))
        if 'seconds' in p:
            assert (p['state']=='estable')==('plateau' in p)
            assert not p['point'] or p['state']=='estable'
            assert p['lo']<=p['seconds']<=p['hi']
            assert all(x[3]<=x[0]<=x[4] for x in p['crossings'])
            assert abs(p['crossings'][3][0]-p['seconds'])<1e-6
            if 'fit' in p: assert p['fitLo']<=p['fit']<=p['fitHi']
        yield dict(r=r, group=group, key=(group,r['seed']), p=p, old=prev,
                   target=reference(r) if int(r['expected']) else None,
                   good=b['completo'] if b else None, previous=a['completo'] if a else None)

def mae(rows, key, field='p'):
    if not rows: return ''
    return round(st.mean(abs(z[field][key]-z['target']) for z in rows),5)

def coverage(rows, fit=False):
    lo,hi=('fitLo','fitHi') if fit else ('lo','hi')
    clips=0
    by_scene={}
    for z in rows:
        p=z['p']
        ok=p[lo]<=z['target']<=p[hi]
        by_scene.setdefault(z['key'],[]).append(ok)
        clips+=int(ok)
    return clips,len(by_scene),sum(all(v) for v in by_scene.values())

def summarize(label, rows):
    eligible=[z for z in rows if z['target'] is not None]
    controls=[z for z in rows if z['target'] is None]
    orig=[z for z in eligible if 'seconds' in z['old']]
    accepted=[z for z in eligible if 'seconds' in z['p']]
    paired=[z for z in accepted if 'fit' in z['p']]
    point=[z for z in accepted if z['p']['point']]
    fp=[z for z in controls if 'seconds' in z['p']]
    ca,na,sa=coverage(accepted)
    cf,nf,sf=coverage(paired,True)
    def count(key, items):
        return sum(z[key] for z in items) if items and items[0][key]!=None else ''
    def misses(items, method):
        return sum(abs(z['p'][method]-z['target'])>0.500001 for z in items)
    return dict(grupo=label,maniobras=len(eligible),controles=len(controls),
        antes=len(orig),ahora=len(accepted),ganadas=sum('seconds' not in z['old'] for z in accepted),
        perdidas=sum('seconds' not in z['p'] for z in orig),mesetas=sum(z['p']['state']=='estable' for z in accepted),
        puntuales=len(point),intervalos=len(accepted)-len(point),
        fp_antes=sum('seconds'in z['old'] for z in controls),fp_ahora=len(fp),
        fp_nuevos=sum('seconds' not in z['old'] for z in fp),
        fp_puntuales=sum(z['p']['point'] for z in fp),
        completos_antes=count('previous',orig),completos_ahora=count('good',accepted),
        mae_antes_s=mae(orig,'seconds','old'),mae_cruce_s=mae(accepted,'seconds'),
        mae_puntual_s=mae(point,'seconds'),pares=len(paired),cruce_pares_s=mae(paired,'seconds'),
        ajuste_pares_s=mae(paired,'fit'),cruce_mayor_05=misses(paired,'seconds'),
        ajuste_mayor_05=misses(paired,'fit'),cubiertos_cruce=ca,escenas_cruce=na,
        escenas_cubiertas_cruce=sa,cubiertos_ajuste=cf,escenas_ajuste=nf,escenas_cubiertas_ajuste=sf,
        ancho_mediano_cruce_s=round(st.median(z['p']['hi']-z['p']['lo'] for z in accepted),4) if accepted else '',
        ancho_mediano_ajuste_s=round(st.median(z['p']['fitHi']-z['p']['fitLo'] for z in paired),4) if paired else '')

def report():
    rows=[r for g in GROUPS for r in data(g+'8')]
    stress=list(data('adversos'))
    assert len(rows)==1740 and len(stress)==560
    out=[summarize('serie8',rows),summarize('adversos',stress)]
    for g in GROUPS:
        out.append(summarize(g,[r for r in rows if r['group']==g+'8']))
    for k in ('corto','largo'):
        out.append(summarize(k,[r for r in stress if r['r']['serie']==k]))
    # Solo familias con etiqueta explícita de operador para estos subgrupos.
    for name, f in [('guantes',lambda r:r.get('operator') not in (None,'sin_guante')),
                    ('sin_guante',lambda r:r.get('operator')=='sin_guante'),
                    ('varios',lambda r:r['scene'] in ('tres_dedos','dedo_derecha','vecino','vecino_azul','doble_campo'))]:
        out.append(summarize(name,[r for r in rows if f(r['r'])]))
    write(BASE/'comparacion.csv',out)
    for row in out:
        print(*[row[k] for k in ('grupo','maniobras','antes','ahora','puntuales','fp_antes','fp_ahora','fp_nuevos','pares','cruce_pares_s','ajuste_pares_s')])
    pairs=collections.defaultdict(dict)
    for z in stress:
        if z['target'] is None: continue
        r=z['r']
        pairs[(r['pair'],r['operator'])][r['serie']]=z['p']
    assert len(pairs)==120
    both=[(p['corto'],p['largo']) for p in pairs.values() if all('seconds' in v for v in p.values())]
    items=[dict(pares=len(pairs),ambos=len(both),
                largo_dentro_corto=sum(s['lo']<=l['seconds']<=s['hi'] for s,l in both),
                cortos_puntuales=sum(p['corto'].get('point',False) for p in pairs.values()),
                cortos_con_meseta=sum(p['corto'].get('state')=='estable' for p in pairs.values()))]
    print(items[0])
    write(BASE/'pares.csv',items)
def confirm():
    items=list(data('confirmacion'))
    assert len(items)==560
    out=[summarize('confirmacion',items)]
    matches=collections.defaultdict(dict)
    for z in items:
        r=z['r']
        if r['serie']!='control':
            matches[(r['pair'],r['operator'])][r['serie']]=z['p']
    assert len(matches)==200 and all(len(p)==2 for p in matches.values())
    both=[(p['corto'],p['largo']) for p in matches.values() if all('seconds' in v for v in p.values())]
    paired=[dict(pares=len(matches),ambos=len(both),
                 largo_dentro_corto=sum(s['lo']<=l['seconds']<=s['hi'] for s,l in both),
                 cortos_puntuales=sum(p['corto'].get('point',False) for p in matches.values()),
                 cortos_con_meseta=sum(p['corto'].get('state')=='estable' for p in matches.values()))]
    write(BASE/'pares_confirmacion.csv',paired)
    for tag in ('corto','largo'):
        selected=[z for z in items if z['r']['serie']==tag]
        out.append(summarize(tag,selected))
        for sign in ('1','-1'):
            out.append(summarize(tag+'_'+sign,[z for z in selected if z['r']['deriva']==sign]))
    write(BASE/'confirmacion.csv',out)
    print(paired[0])
    for row in out:
        print(*[row[k] for k in ('grupo','maniobras','antes','ahora','mesetas','puntuales','fp_antes','fp_ahora','fp_nuevos','pares','cruce_pares_s','ajuste_pares_s')])

def truncated():
    rows=list(data('cortes'))
    assert len(rows)==200
    result=summarize('cortes',rows)
    write(BASE/'cortes.csv',[result])
    print(result)

def check():
    rows=[]
    for name in ('comparacion','grabacion','confirmacion','cortes'):
        rows.extend(audit.read(BASE/(name+'.csv')))
    assert all(int(r['fp_nuevos'])==0 and int(r['fp_ahora'])<=int(r['fp_antes']) for r in rows)
    assert all(int(r['perdidas'])==0 for r in rows)
    assert all(int(r['puntuales'])+int(r['intervalos'])==int(r['ahora']) for r in rows)
    details=[]
    for group in [g+'8' for g in GROUPS]+['adversos','grabacion','confirmacion','cortes']:
        for z in data(group):
            p=z['p']
            if z['target'] is not None or 'seconds' not in p:continue
            details.append(dict(grupo=z['group'],id=z['r']['id'],escena=z['r']['scene'],
                                previo=int('seconds' in z['old']),estado=p['state'],puntual=int(p['point'])))
    if details:write(BASE/'controles.csv',details)
    print('Sin controles positivos adicionales ni lecturas originales perdidas.')

def protocol():
    items=list(data('grabacion'))
    assert len(items)==220
    rows=[summarize(k,[r for r in items if r['r']['serie']==k]) for k in ('breve','guia','controles')]
    for r in rows:
        print(*[r[k] for k in ('grupo','maniobras','antes','ahora','mesetas','puntuales','fp_antes','fp_ahora','fp_nuevos','pares','cruce_pares_s','ajuste_pares_s')])
    write(BASE/'grabacion.csv',rows)

if __name__=='__main__':
    {'calibrar':calibrate,'evaluar':report,'grabacion':protocol,'confirmar':confirm,'cortes':truncated,'comprobar':check}[sys.argv[1]]()
