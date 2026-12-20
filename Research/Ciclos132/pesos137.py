"""Diagnóstico retrospectivo. No cambia las decisiones del examen."""
from verificar137 import OUT, read, stats, suffix
import json
from statistics import mean


def analyze(rows):
    for r in rows:
        event = r['event']
        d = r['diagnostic']
        for k in ('uniform', 'weighted', 'top', 'anchorTime'):
            r[k] = event
        if not d or not event:
            continue
        dates, w = d['dates'], d['weights']
        assert len(w) == len(dates) == 9 and abs(sum(w) - 1) < 1e-6
        def mix(center):
            t = dates[0] + .85 * max(-.85, min(.85, center - dates[0]))
            return dict(event, t90=min(9.75, max(.5, t)))

        r['uniform'] = mix(mean(dates))
        r['weighted'] = mix(sum(a*b for a, b in zip(dates, w)))
        r['top'] = mix(dates[w.index(max(w))])
        r['anchorTime'] = dict(event, t90=dates[0])

    def summary(batch):
        result = {k: stats(batch, k) for k in
                  ('anchorTime', 'uniform', 'weighted', 'top', 'event')}
        assert len({(v['valid'], tuple(v['fpKeys'])) for v in result.values()}) == 1
        return result

    return dict(all=summary(rows), middle=summary(
        [r for r in rows if 6 <= (r['T'] or 0) < 8]))


if __name__ == '__main__':
    result = {}
    for k, tag in suffix.items():
        rows = read('Lecturas' + tag + '.json')
        if k == 'estres':
            for h in (6300056, 6300081):
                a, b = sorted([r for r in rows if r['seed'] == h and r['slot'] < 2],
                              key=lambda x: x['slot'])
                assert a['T'] and b['T'] is None and a['event'] == b['event'] is None
                assert abs(a['diagnostic']['proposal'] - b['diagnostic']['proposal']) < 1e-5
        result[k] = analyze(rows)
        for group, tests in result[k].items():
            print(k, group, [(z['hit'], round(z['mae'],3)) for z in tests.values()])
    (OUT / 'Pesos.json').write_text(json.dumps(result, indent=1, allow_nan=False)+'\n')
