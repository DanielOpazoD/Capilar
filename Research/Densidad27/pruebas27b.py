"""Pruebas del veto, el simulador de luz de color y las zonas reservadas."""
import unittest
import numpy as np
from focos27 import design,light,SETS
from evaluar26 import group_by_scene
from fuente27 import signature,features
from laboratorio27 import sample
from optica27 import decompose,CHECK
from perfil27 import cross_reference
from veto27 import allowed
import testigo27,visibilidad27
from sincronizacion27 import change


class Tests(unittest.TestCase):
    def test_design(self):
        keys,noise,seeds=set(),set(),set()
        for s,(_,n,m) in SETS.items():
            rows=list(design(s))
            self.assertEqual(len(rows),n*m)
            groups=group_by_scene(rows)
            self.assertEqual(len(groups),n)
            for g in groups:
                a,b=g['foco'],g['nulo']
                self.assertEqual(a['cfg'],b['cfg'])
                self.assertNotIn(a['cfg']['seed'],seeds)
                seeds.add(a['cfg']['seed'])
                for v in g.values():
                    self.assertNotIn(v['noiseSeed'],noise)
                    noise.add(v['noiseSeed'])
                    self.assertNotIn(v['key'],keys)
                    keys.add(v['key'])
                for t in [0.,.5,2.,4.]:
                    self.assertEqual(light(t,b)[0],0.)
                    self.assertEqual(light(t,a)[1:],light(t,b)[1:])
                    if a['matched']:
                        r,l,_=light(t,a)
                        self.assertAlmostEqual(r/a['strength'],l/a['amount'])
                    if 'limpio' in g:
                        self.assertEqual(light(t,g['limpio']),(light(t,a)[0],0.,0.))
            if s=='reto':
                self.assertEqual(sum(g['foco']['outside'] for g in groups),n//2)
                self.assertEqual(sum(g['foco']['matched'] for g in groups),n//2)
                self.assertEqual(sum(g['foco']['matched'] and g['foco']['outside'] for g in groups),n//4)

    def test_one_light(self):
        v=np.linspace(.01,.10,25)[:,None]*np.array([.35,.68,.46])
        self.assertLess(signature(v)[6],1.e-10)
        v[:8,1]+=.04
        self.assertGreater(signature(v)[6],.1)

    def test_unused_pixels(self):
        a=sample()
        b=dict(a,shaft=a['shaft'].copy())
        b['shaft'][:,CHECK]=255.
        x=features(decompose(a))
        self.assertEqual(x.shape,(472,))
        np.testing.assert_array_equal(x,features(decompose(b)))

    def test_constant(self):
        a=sample(t90=None)
        self.assertTrue(np.isfinite(features(decompose(a))).all())
        a['shaft'].fill(255.)
        self.assertTrue(np.isfinite(np.array(cross_reference(a,decompose(a),True))).all())
        self.assertEqual(cross_reference(a,decompose(a)),[None]*3)

    def test_visibility(self):
        groups=group_by_scene(testigo27.design())
        self.assertEqual(len(groups),120)
        ids={r['cfg']['seed'] for g in groups for r in g.values()}
        self.assertEqual(len(ids),120)
        for g in groups:
            for r in g.values():
                r['truthXY']=[]
        visibilidad27.check(groups)
        groups[0]['localNulo']['gloss']+=.1
        with self.assertRaises(ValueError):
            visibilidad27.check(groups)

    def test_change(self):
        a=sample(glare=3.,gain=.06)
        b=change(a,2.)
        for k in ['aligned','t','tip','xy']:
            np.testing.assert_array_equal(a[k],b[k])
        np.testing.assert_array_equal(a['shaft'][:,18:],b['shaft'][:,18:])
        fixed=(a['t']<=.36)|(a['t']>=a['t'][-1]-1.4)
        np.testing.assert_array_equal(a['shaft'][fixed],b['shaft'][fixed])
        self.assertFalse(np.allclose(a['shaft'],b['shaft']))
        np.testing.assert_allclose(a['shaft'],change(a,1.)['shaft'],atol=1.e-10)
        with self.assertRaises(ValueError):
            change(a,0.)

    def test_veto(self):
        self.assertIsNone(allowed(None,1.,.67))
        self.assertIsNone(allowed(2.,None,.67))
        self.assertIsNone(allowed(2.,np.nan,.67))
        self.assertIsNone(allowed(2.,.669,.67))
        self.assertEqual(allowed(2.,.67,.67),2.)
        self.assertEqual(allowed(2.,1.,.67),2.)


if __name__=='__main__':
    unittest.main()
