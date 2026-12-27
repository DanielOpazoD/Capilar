"""Veto secundario de escaso soporte. Nunca lo llama el programa por archivo."""
from campos35 import ROOT,TEST
from laboratorio35 import gather,save,report
from decidir35 import load
from evaluar35 import apply,alarms


def compare(rows):
    omitted=[]
    for r in rows:
        if 'final' not in r:
            continue
        v=r['obs']['luz']
        if v[2]<.05 and v[3]<.20:
            omitted.append(r)
        else:
            r['support35']=r['final']
    return dict(standard=report(rows,'final'),strict=report(rows,'support35'),
                lost=sum(bool(r['T']) for r in omitted),
                lostHits=sum(bool(r['T']) and abs(r['T']-r['final'])<.5 for r in omitted),
                blocked=[r['key'] for r in omitted if not r['T']])


if __name__=='__main__':
    out={}
    for name,banks in [('desarrollo',('elige','focos')),('examen',TEST)]:
        rows=apply(sum((gather(b) for b in banks),[]),load())
        out[name]=compare([r for r in rows if not r['rep']])
    save(ROOT/'veto.json',out)
