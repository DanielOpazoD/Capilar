import unittest
import numpy as np
from fisica import (rays, rotation, intersect, tissue, encode, remaining,
                    adapt, lighting, unit)
from escena import Scene, LIGHT
from banco import design


class Physics(unittest.TestCase):
    def test_projection(self):
        d = rays(90)
        rot = rotation(30,-12,3)
        z, p, n = intersect(d, [0,-12,127], rot)
        valid = np.isfinite(z)
        self.assertGreater(valid.sum(), 1500)
        np.testing.assert_allclose(p[valid]@rot.T+[0,-12,127], d[valid]*z[valid,None], atol=1e-9)
        np.testing.assert_allclose(np.linalg.norm(n[valid],axis=-1),1)
        self.assertTrue(np.all((d[valid]*n[valid]).sum(axis=1)<0))
        depth, _, _ = intersect(np.array([[0.,0.,1.]]),[0,0,126.6],rotation())
        self.assertAlmostEqual(depth[0],120)

    def test_kinetics(self):
        for shape in (0.,.85,1.,1.7):
            for t in (.9, 1.8,3.,4.,5.5,7.5):
                self.assertAlmostEqual(remaining(t,t,shape), .1)
                self.assertAlmostEqual(remaining(0,t,shape), 1.)

    def test_spectral(self):
        low = tissue(.008,.08,1)
        high = tissue(.045,.08,1)
        self.assertTrue((low>high).all())
        self.assertGreater((low-high)[1],(low-high)[0])
        self.assertTrue((tissue(.045,.18,1)<high).all())
        self.assertTrue((tissue(.045,.08,1.5)<high).all())

    def test_spectral_approximation(self):
        s = Scene(w=90, yaw=37, pigment=.02, neighbor=False)
        keep = s.active
        diff, _, path = lighting(s.n[keep],-unit(s.d[keep]), LIGHT)
        for u in (.15,.5,.93):
            exact = tissue(.045-.037*u*s.weight[keep],.02,path)
            # Recuperar la sombra y textura en dos extremos del polinomio.
            raw = tissue(.045,.02,path)
            spread = tissue(.045-.037*s.weight[keep],.02,path)-raw
            pred = s.rgb[1]+s.rgb[2]*u+s.rgb[3]*u*u
            mask = spread>1e-4
            shade = s.rgb[1:].sum(axis=0)[mask]/spread[mask]
            self.assertLess(np.max(abs(u*pred[mask]-(exact-raw)[mask]*shade)),.001)

    def test_camera(self):
        for fps in (24,30,60):
            state = 1.
            for _ in range(fps):
                state = adapt(state,2,1/fps,.6)
            self.assertAlmostEqual(state,2-np.exp(-1/.6))
        np.testing.assert_allclose(encode(np.array([-.1,0,1.,2.])),[0,0,1,1])

    def test_occlusion_and_control(self):
        for glove in (True,False):
            s = Scene(w=90,glove=glove,control=True,auto=False)
            before = s.render(-2.6,True)[1]
            s.render(0)
            self.assertTrue(s.mask[s.weight>.9].all())
            after = s.render(.4,True)[1]
            self.assertFalse(s.mask.any())
            np.testing.assert_array_equal(before,after)

    def test_design(self):
        rows = list(design('prueba'))
        self.assertEqual(len({r['key'] for r in rows}),960)
        self.assertFalse({r['cfg']['seed'] for r in rows} & {r['cfg']['seed'] for r in design('piloto')})
        for i in range(96):
            group = [r['cfg'] for r in rows if r['group']==i]
            self.assertEqual(len({c['seed'] for c in group}),1)
            for c in group[1:5]+[group[8]]:
                self.assertEqual(sum(c.get(k,0)!=group[0].get(k,0) for k in set(c)|set(group[0])),1)


if __name__=='__main__':
    unittest.main()
