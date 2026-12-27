import unittest
import numpy as np
from banco25 import design,pose,envelopes
from estado25 import smooth_system,invert
from ajustar25 import fit
from evaluar25 import stats,radius,drift


class Temporal(unittest.TestCase):
    def test_temporal_dense(self):
        rng = np.random.default_rng(19)
        n,d = 18,6
        t = np.cumsum(rng.uniform(.025,.13,n))
        X = rng.normal(size=(n,15,d))
        H = X.transpose(0,2,1)@X+np.eye(d)
        y = rng.normal(size=(n,d))
        pen = rng.uniform(.02,.3,d)
        offset = rng.normal(size=(n,d))
        A = np.zeros((n*d,n*d))
        for j in range(n):
            A[j*d:(j+1)*d,j*d:(j+1)*d] = H[j]
        D = np.kron(np.diff(np.eye(n),axis=0),np.eye(d))
        Q = D.T@np.diag((pen/np.diff(t)[:,None]).ravel())@D
        truth = np.linalg.solve(A+Q,y.ravel()-Q@offset.ravel())
        np.testing.assert_allclose(smooth_system(H,y,t,pen,offset).ravel(),truth,atol=1e-10)

    def test_independent(self):
        seen = set()
        for name in ('aprender','piloto','calibrar','prueba','replica'):
            rows = list(design(name))
            self.assertEqual(len(set(r['key'] for r in rows)),len(rows))
            seeds = {r['cfg']['seed'] for r in rows}
            self.assertFalse(seen&seeds)
            seen |= seeds

    def test_physics(self):
        g = {r['variant']:r for r in design('prueba') if r['group']==0}
        for r in g.values():
            t = r['cfg']['t90']
            self.assertAlmostEqual(envelopes(t,r)[0],0 if r['control'] else .1)
            if r['moving']:
                self.assertGreater(np.linalg.norm(pose(.5,r)[0]-pose(0,r)[0]),.001)
            np.testing.assert_allclose(pose(10,r)[0],pose(0,r)[0])
        self.assertAlmostEqual(envelopes(1.1,g['rapido'])[1],.1)
        self.assertAlmostEqual(envelopes(7.2,g['lento'])[1],.1)
        self.assertEqual(g['rapido']['source'],g['lento']['source'])
        self.assertEqual(g['coincide']['cfg'],g['nuloIgual']['cfg'])

    def test_flat(self):
        t = np.arange(.25,14,.08)
        obs = dict(t=t,aligned=np.full((len(t),25,3),120.),shaft=np.full((len(t),36,3),120.),
                   background=np.full((len(t),3),70.),quality=np.ones(len(t)),
                   pose=np.zeros(5),tip=np.array([46.,54.,18.]),xy=np.tile([46.,54.],(len(t),1)))
        result = invert(obs)
        np.testing.assert_allclose(result['raw'],0,atol=1.e-8)
        self.assertIsNone(fit(t,result['raw']))

    def test_clock(self):
        for fps in (12,20,30):
            t = np.arange(.21,14,1/fps)
            for duration in (1.,3.,5.5,7.):
                self.assertLess(abs(fit(t,10**(-t/duration))['duration']-duration),.08)

    def test_boundary(self):
        def row(value,control=False):
            return dict(p=dict(value=value),cfg=dict(t90=3.),control=control)
        result = stats([row(2.5),row(3.499),row(None),row(3.,True)],'value')
        self.assertEqual((result['n'],result['read'],result['hit'],result['fp']),(3,2,1,1))
        self.assertAlmostEqual(radius([row(3+i*.1) for i in range(10)]),.9)


if __name__=='__main__':
    unittest.main()
