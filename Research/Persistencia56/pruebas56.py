"""Pruebas rápidas del lector instalado. No requieren el banco de entrenamiento."""
import json,unittest
import numpy as np
from banco56 import HERE,OUT,pool_init
from registro55 import sample
from respaldo56 import SPLIT
from reflejo56 import encode,monotone
from examen56 import sealed
from leer56 import checked

class Reader(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pool_init()

    def test_sello(self):
        record = json.loads((HERE/'datos/Resultados.json').read_text())
        self.assertEqual(record['sello'],sealed())
        self.assertEqual(record['eleccion'],'56')
        self.assertFalse(record['conjunto']['nuevos'])

    def test_parches_separados(self):
        a,b = SPLIT
        self.assertFalse(np.any(a.any(0)&b.any(0)))
        for m in (a,b):
            np.testing.assert_allclose(m.sum(1),1.)
        self.assertEqual(sorted([int(m.any(0).sum()) for m in SPLIT]),[12,13])

    def test_prefijo(self):
        t = np.arange(0.,10.,1/30)
        rng = np.random.default_rng(56)
        z = dict(m=dict(at=2.,onset=0.,radius=10.),at=t,delta=np.zeros((len(t),2)),
                 spread=np.zeros_like(t),support=np.ones_like(t),
                 rgb=rng.uniform(.23,.73,(len(t),86,3)),rest=rng.random((86,3)))
        def measure():
            a,b = sample(z,6.)
            return encode(a[None],b[None])
        before = measure()
        z['rest'][:] = np.nan
        z['rgb'][t>6.001] = np.nan
        z['delta'][t>6.001] = np.nan
        np.testing.assert_array_equal(before,measure())
        self.assertIsNone(sample(z,10.2))
        z['rgb'][:]=.52
        self.assertTrue(np.isfinite(measure()).all())
        z['support'][:]=0.
        self.assertIsNone(sample(z,6.))

    def test_isotonia(self):
        x = np.array([[.8,.7,.9,.2,.1]],dtype='f')
        w = np.array([[1.,1.,.01,1.,1.]])
        fitted = monotone(x,w)
        self.assertTrue(np.all(np.diff(fitted)<=0.))
        self.assertLess(float(fitted[0,1]),.71)

    def test_ejemplo(self):
        text = checked(OUT/'Ejemplo-simulado.mp4')
        self.assertIn('3,26 s',text)
        self.assertIn('9,80 s',text)

if __name__=='__main__':
    unittest.main()
