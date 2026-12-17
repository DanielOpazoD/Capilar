"""Auditoría de lectura, comparación y pérdida de información."""
import json
import numpy as np
import torch
from base49 import TEST,ROOT,HERE
from banco45 import load_track
from examen49 import read,sealed
from lector49 import analyze,run,matches
from motor49 import decide,ARMS
from trazas49 import frame
from optica49 import optical
from luz49 import restore
from motor49 import light,weights

def check():
    torch.set_num_threads(1)
    sealed()
    for times in ([],[1.],[0.,1.,1.,9.],[0.,3.,2.,9.],[0.,np.nan,9.],[0.,1.,5.]):
        out,_ = run(np.array(times),None,None,None)
        assert all(v is None for v in out.values())
    assert frame(None) is None
    assert not any(decide(None,None)[0].values())
    rows = [r for name in TEST for r in read(name)]
    extra = physical = no_future = 0
    observed = []
    sample = set()
    common = np.zeros(3,dtype=int)
    for r in rows:
        q = r['predictions']
        e = q['49']['value']
        if q['48T']['ok']:
            assert q['49']['ok']
            a,b = [q[k]['error'] for k in ['48T','49']]
            common[0 if b<a else (1 if b>a else 2)] += 1
        assert q['48T']['fp']==q['49']['fp']
        if not e:
            assert not r['checked']
            continue
        assert e['onset']<e['instant']<=e['at']+1.e-7
        assert abs(e['onset']+e['t90']-e['instant'])<1.e-6
        assert r['checked']==round(e['at']*r['fps'])+1
        assert min(e['onset'],r['start'])+10.+1.e-7>=e['at']
        physical += 1
        folder = ROOT/r['source']
        source = folder/'clips'/(r['key']+'.mp4')
        key = (r['source'],e['branch'])
        if key not in sample:
            a = analyze(source,'49')
            assert a['t90_s'] and abs(a['t90_s']-e['t90'])<1.e-4
            sample.add(key)
        if e['branch']!='óptica 49':
            continue
        extra += 1
        assert e['q10']<=e['q90'] and 0.<e['q10']<10. and e['q90']<=10.
        track = load_track(folder/(r['key']+'.npz'))
        b = frame(track)
        assert b['at']==e['at']
        assert matches(decide(None,track)[0]['49'],e)
        assert frame(dict(track,support=track['support']*0.)) is None
        missing = {k:v for k,v in track.items() if not k.startswith('rest')}
        assert decide(None,missing)[0]['49'] is None
        altered = dict(track,rest=(track['rest']+.0002).clip(0.,1.))
        retest = decide(None,altered)[0]['49']
        assert not retest or matches(retest,e)
        early = {k:v[track['at']<e['at']-1.e-7] if k in ('at','rgb','delta','support','spread') else v
                 for k,v in track.items()}
        assert frame(early) is None
        no_future += 1
        observed.append(b['rgb'])
    # Una imagen de otra mano en el mismo lote no puede mejorar esta señal.
    x = optical(np.stack(observed))
    single = np.concatenate([restore(optical(v[None]),light(),weights('luz')) for v in observed])
    assert np.allclose(restore(x,light(),weights('luz')),single,atol=.0001)
    result = dict(scenarios=len(rows),checked_files=physical,new_branch=extra,checked_prefix=no_future,
           read_full=len(sample),common=dict(improved=int(common[0]),worse=int(common[1]),same=int(common[2])),
           batch_max=float(abs(restore(x,light(),weights('luz'))-single).max()))
    print(result)
    (HERE/'datos/Pruebas49.json').write_text(json.dumps(result,indent=1)+'\n')

if __name__=='__main__':
    check()
