"""Compara las dos salidas antes de abrir las etiquetas de la serie nueva."""
import csv
import hashlib
from pathlib import Path
import sys
from desglose import ROOT, BASE, OUT, data, report
sys.path.insert(0, str(ROOT/'Research/Palmar'))
import audit

GROUPS = ['banco6','sala6','campo6']

def main(labels, before, after):
    OUT.mkdir(exist_ok=True,parents=True)
    hashes = []
    for g in GROUPS:
        f = g+'.jsonl'
        a,b = (before/f).read_bytes(),(after/f).read_bytes()
        if a!=b:
            raise ValueError('Cambió una predicción en '+g)
        hashes.append(hashlib.sha256(a).hexdigest()+'  '+f+'\n')
    (OUT/'salidas6.sha256').write_text(''.join(hashes))
    previous = {r.get('seed') for f in [*(BASE/'reserva214').glob('*.csv'),
                                        *(ROOT/'Research/Optica/final').glob('*.csv')]
                for r in audit.read(f) if r.get('seed')}
    cases = []
    fresh = set()
    for g in GROUPS:
        lab = audit.read(labels/(g+'.csv'))
        seeds = {r['seed'] for r in lab}
        assert not seeds & (previous|fresh)
        fresh.update(seeds)
        cases.extend(dict(lote=g,**r) for r in audit.score(lab,audit.preds(after/(g+'.jsonl'))))
    pos = [r for r in cases if r['objetivo']]
    neg = [r for r in cases if not r['objetivo']]
    assert (len(pos),len(neg),len(fresh))==(720,1020,524)
    wrong = [r for r in neg if r['pulpejo211']]
    results = report(list(data(labels,after,GROUPS)),OUT/'desglose-6.csv')
    print('Predicciones idénticas',len(cases),'escenas',len(fresh))
    print('Con tiempo',sum(r['pulpejo211'] for r in pos),'de',len(pos),
          'completas',sum(r['completo'] for r in pos))
    print('Controles con tiempo',len(wrong),'de',len(neg))
    for r in wrong:
        print(r['lote'],r['id'],r['escena'],round(r['estimado_s'],4))
    print(results[0])
    print('Objetivo de seguridad', 'cumplido' if len(wrong)<=2 else 'incumplido')
    if len(wrong)>2:
        raise SystemExit(2)

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
