"""Contratos del lector y de su evaluación, sin necesitar etiquetas de examen."""
import unittest
from unittest.mock import patch
from pathlib import Path
import numpy as np
from predecir30 import apply,need_profile
from evaluar30 import describe,intervals
from analizar30 import analyze
from brillo30 import contrasts
from senal30 import AXIS


class Tests(unittest.TestCase):
    def policy(self):
        return dict(detector=1,weights=[1.,0.],cut=2.,relaxed=1.,factor=2.)

    def test_strict(self):
        p=apply(np.array([[1.],[2.],[3.]]),np.array([[0.,1.],[0.,2.],[0.,3.]]),
                np.ones(3),self.policy())
        self.assertEqual([s['main'] for s in p],[None,None,3.])
        self.assertEqual([s['relaxed'] for s in p],[None,2.,3.])
        self.assertEqual([s['interval'] for s in p],[None,None,[1.,5.]])
        self.assertFalse(need_profile(self.policy()))

    def test_boundary(self):
        g=[dict(group=0,T=3.,tracked=True,main=3.5,control=False,interval=[3.,4.]),
           dict(group=0,T=4.,tracked=True,main=4.499,control=False,interval=[4.20,5.]),
           dict(group=1,T=2.,tracked=False,main=None,control=False,interval=None),
           dict(group=0,T=None,tracked=True,main=4.,control=True,interval=[2.,6.]),
           dict(group=0,T=None,tracked=True,main=3.,control=True,interval=[1.,5.])]
        a=describe(g,'main')
        self.assertEqual((a['n'],a['hits'],a['read'],a['fp'],a['errFamilies']),(3,1,2,2,1))
        self.assertAlmostEqual(a['yieldRate'],1./3)
        self.assertEqual(intervals(g)['coverage'],.5)
        self.assertEqual(intervals(g)['allCovered'],0.)
        self.assertIsNone(describe(g[-2:],'main')['mae'])

    def test_short(self):
        with patch('analizar30.pose',return_value=None),patch('analizar30.observe',return_value={
            't':np.linspace(.2,9.999,100),'onset':1.25}):
            r=analyze(Path('video'),Path('.'),'ambas')
            self.assertIsNone(r['t90_s'])
            self.assertIsNone(r['compacta_s'])
            self.assertEqual(r['retirada_s'],1.25)
            self.assertIn('Menos',r['motivo'])

    def test_nonfinite(self):
        with self.assertRaises(ValueError):
            apply(np.array([[np.nan]]),np.array([[0.,3.]]),np.ones(1),self.policy())

    def test_no_neighbors_in_batch(self):
        rng=np.random.default_rng(120)
        x=rng.normal(0,.1,(7,len(AXIS),124))
        self.assertTrue(np.array_equal(contrasts(x)[3],contrasts(x[3:4])[0]))


if __name__=='__main__':
    unittest.main()
