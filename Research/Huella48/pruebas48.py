"""Invariantes del lector y consistencia del examen de principio a fin."""
import json
import numpy as np
import torch
from pathlib import Path
from banco45 import load_track
from examen48 import ROOT,read,SETS,sealed
from motor48 import describe,apply,weights,adjusted
from analizar48 import analyze,run
from observar48 import checkpoint
from tejido48 import field
from anatomia48 import summary
from banco48 import HERE
from banco47 import save
from resumen48 import pairs

def check():
    torch.set_num_threads(1)
    sealed()
    assert checkpoint(None) is None and describe(None) is None
    assert run(np.zeros(2),None,None,None)[0] is None
    assert run(np.array([0.,np.nan]),None,None,None)[0] is None
    assert apply(None,None,None,weights())[0] is None
    n = audit = former = 0
    all_points = []
    anatomy = {}
    both = []
    for label in SETS:
        rows = read(label)
        audits = json.loads((ROOT/(label+'-auditado.json')).read_text())
        assert {r['key'] for r in rows if r['predictions']['48']['value']}=={a['key'] for a in audits}
        assert all(a['corte'] and a['futuro'] is not False for a in audits)
        audit += len(audits)
        points = json.loads((ROOT/(label+'-anatomia.json')).read_text())
        assert {p['key'] for p in points}=={r['key'] for r in rows if 'soporte' in r['diagnostico']}
        all_points.extend(points)
        anatomy[label] = summary(points)
        for r in rows:
            p = r['predictions']['48']
            e = p['value']
            if e:
                assert 0<=e['t90']<=e['at']-e['onset']+1.e-7<=10.000001
                assert abs(e['onset']+e['t90']-e['instant'])<1.e-5
                assert e['at']<=r['start']+10.+1.e-6
            if not e or e['branch']!='huella 48':
                continue
            n += 1
            folder = ROOT/r['source']
            z = load_track(folder/(r['key']+'.npz'))
            d = describe(z)
            assert abs(d['at']-e['at'])<1.e-6
            assert apply(None,z,d,weights())[0]==e
            assert field(z,z['m']['at']-.1) is None
            # Sustituir el futuro, retirar el reposo o quitar todo el apoyo.
            changed = dict(z,rgb=z['rgb'].copy())
            changed['rgb'][z['at']>e['at']] = np.nan
            assert apply(None,z,describe(changed),weights())[0]==e
            no = {k:v for k,v in z.items() if not k.startswith('rest')}
            assert apply(None,no,describe(no),weights())[0] is None
            assert describe(dict(z,support=z['support']*0.)) is None
            tiny = {k:v[z['at']<e['at']] if k in ('rgb','at','support','spread','delta') else v for k,v in z.items()}
            assert describe(tiny) is None
            if label not in both:
                demo = analyze(folder/'clips'/(r['key']+'.mp4'))
                assert abs(demo['t90_s']-e['t90'])<1.e-5
                both.append(label)
        if label=='espacio':
            for h in pairs(rows):
                a,b = h['reanuda'],h['detenido']
                assert b['same']>0
                end = a['start']+a['resume']
                for name in ('47','48'):
                    events = [x['predictions'][name]['value'] for x in (a,b)]
                    u,v = [e if e and e['at']<=end+1.e-7 else None for e in events]
                    assert u==v
                    former += int(u is not None)
    anatomy.update(total=summary(all_points),emission=summary([v for v in all_points if v['issued']]),
                   new=summary([v for v in all_points if v['recovered']]))
    anatomy['tests'] = dict(physical=audit,new_checked=n,prefix_pairs=96,early_pairs_both_arms=former,cli=both)
    (HERE/'datos'/'Anatomia48.json').write_text(json.dumps(anatomy,ensure_ascii=False,indent=2)+'\n')
    print(anatomy['tests'],anatomy['total'],anatomy['new'])

if __name__=='__main__':
    check()
