import unittest
import tempfile
from pathlib import Path
import numpy as np
from lector import estimate, linear
from fisica import encode
from puntuar23 import summary, load, NEW
from capas import separate


class Reader(unittest.TestCase):
    def setUp(self):
        self.t = np.arange(.2,15.,1/24)
        self.ref = np.ones((len(self.t),3))*[.52,.24,.17]
        self.rgb = np.tile(self.ref[:,None,:],(1,9,1))

    def test_response(self):
        x = np.linspace(0,1,1024)
        np.testing.assert_allclose(linear(255*encode(x)),x,atol=1.e-7)

    def test_no_signal(self):
        wb = 1+np.exp(-self.t[:,None]/1.6)*np.array([.18,.65,.73])
        result = estimate(self.t,255*encode(self.rgb*wb[:,None,:]),255*encode(self.ref*wb))
        self.assertNotIn('trial90',result)
        self.assertEqual(result['reason'],'contraste')

    def test_common_gain_and_clock(self):
        for T in (1.8,3.,5.5):
            gain = 1+.34*np.exp(-self.t[:,None]/.7)
            signal = np.exp((10**(-self.t[:,None,None]/T))*[.11,.52,.46])
            z = estimate(self.t,255*encode(self.rgb*signal*gain[:,None,:]),255*encode(self.ref*gain))
            self.assertAlmostEqual(z['trial90'],T,places=3)

    def test_incomplete(self):
        self.assertEqual(estimate(self.t[:60],self.rgb[:60],self.ref[:60])['reason'],'tiempo')
        self.assertEqual(estimate(self.t+1,self.rgb,self.ref)['reason'],'tiempo')

    def test_optical_reference(self):
        res = separate(dict(t90=4, pitch=0,roll=0,neighbor=True,pigment=.12,sat=.88,shape=1.))
        self.assertAlmostEqual(res['blood'],4,places=5)
        self.assertLess(res['linear'],res['srgb'])
        self.assertLess(res['srgb'],res['visible'])

    def test_cutoff_and_controls(self):
        cases = [dict(cfg=dict(t90=3,control=False),trial90=x) for x in (3.5,2.51,None)]
        cases.append(dict(cfg=dict(control=True),trial90=.9))
        r = summary(cases,NEW)
        self.assertEqual([r[k] for k in ('total','read','hit','false')],[3,2,1,1])

    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root/'truth.jsonl').write_text('{"key":"xx"}\n'*2)
            with self.assertRaises(ValueError):
                load(root,2)


if __name__=='__main__':
    unittest.main()
