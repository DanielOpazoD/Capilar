import unittest
import numpy as np
from espectral24 import project
from confirmar24 import design
from banco24 import design as original
from evidencia24 import evidence
from mezcla24 import features


class Additional(unittest.TestCase):
    def test_orthogonal(self):
        for q in (.71,1.,1.43):
            b = np.linspace(.0,.26,21)
            for shine in (.0,.13,.34):
                x = np.column_stack([.25*b+shine,b+q*shine])
                estimated,spec = project(x,q)
                np.testing.assert_allclose(estimated,b,atol=1e-12)
                np.testing.assert_allclose(spec,shine,atol=1e-12)

    def test_continuous(self):
        rows = list(design())
        self.assertEqual(len({r['cfg']['t90'] for r in rows}),72)
        self.assertEqual(len({r['group'] for r in rows}),72)
        self.assertFalse({r['key'] for r in rows}&{r['key'] for r in original('prueba')})
        self.assertTrue(all(r['cfg']['t90']==r['light']['duration'] for r in rows if r['condition']=='igual'))

    def test_no_truth(self):
        obs = dict(t=np.arange(.2,14,.05),aligned=np.full((276,25,3),120.),
                   background=np.full((276,3),60.),shaft=np.full((276,36,3),108.))
        before = evidence(obs)
        obs.update(control=True,camera='other',t90=8.,seed=1352)
        np.testing.assert_equal(before,evidence(obs))

    def test_no_time(self):
        x = np.random.default_rng(72).uniform(.15,.75,(20,25,3))
        zeros = np.zeros((20,1,3))
        np.testing.assert_allclose(features(x,x[-1],zeros)[::-1],features(x[::-1],x[-1],zeros))


if __name__=='__main__':
    unittest.main()
