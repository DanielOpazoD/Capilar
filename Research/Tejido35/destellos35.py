"""Contraste complementario independiente. Solo controles con foco móvil."""
import csv
from campos35 import ROOT
from decidir35 import load
from evaluar35 import apply,alarms,export
from laboratorio35 import save,gather,report


def compare():
    fresh=apply(gather('destellos'),load())
    export(fresh,ROOT/'destellos.csv')
    with (ROOT/'examen.csv').open(encoding='utf-8-sig') as f:
        initial=[dict(T=0.,group=int(r['group']),key=r['key'],
                      **{k:float(r[k]) for k in ['base','final'] if r[k]})
                 for r in csv.DictReader(f) if not float(r['T']) and float(r['sweep'])>0.]
    assert len(fresh)==560 and len(initial)==640
    result={}
    for name,g in [('adicional',fresh),('principal',initial),('moviles',initial+fresh)]:
        a=alarms(g)
        assert not a['added']
        result[name]=dict(n=len(g),old=report(g,'base')['fp'],new=report(g,'final')['fp'],alarms=a)
        print(name,len(g),result[name]['old'],result[name]['new'],flush=True)
    save(ROOT/'destellos.json',result)


if __name__=='__main__':
    compare()
