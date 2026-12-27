import unittest
import numpy as np
from fisica import rotation
from pose24 import normal
from mezcla24 import features
from banco24 import design,PROFILES
from pares24 import pairs
from lector24 import camera,read
from puntuar24 import stats


class Tests24(unittest.TestCase):
    def test_normal(self):
        for a in [[0,0,0],[43,-9,6],[-12,13,-5]]:
            np.testing.assert_allclose(normal(a),rotation(*a)@[0,0,-1],atol=1e-10)

    def test_disjoint(self):
        seen = set()
        for batch in (pairs(),design('piloto'),design('calibracion'),design('prueba')):
            rows = list(batch)
            self.assertEqual(len({r['key'] for r in rows}),len(rows))
            seeds = {r['cfg']['seed'] for r in rows}
            self.assertFalse(seeds & seen)
            seen |= seeds

    def test_training(self):
        rows = list(pairs())
        for a,b in zip(rows[::2],rows[1::2]):
            self.assertEqual(a['light'],b['light'])
            self.assertEqual(a['camera'],b['camera'])
            self.assertNotEqual(a['camera'],PROFILES[-1])
            self.assertEqual(dict(a['cfg'],control=False),b['cfg'])

    def test_comparison(self):
        rows = list(design('prueba'))
        self.assertEqual(len(rows),864)
        for i in range(72):
            group = {r['condition']:r for r in rows if r['group']==i}
            self.assertEqual(len(group),12)
            for k in ['auto','calida','desconocida','brillo']:
                self.assertEqual(group[k]['light'],group['igual']['light'])
            for k in ['rapido','lento']:
                self.assertEqual(group[k]['cfg'],group['igual']['cfg'])
            self.assertEqual(group['igual']['light']['duration'],group['igual']['cfg']['t90'])

    def test_camera(self):
        x = np.linspace(1.3,1,21)[:,None]*np.array([.42,.36,.31])
        y = np.tile(x[:,None,:],(1,36,1))
        z = camera(y,x,np.arange(21)>17)
        self.assertTrue(np.all(z[0]>.18))
        y[:,:6,:] *= 1.7
        self.assertTrue(np.all(camera(y,x,np.arange(21)>17)[0]<.3))
        self.assertTrue(np.isfinite(features(np.zeros_like(y),y[-1],z[:,None])).all())

    def test_refusal(self):
        self.assertEqual(read({},None,None,None)['reason'],'localización')
        self.assertEqual(read(dict(pose=np.zeros(5),tip=np.ones(3),t=np.arange(6)),None,
                              {'radius':[1,1,1]},None)['reason'],'tiempo')

    def test_metric(self):
        rows = [dict(cfg=dict(control=False,t90=3.),p=dict(value=t)) for t in [None,2.51,3.5]]
        rows.append(dict(cfg=dict(control=True,t90=3.),p=dict(value=3.)))
        out = stats(rows,'value')
        self.assertEqual([out[k] for k in ('total','read','correct','false')],[3,2,1,1])


if __name__=='__main__':
    unittest.main()
