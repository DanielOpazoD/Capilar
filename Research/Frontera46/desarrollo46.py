import json
from banco46 import ROOT
from politica46 import policy,original_point
from examenB45 import isolated

def assess():
    cases,net,clock = [json.loads((ROOT/(p+'.json')).read_text()) for p in ('dev','dev_red','dev_clock')]
    out = {k:[] for k in ('45E','46','46B')}
    for h in cases:
        r = h['r']
        nn = {int(i):v+clock.get(r['key'],{}).get(i,[]) for i,v in net.get(r['key'],{}).items()}
        e = h['e']
        a = original_point(e,{v['at']:(v,z) for v,z in h['vis']},nn,h['m'])
        b = policy(e,h['vis'],nn,h['m'])
        for k,x in zip(out,(e,a,b),strict=True):
            out[k].append(isolated(x,r))
    for k,items in out.items():
        ok = [p for p in items if p['ok']]
        hit = [p for p in ok if p['hit']]
        print(k,len(ok),sum(p['fp'] for p in items),len(hit),sum(p['late']<5 for p in hit),
              round(sum(p['error'] for p in ok)/len(ok),3))

if __name__=='__main__':
    assess()
