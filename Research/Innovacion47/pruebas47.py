"""Invariantes temporales y contables para el laboratorio 47."""
from hashlib import sha256
import json,unittest
import numpy as np
import torch
from banco47 import HERE,ROOT,EXAM
from banco45 import load_track
from senal47 import packet,TICKS,LAGS
from ciclo47 import predict
from auditar47 import agreement
from seguimiento47 import chronology
from bandas47 import bands,verify
from examen47 import check,BANKS
from replica47 import IDS,REPLICA
from intervencion47 import IDS as LIGHT
from analizar47 import measure

class Temporal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        check()
        verify()
        for line in (HERE/'replica.sha256').read_text().splitlines():
            digest,k = line.split()
            assert sha256((HERE/k).read_bytes()).hexdigest()==digest
        cls.raw = load_track(EXAM/'estable/cfd1039b3190bb16f19d47ba.npz')
        cls.s = packet(cls.raw,39.94)
        cls.p = predict(cls.s)
        cls.trace = chronology(cls.s,cls.p)

    def test_same_until_due(self):
        self.assertGreater(len(self.trace),50)
        history = {}
        for z in self.trace:
            self.assertGreaterEqual(z['at'],self.s['m']['at'])
            for h in ('1','2','4'):
                origin = z['at']-int(h)
                self.assertEqual(h in z['verified'],origin in history)
                self.assertEqual(z['future'][h]['due'],z['at']+int(h))
                if origin not in history:
                    continue
                a = history[origin]
                old = a['future'][h]['change']
                diff = np.array(z['observed'])-a['observed']
                v = z['verified'][h]
                self.assertEqual(v['origin'],origin)
                np.testing.assert_allclose(v['pred'],old)
                np.testing.assert_allclose(v['actual'],diff,atol=1.e-5)
                np.testing.assert_allclose(v['residual'],diff-old,atol=1.e-5)
            history[z['at']] = z

    def test_future_is_unavailable(self):
        for t in (8.,13.,22.5,31.):
            keep = TICKS<=t
            orig = [q for q in self.trace if q['at']<=t]
            p = packet(self.raw,t)
            self.assertTrue(agreement(orig,chronology(p,predict(p))))
            a = {k:v.copy() if isinstance(v,np.ndarray) else v for k,v in self.s.items()}
            a['x'][~keep] = -4.
            a['guard'][~keep] = 5.
            a['y'][~keep] = 1000.
            y = predict(a)
            self.assertTrue(agreement(orig,[v for v in chronology(a,y) if v['at']<=t]))
            np.testing.assert_array_equal(bands(a,y)['adaptive'][keep],bands(self.s,self.p)['adaptive'][keep])

    def test_gap(self):
        s = dict(self.s,issued=self.s['issued'].copy())
        i = np.searchsorted(TICKS,15.)
        s['issued'][i] = False
        p = predict(s)
        trace = {a['at']:a for a in chronology(s,p)}
        self.assertNotIn(15.,trace)
        for j,n in enumerate(LAGS):
            self.assertNotIn(str(n//2),trace[15.+n/2]['verified'])
            self.assertFalse(np.any(p['detail'][i+n,j]))

    def test_rest_veto_only(self):
        other = dict(self.s,guard=np.full_like(self.s['guard'],-5.))
        p = predict(other)
        np.testing.assert_array_equal(self.p['mean'][:,:8],p['mean'][:,:8])
        np.testing.assert_array_equal(self.p['delta'],p['delta'])
        self.assertTrue(agreement(self.trace,chronology(other,p)))

    def test_monotonic_horizons(self):
        for z in self.trace:
            for k,max_value in [('points',100.),('crossing',1.)]:
                v = np.asarray([z['simulador'][h][k] for h in ('1','2','4')])
                self.assertTrue(np.isfinite(v).all() and v.min()>=0. and v.max()<max_value+1.e-5)
                self.assertTrue((np.diff(v,axis=0)>=-1.e-6).all())

    def test_no_signal(self):
        self.assertFalse(chronology(None,None))
        for t in ([],[0.,4.],[0.,8.,8.],[0.,np.nan,10.]):
            events,trace,m = measure(np.array(t),None,None,None)
            self.assertFalse(any(events.values()) or trace or m)

    def test_no_overlap(self):
        sets = [set(v[1]) for v in BANKS.values()]+[set(LIGHT),set(IDS)]
        for bank in ('curso','desarrollo'):
            with np.load(ROOT/(bank+'.npz'),allow_pickle=False) as f:
                sets.append(set(f['g']))
        self.assertEqual(len(set.union(*sets)),sum(map(len,sets)))

    def test_summary(self):
        d = json.loads((ROOT/'resumen.json').read_text())
        for name in BANKS:
            a = d[name]['audit']['47']
            for field in ('cut','trace','correct'):
                self.assertEqual(a['n'],a[field])
            self.assertEqual(a['neighbor'],0)
            self.assertEqual(a['altered'],a['tail'])
            for v in d[name]['summary'].values():
                self.assertEqual(v['n'],v['ok']+v['fp']+v['silent'])
                self.assertLessEqual(v['hits'],v['ok'])
                self.assertLessEqual(v['early'],v['fp'])

if __name__=='__main__':
    unittest.main(verbosity=2)
