"""Controles de aislamiento y de las hipótesis de la rama física conjunta."""
import unittest
import numpy as np
from conjunto27 import FIT,CHECK,SELECT,analyze,components,source_basis
from gemelos27 import twin,TYPES
from laboratorio27 import sample


class Tests(unittest.TestCase):
    def test_columns(self):
        for a,b in [(FIT,CHECK),(FIT,SELECT),(CHECK,SELECT)]:
            self.assertGreaterEqual(np.min(abs(a[:,None]%9-b[None,:]%9)),2)

    def test_heldout(self):
        a,_=twin(64,'ambos')
        b=dict(a,shaft=a['shaft'].copy())
        b['shaft'][:,CHECK]*=1.+.1*np.sin(a['t'][:,None,None]*4)
        for smooth in [False,True]:
            x,y=analyze(a,smooth),analyze(b,smooth)
            self.assertNotEqual(x.pop('held'),y.pop('held'))
            self.assertEqual(x,y)

    def test_twin(self):
        cases=[twin(30,k,0.) for k in TYPES]
        for o,r in cases:
            self.assertEqual(r['cfg'],cases[0][1]['cfg'])
            self.assertEqual(r['gamma'],cases[0][1]['gamma'])
            np.testing.assert_array_equal(o['t'],cases[0][0]['t'])
        # Iluminantes con idéntico verde de entrada, color diferente.
        a,b=cases[-2][0],cases[-1][0]
        np.testing.assert_allclose(a['aligned'][:,:,1],b['aligned'][:,:,1])
        self.assertFalse(np.allclose(a['aligned'][:,:,0],b['aligned'][:,:,0]))

    def test_rank(self):
        t=np.arange(160)*.08
        first=(np.exp(-t[:,None])*np.array([1.,2.,1.])).ravel()
        second=(np.exp(-t[:,None])*np.array([2.,1.,1.])).ravel()
        q,k,_=source_basis(first[:,None],first[:,None],np.empty((len(first),0)))
        self.assertEqual(k,1)
        self.assertLess(np.linalg.norm(first-q@(q.T@first)),1.e-10)
        self.assertGreater(np.linalg.norm(second-q@(q.T@second)),.1)

    def test_flat(self):
        for smooth in [False,True]:
            self.assertNotIn('joint',analyze(sample(t90=None),smooth))
            self.assertNotIn('joint',analyze(sample(end=5.),smooth))
            o=sample()
            o['aligned'].fill(255.)
            self.assertNotIn('joint',analyze(o,smooth))
            self.assertTrue(np.isfinite(components(o,smooth)['z']).all())


if __name__=='__main__':
    unittest.main()
