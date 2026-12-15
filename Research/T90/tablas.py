"""Tablas a partir de las salidas del motor. Los rechazos permanecen en los denominadores."""
import csv
import json
from statistics import mean, stdev
from desglose import ROOT, OUT

def read(f):
    with f.open() as stream:
        return list(csv.DictReader(stream))

def write(f, rows):
    with f.open('w',newline='') as stream:
        keys=list(dict.fromkeys(k for r in rows for k in r))
        w=csv.DictWriter(stream,fieldnames=keys,lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def summary(group, rows, count):
    out=dict(grupo=group,maniobras=count,lecturas=len(rows),rechazos=count-len(rows))
    if not rows:
        return out
    out['ajustes_usados']=sum(int(r['usa_ajuste']) for r in rows)
    for key in ('actual','ajuste','acotado'):
        errors=[float(r[key+'_s'])-float(r['ref_s']) for r in rows if r[key+'_s']]
        out[key+'_n']=len(errors)
        if not errors:
            continue
        for name,value in [('sesgo',mean(errors)),('de',stdev(errors) if len(errors)>1 else None),
                           ('mae',mean(map(abs,errors))),('max',max(map(abs,errors)))]:
            out[key+'_'+name+'_s']=round(value,6) if value is not None else ''
        out[key+'_gt05']=sum(abs(e)>.5 for e in errors)
    return out

def main():
    cells=read(OUT/'celdas.csv')
    def sel(r):
        return r['fps']=='30' and r['p']=='1.0' and r['oculto_s']=='0.0' and r['bits']=='float' and r['ruido_pct']=='0'
    reference=[r for r in cells if sel(r)]
    for row in reference:
        row['tiempo_s']=round(float(row['T_s'])+float(row['sesgo_s']),6) if row['sesgo_s'] else ''
    write(OUT/'sin-ruido.csv',reference)
    sums=['total','central','emitidas','pasan_pendiente','errores_gt05','errores_gt05_retirados']
    groups=['todas','corte','033','1s','2s','T','2T']
    totals=[dict(cola=k,**{a:sum(int(r[a]) for r in cells if k=='todas' or k==r['cola']) for a in sums}) for k in groups]
    write(OUT/'pendiente.csv',totals)
    comparison=[]
    for i in [5,6]:
        rows=read(OUT/f'serie{i}-ajuste.csv')
        comparison.append(summary(f'serie{i}',rows,720))
        admitted=[r for r in rows if r['pendiente_abs'] and float(r['pendiente_abs'])<.025]
        comparison.append(summary(f'serie{i}-pendiente',admitted,720))
    lab=read(ROOT/'build/colas.csv')
    values={r['id']:r for r in read(OUT/'seriecolas-ajuste.csv')}
    with (ROOT/'build/post/colas.jsonl').open() as f:
        got={r['id']:r for r in map(json.loads,f)}
    assert len(lab)==len(got)==360
    assert set(values)=={k for k,v in got.items() if 'seconds' in v}
    comparison.append(summary('colas',list(values.values()),len(lab)))
    for name in ['corte','033','1.5T']:
        for duration in ['todas','0.6','1.2','2.5','3.0','5.0','8.0']:
            ids=[r['id'] for r in lab if r['cola']==name and (duration=='todas' or r['t90']==duration)]
            assert len(ids)==(120 if duration=='todas' else 20)
            comparison.append(summary(name+'_'+duration,[values[i] for i in ids if i in values],len(ids)))
    write(OUT/'metodos.csv',comparison)
    for r in comparison:
        if '_' not in r['grupo'] or 'todas' in r['grupo']:
            print(r['grupo'],r['lecturas'],*(r.get(m+'_'+field+'_s') for m in ('actual','ajuste','acotado') for field in ('mae','max')))
    # Pares de la misma maniobra con y sin grabación adicional.
    paired={}
    for r in lab:
        if r['id'] in values:
            paired.setdefault((r['seed'],r['operator']),{})[r['cola']]=values[r['id']]
    pairs=[p for p in paired.values() if 'corte' in p and '1.5T' in p]
    if pairs:
        print('Pares de corte y cola larga',len(pairs))
        print('Efecto medio de prolongar la toma',mean(float(p['1.5T']['actual_s'])-float(p['corte']['actual_s']) for p in pairs))

if __name__=='__main__':
    main()
