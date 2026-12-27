"""Regresiones de lectura ciega, simetría del control y causalidad."""
import csv
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
import torch
import politica36
from campos35 import AXIS
from datos36 import examples
from referencia36 import cut
from banco37 import BANKS, ROOT, seeds, spec, stream
from combinar37 import read
from politica37 import policy, decision, check
from analizar37 import read as analyze
from inferir37 import batch, crossing
from reloj37 import warp
from pasado37 import Past


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.policy = policy()
        cls.x = next(x for r,x in stream('desarrollo') if x is not None and r['label']=='t99_3')
        cls.data = list(read('desarrollo'))

    def test_banks(self):
        seen = set()
        for name in BANKS:
            with self.assertRaises(ValueError):
                examples(name)
            self.assertFalse(seen.intersection(seeds(name)))
            seen.update(seeds(name))
        for seed in [930001,930002,930003]:
            rows = list(spec('examen',seed))
            for a,b in zip(rows[::2],rows[1::2],strict=True):
                self.assertEqual(a['counts'],b['counts'])
                self.assertNotEqual(a['key'],b['key'])
                self.assertIsNone(b['T'])

    def test_monotone(self):
        self.assertAlmostEqual(crossing([1.,2.,3.],[-1.,-.5,.5]),2.5)
        self.assertEqual(crossing([1.,2.,3.],[-1.,-.5,-.2]),-1.)
        self.assertEqual(crossing([1.,2.,3.],[.01,.1,.2]),-1.)

    def test_real_time(self):
        t = torch.tensor(AXIS)
        z = torch.stack([t,t],dim=0)[:,:,None]
        v,m = warp(z,torch.ones((2,len(t))),torch.tensor([1.,.62]),t)
        torch.testing.assert_close(v[0,:,0],t)
        torch.testing.assert_close(v[1,m[1]>0,0],t[m[1]>0]/.62)
        self.assertEqual(float(m[1,-1]),0.)

    def test_strictly_left(self):
        net = Past().train()
        z = torch.randn(2,106,64)
        v = z.clone()
        v[:,47:] = 30.
        with torch.no_grad():
            m = torch.ones((2,106))
            for a,b in zip(net(z,m),net(v,m),strict=True):
                torch.testing.assert_close(a[:,:47],b[:,:47],rtol=0.,atol=0.)

    def test_no_hidden_future_or_batch(self):
        a = self.x.copy()
        a[AXIS>7.25,-1] = 0.
        b = a.copy()
        b[AXIS>7.25,:264] = .92
        u = batch(a[None])[0]
        v = batch(np.stack([b,self.x]))[0]
        for k in u:
            self.assertAlmostEqual(u[k],v[k],delta=.0004,msg=k)

    def test_veto_and_baseline(self):
        count = kept = 0
        for _,q,z in self.data:
            before = politica36.decision(q,politica36.load())
            now = decision(q,z,self.policy)
            if 'final' in before:
                self.assertEqual(before['final'],now['final'])
                kept += 1
            elif 'final' in now:
                count += 1
                self.assertTrue(check(q,self.policy['rest']))
                for corrupt in [dict(agreement=False),dict(gap=.12),dict(crossed=-2.),dict(witness=-2.)]:
                    self.assertNotIn('final',decision(dict(q,**corrupt),z,self.policy))
                self.assertNotIn('final',decision(q,dict(z,past_pass=-1.),self.policy))
                self.assertNotIn('final',decision(q,dict(z,local_phase=float('nan')),self.policy))
        self.assertGreater(count,0)
        self.assertGreater(kept,0)

    def test_anonymous_files(self):
        cases = {}
        for meta,q,z in self.data:
            out = decision(q,z,self.policy)
            if 'final' in out:
                case = 'base' if out['route']=='36' else 'extra'
            elif meta['kind']=='control':
                case = 'control'
            else:
                continue
            if case in cases:
                continue
            cases[case] = True
            source = ROOT/'desarrollo/clips'/(meta['key']+'.mp4')
            r = next(r for r in spec('desarrollo',meta['group']) if r['key']==meta['key'])
            with tempfile.TemporaryDirectory() as tmp:
                dest = Path(tmp)/'anónimo.mp4'
                cut(source,dest,r['counts'][meta['label']])
                result = analyze(dest)
                if case=='control':
                    self.assertNotIn('t90_s',result)
                else:
                    self.assertAlmostEqual(out['final'],result['t90_s'],delta=.001)
                    self.assertAlmostEqual(meta['onset']+out['final'],result['cruce_en_archivo_s'],delta=.001)
            if len(cases)==3:
                break
        self.assertEqual(len(cases),3)
        self.assertNotIn('t90_s',analyze(ROOT/'ausente.mp4'))

    def test_report(self):
        if not (ROOT/'resultado.json').exists():
            self.skipTest('Falta el examen completo')
        report = json.loads((ROOT/'resultado.json').read_text())
        with (ROOT/'resultado.csv').open(encoding='utf-8-sig') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows),6840)
        for lab in ['t99','t90']:
            for arm in ['36','37','estricto','simple','sin_reposo']:
                sub = [r for r in rows if r['flag']=='observable' and float(r['T'])>=6.
                       and r['label'].startswith(lab+'_')]
                e = [abs(float(r[arm])-float(r['T'])) for r in sub if r[arm]]
                stats = report[lab]['pooled'][arm]
                self.assertEqual(stats['n'],len(sub))
                self.assertEqual(stats['measured'],len(e))
                self.assertEqual(stats['hits'],sum(v<.5 for v in e))
                if e:
                    self.assertAlmostEqual(stats['mae'],sum(e)/len(e))
        for arm in ['36','37','estricto','simple','sin_reposo']:
            for flag in ['control','antes','incompleto']:
                flagged = [r for r in rows if r['flag']==flag and r[arm]]
                stats = report['safety'][flag][arm]
                self.assertEqual(stats['cuts'],len(flagged))
                self.assertEqual(stats['clips'],len({r['key'] for r in flagged}))
                self.assertEqual(stats['new']['cuts'],sum(not r['36'] for r in flagged))


if __name__ == '__main__':
    unittest.main(verbosity=2)
