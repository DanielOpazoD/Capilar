"""Controles de consistencia de la réplica y del veto de reposo."""
from pathlib import Path
import csv,json
import numpy as np
import torch
from inferir62 import HERE,ROOT,OUT,digest,read_bank,weights,forward,GROUPS,fields,guard
from confirmar62 import arm
from contraste62 import FRESH
from reposo62 import check2,vet,delta
from decision62 import estimate,accept
from banco62 import TEST,SETS
from pixeles61 import observe

def entries(file):
    with (OUT/file).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))

def main():
    torch.set_num_threads(2)
    check2()
    report=json.loads((HERE/'Confirmacion.json').read_text())
    original=entries('Decisiones.csv')
    assert report['hash']==(HERE/'segundo.sha256').read_text().strip()
    c=entries('Controles.csv')
    assert len(c)==600 and len({r['mano'] for r in c})==200
    assert sum(int(r['FP_final']) for r in c)==report['controls']['final']
    assert all(int(r['FP_final'])<=int(r['FP_inicial']) for r in c)
    hands={int(r['mano']) for r in c}
    hashes={r['sha256'] for r in c}
    idx=set()
    for phase,file,n in [('fresh','Confirmacion.csv',1536),('retrospective','Retrospectiva.csv',3264)]:
        data=entries(file)
        assert len(data)==n and len({r['mano'] for r in data})==n//12
        assert hands.isdisjoint(int(r['mano']) for r in data)
        assert hashes.isdisjoint(r['sha256'] for r in data)
        hands.update(int(r['mano']) for r in data)
        hashes.update(r['sha256'] for r in data)
        assert len({r['sha256'] for r in data})==n
        if phase=='retrospective':
            assert [(r['clip'],r['T90_62_inicial']) for r in data]==[(r['clip'],r['T90_62']) for r in original]
        for row in data:
            new=row['T90_62_final']
            assert not new or new==row['T90_62_inicial']
            assert not row['T90_60'] or row['T90_60']==new
            if row['veto_adicional']=='1':
                assert not new and abs(float(row['diferencia_reposo']))>.075
            if new and not row['T90_60']:
                assert abs(float(row['diferencia_reposo']))<=.075
                assert row['veto_adicional']=='0'
                idx.add(row['clip'])
        for group in ['total','lentos']:
            g=report[phase]['all']['revised'][group]
            sel=[r for r in data if group=='total' or float(r['T90_real'] or 0)>=6.]
            assert sum(int(r['FP_62_final']) for r in sel)==g['candidate']['fp']
            assert sum(int(r['acierto_62_final']) for r in sel)==g['candidate']['hit']
            assert sum(bool(r['error_62_final']) for r in sel)==g['candidate']['valid']
            assert sum(int(r['FP_62_final'])>int(r['FP_60']) for r in sel)==g['newfp']
    for name in list(TEST)+list(FRESH):
        rows,z=read_bank(name)
        if name in FRESH:
            assert report['fresh']['hashes'][name]==[digest(ROOT/(name+'.'+e)) for e in ('npz','json')]
            assert all(digest(ROOT/name/'clips'/(r['key']+'.mp4'))==r['sha'] for r in rows)
        good=vet(z)['ok']
        assert not (good&~guard(z)['ok']).any()
        chosen=[(j,i) for j,i in enumerate(z['index']) if rows[i]['key'] in idx]
        for j,i in chosen:
            r=rows[i]
            a,why=observe(ROOT/name/'clips'/(r['key']+'.mp4'))
            assert why=='ok' and np.array_equal(a['x'],z['x'][j])
            assert 0<a['at']-a['onset']<=10.
        if not chosen:continue
        js=[j for j,i in chosen]
        cfg=arm()
        b=estimate(forward(z['x'][js],weights(GROUPS[cfg['family']]),'cpu',batch=8))
        with np.load(ROOT/f'pred-{name}.npz') as f:
            q=estimate(fields(dict(f),cfg['family']))
        assert np.max(abs(b['estimate']-q['estimate'][js]))<.01
        assert accept(b,{k:v[js] for k,v in vet(z).items()},cfg).all()
    print('Comprobados',len(hashes),'MP4 distintos y',len(idx),'adiciones de ambas cohortes en CPU.')
if __name__=='__main__':main()
