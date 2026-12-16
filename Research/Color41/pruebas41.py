"""Pruebas de aislamiento, causalidad, umbrales y denominadores del examen."""
import csv
from itertools import combinations
import json
from pathlib import Path
import tempfile
import unittest
import numpy as np
import torch
from analizar41 import read
from banco41 import ROOT,curve,frames
from referencia41 import DEV,CAL,TEST,source
from incertidumbre41 import order_stat,quantile_by_hand
from politica41 import aligned,clock,proposal,config,timeline
from registros41 import bank
from red41 import infer
from perfil41 import GRID,SHAPE,LAW_COUNT


def data(name):
    return json.loads((ROOT/(name+'.json')).read_text(),parse_constant=lambda x:1/0)


class Test41(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.cfg = config()
        cls.summary = data('resultado')
        cls.records = data('cierres')

    def test_separation(self):
        with np.load(ROOT/'datos.npz',allow_pickle=False) as z:
            hands = set(z['family'])
            self.assertEqual(len(hands),1556)
            self.assertEqual(len(z['t']),3291)
        groups = [hands]+[{r['seed'] for m in family for r in source(m)[1]} for family in (DEV,CAL,TEST)]
        for a,b in combinations(groups,2):
            self.assertFalse(a&b)
        self.assertEqual([len(g) for g in groups],[1556,272,144,208])

    def test_laws(self):
        self.assertEqual(LAW_COUNT,len(SHAPE)+1)
        self.assertTrue(np.all(np.diff(GRID,axis=1)<=0.))
        alt = 0
        for name in TEST:
            for r in frames(name):
                if r['T']:
                    self.assertAlmostEqual(curve(r['T'],r),.10,places=6)
                    self.assertAlmostEqual(curve(r['rest'],r),.01,places=6)
                    alt += int(r['alternate'] and not r['slot'])
        self.assertEqual(alt,48)

    def test_blind(self):
        # El parámetro de color espacial no cambia si se altera sólo el contacto o la punta.
        with np.load(ROOT/'datos.npz',allow_pickle=False) as z:
            from red41 import predict
            a,m = z['z'][:3],z['mask'][:3]
        before = predict(a,m)
        a[:,:,9:] = 0.
        after = predict(a,m)
        np.testing.assert_array_equal(before[:,:,0],after[:,:,0])
        self.assertGreater(float(np.max(abs(before[:,:,1]-after[:,:,1]))),1.e-5)

    def test_masks(self):
        base,items = source('examen')
        for s in items:
            with np.load(base/'vistas'/(s['key']+'.npz'),allow_pickle=False) as z:
                if len(z['x']):
                    x = z['x'][:1]
                    break
        ref = infer(x)
        y = x.copy()
        y[:,:,:-1][y[:,:,-1]==0.] = .45
        self.assertEqual(infer(y),ref)

    def test_quantiles(self):
        self.assertRaises(ValueError,order_stat,range(8))
        self.assertEqual(order_stat(range(9)),8)
        entries = [(i,float(i)) for i in range(9)]+[(0,50.)]*20
        self.assertEqual(quantile_by_hand(entries),dict(factor=50.,hands=9))

    def test_bad_movie(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'vacio.mp4'
            self.assertNotIn('t90_s',read(path))
            path.write_bytes(b'')
            self.assertNotIn('t90_s',read(path))

    def test_identity(self):
        def sample(t,c,onset=4.):
            return dict(m=dict(tick=t,contact=[c,55.],onset=onset,radius_px=15.,reason=''),net={})
        a = sample(7,20.)
        self.assertTrue(aligned(a,sample(9,21.)))
        self.assertFalse(aligned(a,sample(9,32.)))
        self.assertFalse(aligned(a,sample(9,21.,5.)))
        self.assertFalse(aligned(a,sample(13,21.)))

    def test_stop_and_veto(self):
        for _,seq,*_ in bank('examen'):
            visits = list(timeline(seq,self.cfg))
            if not visits[-1]['event']:
                continue
            i = len(visits)-1
            x = seq[i]
            last = next(v for v in reversed(seq[:i]) if 'net' in v)
            self.assertEqual(visits,list(timeline(seq[:i+1]+[{}],self.cfg)))
            self.assertIsNotNone(proposal(x,last,self.cfg['rule']))
            self.assertIsNone(proposal(dict(x,rest=1.),last,self.cfg['rule']))
            self.assertIsNone(proposal(dict(x,rest=None),last,self.cfg['rule']))
            self.assertEqual(clock(x,self.cfg['beta']),clock(dict(x,rest=0.),self.cfg['beta']))
            self.assertIsNone(proposal(dict(x,color=dict(x['color'],gap=1.)),last,self.cfg['rule']))
            return
        self.fail('No se halló un ejemplo positivo de desarrollo')

    def test_locks(self):
        self.assertEqual(len(self.records),3*528)
        for k,stats in self.summary['locks'].items():
            events = [r for r in self.records if r['arm']==k and r['value']]
            errors = sum(not r['T'] or r['value']['at']<r['start']+r['T']-1.e-7 for r in events)
            self.assertEqual(errors,stats['false'])
            for r in events:
                e = r['value']
                self.assertAlmostEqual(e['instant'],e['onset']+e['t90'])
                self.assertLessEqual(e['instant'],e['at'])
                if k=='41':
                    self.assertGreater(e['color']['radius'],0.)
                    self.assertGreater(e['interval'],0.)

    def test_denominators(self):
        self.assertEqual(self.summary['t90']['files']['41']['n'],144)
        self.assertEqual(self.summary['t90']['cuts']['41']['n'],432)
        self.assertEqual(self.summary['color']['all']['planned'],3*184)
        self.assertEqual(self.summary['all']['41']['n'],280)
        for ref in ('t90','t99'):
            w = self.summary[ref]
            self.assertEqual(w['planned']-w['excluded'],w['cuts']['41']['n'])
            self.assertEqual(w['files']['41']['measured'],w['files']['41']['clips'])
        with (ROOT/'cuts.csv').open() as f:
            rows = [r for r in csv.DictReader(f) if r['label'].startswith('t90_') and float(r['T'])>10.]
        ok = {r['key'] for r in rows if r['41'] and abs(float(r['41'])-float(r['T']))<.5}
        self.assertEqual(self.summary['t90']['files']['41']['hits'],len(ok))

    def test_pairs(self):
        a = data('pares')
        self.assertEqual(len(a),24)
        self.assertTrue(all(r['identical'] and r['frames']>0 and r['ticks']>0 for r in a))

    def test_physical(self):
        a = data('relectura')
        self.assertEqual(len(a),self.summary['locks']['41']['issued'])
        self.assertTrue(all(r['matches'] and r['shortened'] and r['tail'] for r in a))


if __name__=='__main__':
    unittest.main()
