"""Controles de un piloto sintético de pausas. El archivo personal no interviene."""
import json
import unittest
from itertools import groupby
import numpy as np
from banco42 import ROOT,HANDS,curve,records
from registros41 import source,DEV,CAL,TEST
from politica41 import aligned
from salvaguarda41 import config,timeline as old


def load(name):
    return json.loads((ROOT/(name+'.json')).read_text())


class Tests(unittest.TestCase):
    def test_no_overlap(self):
        hands = set.union(*map(set,HANDS.values()))
        earlier = {s['seed'] for name in DEV+CAL+TEST for s in source(name)[1]}
        with np.load(ROOT.parent/'r41'/'datos.npz',allow_pickle=False) as z:
            earlier.update(z['family'].tolist())
        self.assertEqual(len(hands),72)
        self.assertFalse(hands&earlier)

    def test_balance(self):
        all_rows = list(records())
        self.assertEqual(len(all_rows),180)
        self.assertEqual(len({r['key'] for r in all_rows}),180)
        self.assertEqual(sum(bool(r['T']) for r in all_rows),108)
        self.assertEqual(sum(r['type']=='normal' and r['T']<=10 for r in all_rows),12)
        for r in all_rows:
            if r['T']:
                t = r['T']
                self.assertAlmostEqual(curve(t,r),.1,places=6)
                self.assertGreater(curve(t-.01,r),.1)
                self.assertLess(curve(t+.01,r),.1)
            elif r['type']=='control':
                self.assertEqual(curve(0.,r),0.)
            else:
                self.assertGreater(curve(40.,r),.1)
        for seed,rows in groupby(all_rows,lambda r:r['seed']):
            group = list(rows)
            if len(group)!=3:
                continue
            a,b,c = group
            u = np.linspace(0.,b['resume'],500)
            np.testing.assert_array_equal(curve(u,a),curve(u,b))
            self.assertGreater(curve(40,a),.10)
            self.assertAlmostEqual(curve(40,a)+curve(40,c),.2)
            self.assertLess(curve(40,c),.10)

    def test_dev(self):
        from desarrollo42 import previous
        a=list(previous())
        self.assertEqual(len(a),528)
        self.assertEqual(sum(bool(e) for s,x,e in a),60)
        self.assertEqual(sum(bool(e) and not s['T'] for s,x,e in a),1)

    def test_prefixes(self):
        from politica42 import timeline
        cfg = config('41C')
        rows = load('lecturas')
        self.assertEqual(len(rows),180)
        self.assertEqual(len(load('pares')),36)
        self.assertTrue(all(r['frames']>0 for r in load('pares')))
        for r in rows:
            seq = load('observaciones/'+r['key'])
            self.assertFalse(any('T' in x or 'seed' in x or 'type' in x for x in seq))
            a = list(timeline(seq,cfg))
            for j in (1,len(a)//2,len(a)):
                self.assertEqual(a[:j],list(timeline(seq[:j],cfg)))
            if a[-1]['event']:
                self.assertEqual(list(timeline(seq[:len(a)]+[{}],cfg)),a)
                self.assertLessEqual(r['41C']['at'],r['42']['at'])
            self.assertFalse(r['42']['false'] and not r['41C']['false'])

    def test_pairs_and_rates(self):
        all_rows = load('lecturas')
        summary = load('resultados')
        for k in ('41C','42'):
            self.assertEqual(summary['all'][k]['files'],180)
            self.assertEqual(summary['all'][k]['positive'],108)
            self.assertEqual(summary['all'][k]['false'],sum(
                r[k]['issued'] and (not r['T'] or r[k]['at']<r['start']+r['T']-1.e-7) for r in all_rows))
            self.assertEqual(summary['all'][k]['hits'],sum(
                r[k]['valid'] and abs(r[k]['time']-r['T'])<.5 for r in all_rows))
            self.assertEqual(summary['pairs'][k]['issued'],summary['parcial'][k]['false']-
                             sum(r['kind']=='parcial' and r[k]['issued'] and
                                 r[k]['at']>next(p['end'] for p in load('pares') if p['hand']==r['hand'])
                                 for r in all_rows))

    def test_noise(self):
        rows = load('ruido')
        for k in ('41C','42F','42A','42'):
            self.assertEqual(sum(r['checks'].get(k,False) for r in rows),
                             sum(r[k]['issued'] for r in load('lecturas')))

    def test_replay(self):
        rows = load('recortes')
        self.assertEqual(sum(r['arm']=='42' for r in rows),sum(r['42']['issued'] for r in load('lecturas')))
        self.assertTrue(all(r[k] for r in rows for k in ('matches','shortened','tail')))


if __name__=='__main__':
    unittest.main()
