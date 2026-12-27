"""Contraste final del filtro de color en familias reservadas para esta prueba."""
import csv
import numpy as np
from campos35 import AXIS,ROOT,read
from decidir35 import load,signals
from evaluar35 import apply
from evaluar34 import change
from laboratorio35 import save,gather,report,join
from tinte35 import policy,reject


def replay(bank):
    rows=apply(gather(bank),load())
    use=[r for r in rows if 'obs' in r]
    keys,digests,x=read(bank)
    if not np.array_equal(keys,[r['key'] for r in use]) or not np.array_equal(digests,[r['digest'] for r in use]):
        raise ValueError('Señales incompatibles')
    light=np.stack([r['obs']['luz'] for r in use])
    mask,score=reject(x,light)
    for r,v,p,l in zip(use,mask,score,signals(join(use))[1],strict=True):
        r['light']=bool(l)
        r['score']=float(p)
        if 'final' in r:
            if r['obs']['luz'][8]!=AXIS[-1]:
                raise ValueError('Falta seguimiento para comparar')
            if not v:
                r['tinte']=r['final']
    return [r for r in rows if not r['rep']]


def compare(rows):
    def metrics(sub):
        return {k:report(sub,k) for k in ('stable','final','tinte')}
    before,after=({r['key'] for r in rows if not r['T'] and k in r} for k in ('final','tinte'))
    lost=[r['key'] for r in rows if r['T'] and 'final' in r and 'tinte' not in r]
    assert after<=before and not [r for r in rows if 'tinte' in r and r.get('final')!=r['tinte']]
    full=metrics(rows)
    ok=(len(after)<len(before) and full['tinte']['coverage']>=full['final']['coverage']-.02
        and full['tinte']['hits']>=full['final']['hits'])
    result=dict(overall=full,slow=metrics([r for r in rows if r['T']>=6.]),
                blocked=sorted(before-after),added=sorted(after-before),lost=lost,
                changes=change(rows,'final','tinte'),meetsTarget=ok)
    # Descriptivo posterior, sin mover el corte. Las puntuaciones bajas
    # indican menos evidencia de tejido en las observaciones con luz.
    lit=[r for r in rows if 'final' in r and r['light']]
    for key,sub in [('controls',[r for r in lit if not r['T']]),
                    ('positives',[r for r in lit if r['T']]),
                    ('correct',[r for r in lit if r['T'] and abs(r['T']-r['final'])<.5])]:
        if sub:
            scores=[r['score'] for r in sub]
            result.setdefault('litScores',{})[key]=dict(n=len(sub),low=min(scores),
                                                        median=float(np.median(scores)),high=max(scores))
    return result


def main():
    rows=replay('luzPrueba')
    later=replay('examen')+replay('reto')+replay('destellos')
    with (ROOT/'color.csv').open('w',encoding='utf-8-sig',newline='') as f:
        c=csv.DictWriter(f,fieldnames=['bank','key','group','kind','T','glove','n','sweep','start',
                                      'onset','reason','veto','stable','final','light','score','tinte','digest'],
                         extrasaction='ignore')
        c.writeheader()
        c.writerows(rows+later)
    out=dict(policy=policy(),validation=compare(rows),descriptive=compare(later))
    save(ROOT/'color.json',out)
    for k in ('validation','descriptive'):
        d=out[k]
        print(k,[(m,a['read'],a['hits'],round(a['mae'],3),a['fp']) for m,a in d['overall'].items()],
              d['meetsTarget'])


if __name__=='__main__':
    main()
