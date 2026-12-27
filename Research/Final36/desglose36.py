"""Desglose posterior sin elegir umbrales. Contrastar también las mismas lecturas de 35 y 36."""
from collections import Counter
from evaluar36 import gather,apply,primary,statistics,AFTER,ROOT,save


def reason(r):
    if r['reason']:
        return 'seguimiento o identidad'
    if r['status']=='medido':
        return 'medido'
    if r['status']=='incertidumbre alta':
        return 'incertidumbre'
    if 'local' in r['status']:
        return 'evidencia de tejido'
    return 'final incierto'


def detail(rows):
    positive=[r for r in rows if r['T']]
    same=[r for r in positive if 'prev' in r and 'final' in r]
    agreed=[r for r in positive if 'raw' in r and 'final' in r]
    return dict(reasons=dict(Counter(reason(r) for r in positive)),
                all={k:statistics(rows,k) for k in ('prev','raw','candidate','final','strict')},
                paired={k:statistics(same,k) for k in ('prev','final')},
                rawPaired={k:statistics(agreed,k) for k in ('raw','final')})


def main():
    rows=[r for r in apply(gather('examen',True)) if primary(r)]
    out={}
    for key,times in [('corto',AFTER[:3]),('habitual',AFTER[3:]),('todos',AFTER),('solo3',['t99_3.0']),
                      ('t90tres',['t90_3'])]:
        part=[r for r in rows if r['label'] in times]
        out[key]=dict(globales=detail(part),lentos=detail([r for r in part if r['T']>=6.]))
    save(ROOT/'desglose.json',out)


if __name__=='__main__':
    main()
