"""Auditar los tres motores sobre los mismos vídeos. Solo aquí se leen etiquetas."""
import argparse
from collections import Counter
import csv
import json
import random
from pathlib import Path
import statistics as st

ROOT = Path(__file__).resolve().parents[2]
DEFAULT = ROOT/'build/motores'
OLD = ROOT/'build/estabilidad'
DEVELOPMENT = ('banco8','sala8','campo8','adversos','grabacion','confirmacion','cortes')
ENGINES = {'cruce':'seconds','meseta_fija':'anchor','asintota_libre':'fit'}
NEW_FIELDS = {'context','engine','comparison','following','needed','controlRange','disagreement',
              'anchor','anchorLo','anchorHi','anchorSamples'}

def predictions(file):
    with file.open() as f:
        rows = list(map(json.loads,f))
    keyed = {p['id']:p for p in rows}
    assert len(rows) == len(keyed)
    return keyed

def merge(group,base,old=OLD):
    new = group in ('banco9','contextos')
    if new:
        source=base/'build'
    elif group.endswith('8'):
        source=old/'origen/build'
    else:
        source=old/'build'
    with (source/(group+'.csv')).open() as f:
        labels=list(csv.DictReader(f))
    before=predictions((base/'antes' if new else old/'despues')/(group+'.jsonl'))
    after=predictions((base/('actual' if new else 'regresion'))/(group+'.jsonl'))
    assert set(before)==set(after)=={r['id'] for r in labels} and len(labels)==len(after)
    for label in labels:
        key=label['id']
        a,b=before[key],after[key]
        # Ningún campo anterior puede haber cambiado, ni siquiera el motivo de rechazo.
        assert {k:v for k,v in b.items() if k not in NEW_FIELDS}==a,(group,key)
        if 'seconds' in a:
            assert b['engine'] in (*ENGINES,'sin_seleccion')
            assert ('comparison' in b)==(b['engine']!='sin_seleccion')
            if 'comparison' in b:
                assert abs(b['comparison']-b[ENGINES[b['engine']]])<1e-6
                assert b['comparison']<=b['following'] and not b['rescued']
            if 'anchor' in b:
                assert b['anchorLo']<=b['anchor']<=b['anchorHi'] and b['anchorSamples']>=48
        else:
            assert 'engine' not in b and 'comparison' not in b
        target=None
        if int(label['expected']):
            target=float(label['t90'])-(1-float(label.get('phase',0)))/float(label['fps'])
        yield label,b,target

def mae(rows,key):
    if not rows:return ''
    return round(st.mean(abs(p[key]-t) for _,p,t in rows),5)

def summarize(name,rows):
    positive=[r for r in rows if r[2] is not None]
    controls=[r for r in rows if r[2] is None]
    measurable=[r for r in positive if 'seconds'in r[1]]
    chosen=[r for r in measurable if 'comparison'in r[1]]
    paired=[r for r in chosen if 'fit'in r[1]]
    triple=[r for r in paired if 'anchor'in r[1]]
    engines=Counter(p['engine'] for _,p,t in chosen)
    def count(field,items):return sum(field in r[1] for r in items)
    def large(items,k):return sum(abs(p[k]-t)>.500001 for _,p,t in items)
    def series(items):
        # Los cinco operadores pueden compartir escena. Dar el mismo peso a cada semilla.
        by_seed={}
        for label,p,t in items:
            by_seed.setdefault(label['seed'],[]).append(abs(p['comparison']-t)-abs(p['fit']-t))
        delta=round(st.mean(st.mean(values) for values in by_seed.values()),5) if by_seed else ''
        return len(by_seed),delta
    nscene,diff=series(paired)
    return dict(lote=name,maniobras=len(positive),con_lectura=len(measurable),
                puntuales=sum(p['point'] for _,p,t in measurable),
                controles=len(controls),fp_original=count('seconds',controls),
                fp_actual=count('seconds',controls),fp_con_seleccion=count('comparison',controls),
                selecciones=len(chosen),sin_seleccion=len(measurable)-len(chosen),
                cruce=engines['cruce'],libre=engines['asintota_libre'],fija=engines['meseta_fija'],
                adicionales_sin_libre=len(chosen)-len(paired),
                mae_cruce_seleccion_s=mae(chosen,'seconds'),mae_seleccion_s=mae(chosen,'comparison'),
                errores_seleccion_gt_05=large(chosen,'comparison'),
                pares_libre=len(paired),mae_cruce_pares_s=mae(paired,'seconds'),
                mae_libre_pares_s=mae(paired,'fit'),mae_seleccion_pares_s=mae(paired,'comparison'),
                errores_libre_pares_gt_05=large(paired,'fit'),
                errores_seleccion_pares_gt_05=large(paired,'comparison'),
                escenas_pares=nscene,diferencia_por_escena_s=diff,
                tres_motores=len(triple),mae_cruce_trio_s=mae(triple,'seconds'),
                mae_libre_trio_s=mae(triple,'fit'),mae_fija_trio_s=mae(triple,'anchor'),
                mae_seleccion_trio_s=mae(triple,'comparison'))

def write(path,rows):
    if not rows:
        path.write_text('')
        return
    with path.open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

def by_scene(rows):
    # Ponderación uniforme por escena, sin separar las apariencias del operador.
    rng=random.Random(421817)
    stats=[]
    for method in ('seconds','fit','anchor'):
        groups={}
        for r,p,t in rows:
            if t is None or 'comparison' not in p or method not in p:continue
            error=abs(p['comparison']-t)-abs(p[method]-t)
            groups.setdefault(r['seed'],[]).append(error)
        if not groups:continue
        means=[st.mean(g) for g in groups.values()]
        n=len(means)
        distribution=sorted(sum(rng.choices(means,k=n))/n for _ in range(10000))
        stats.append(dict(referencia=method,clips=sum(map(len,groups.values())),escenas=n,
                          diferencia_s=round(st.mean(means),5),
                          percentil_025_s=round(distribution[249],5),
                          percentil_975_s=round(distribution[9749],5)))
    return stats

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--base',type=Path,default=DEFAULT)
    parser.add_argument('--old',type=Path,default=OLD)
    parser.add_argument('--regresion',action='store_true')
    args=parser.parse_args()
    groups=DEVELOPMENT if args.regresion else ('banco9','contextos')
    name='regresion' if args.regresion else 'evaluacion'
    out=[]; decisions=[];total=[]
    for group in groups:
        rows=list(merge(group,args.base,args.old))
        total.extend(rows)
        out.append(summarize(group,rows))
        counts=Counter((p['context'],p['engine'],int(t is not None)) for _,p,t in rows if 'seconds' in p)
        for (cause,engine,valid),n in sorted(counts.items()):
            decisions.append(dict(lote=group,maniobra=valid,contexto=cause,motor=engine,videos=n))
        if group=='contextos':
            for key in ('registro','luz','familia'):
                for tag in sorted({r[0][key] for r in rows}):
                    sub=[r for r in rows if r[0][key]==tag]
                    out.append(summarize(key+'_'+tag,sub))
    assert len(total)==(3280 if args.regresion else 2080)
    out.insert(0,summarize('total',total))
    if not args.regresion:
        for k,fn in [('guante',lambda l:l['operator']!='sin_guante'),
                     ('sin_guante',lambda l:l['operator']=='sin_guante'),
                     ('varios_dedos',lambda l:l['scene'] in ('tres_dedos','dedo_derecha','doble_campo','vecino'))]:
            out.append(summarize(k,[r for r in total if fn(r[0])]))
    write(args.base/(name+'.csv'),out)
    write(args.base/(name+'_decisiones.csv'),decisions)
    write(args.base/(name+'_escenas.csv'),by_scene(total))
    write(args.base/(name+'_controles.csv'),[
        dict(id=r['id'],semilla=r['seed'],tipo=r['scene'],estado=p['state'],
             contexto=p['context'],motor=p['engine'])
        for r,p,t in total if t is None and 'seconds' in p])
    assert out[0]['fp_con_seleccion']==0
    if not args.regresion:
        cuts=next(r for r in out if r['lote']=='registro_corte')
        assert cuts['selecciones']==0
    for row in out:
        print(*[row[k] for k in ('lote','con_lectura','fp_actual','fp_con_seleccion',
              'selecciones','cruce','libre','fija','adicionales_sin_libre','mae_cruce_pares_s',
              'mae_libre_pares_s','mae_seleccion_pares_s')])

if __name__=='__main__':main()
