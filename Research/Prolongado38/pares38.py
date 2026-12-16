"""Exportar las mediciones sintéticas para cada gráfico y contrastarlas con los resúmenes."""
import csv
from collections import defaultdict
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]/'build/r38'


def rows():
    with (ROOT/'resultado.csv').open(encoding='utf-8-sig') as file:
        for r in csv.DictReader(file):
            if r['label'].startswith(('t90_','t99_')):
                yield r
    replicate = []
    for path in sorted((ROOT/'replica').glob('*.json')):
        replicate.extend(json.loads(path.read_text()))
    assert len(replicate)==1440 and len({r['key'] for r in replicate})==480
    with (ROOT/'replica.csv').open('w',encoding='utf-8-sig',newline='') as file:
        w = csv.DictWriter(file,fieldnames=replicate[0].keys())
        w.writeheader()
        w.writerows(replicate)
    yield from replicate


def validate(series,metrics):
    for i,arm in enumerate(('37','38','confirmado'),1):
        errors = [abs(r[i]-r[0]) for r in series if r[i] is not None]
        data = metrics[arm]
        assert len(errors)==data['measured']
        assert sum(e<.5 for e in errors)==data['hits']
        assert sum(e>=1. for e in errors)==data['over1']
        if errors:
            assert math.isclose(sum(errors)/len(errors),data['mae'],abs_tol=1e-8)


def run():
    groups = defaultdict(list)
    for row in rows():
        if row['flag']!='observable' or float(row['T'])<=10.:
            continue
        assert bool(row['37'])==bool(row['38'])
        if not row['38']:
            continue
        label = row['label']
        if row['bank']=='replica':
            label += '_aleatorio'
        values = [float(row[k]) if row[k] else None for k in ('T','37','38','confirmado')]
        assert values[3] is None or values[3]==values[2]
        groups[label].append(values)
    primary,extra = [json.loads((ROOT/f'{k}.json').read_text()) for k in ('resultado','replica')]
    for ref in ('t90','t99'):
        for key,m in primary[ref]['windows'].items():
            validate(groups[key],m)
        validate(sum((groups[k] for k in primary[ref]['windows']),[]),primary[ref]['pooled'])
        validate(groups[ref+'_aleatorio'],extra[ref]['pooled'])
    (ROOT/'pares.json').write_text(json.dumps(groups,allow_nan=False,separators=(',',':'))+'\n')


if __name__=='__main__':
    run()
