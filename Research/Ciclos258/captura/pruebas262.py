"""Controles sintéticos de formato, independencia de regiones y sincronía."""
import copy
import unittest

import numpy as np

from auditar262 import pairs, contrasts, tracked
from parejas262 import analyze, GEOMETRY


def make():
    green = []
    frames = []
    for i in range(32):
        t = round(i*1e6/30)
        vals = [120+i, 120, 120, 120, 120, 115+i/3, 115]
        green.append(dict(us=t, green=vals))
        frames.append(dict(us=t, colors=[dict(g=v,b=60,r=160,greenHigh=0,redHigh=0,greenLow=0)
                                         for v in vals]))
    direct = copy.deepcopy(frames)
    for f in direct:
        f.update(settings=dict(exposureLocked=True, whiteBalanceLocked=True, focusLocked=True,
                               exposureSeconds=.02, greenGain=1, redGain=1.3, blueGain=2,
                               lens=.6, iso=90))
    return (dict(version=256, width=1080, height=1920, pixelsPerRegion=1521, maximumOffsetUS=0,
                 unlocked=0, gaps=0, cameraDrops=0, direct=direct,decoded=frames,
                 regions=[dict(name=k,dx=x,dy=y) for k,x,y in GEOMETRY]),
            dict(schema="external-green-v1", synchronized=True, calibrated=True, frames=green))


class Audit(unittest.TestCase):
    def test_clean(self):
        d, r = make()
        out = analyze(d,r)
        self.assertEqual(out["reference"]["matched"],32)
        for channel, score in out["paired"].items():
            self.assertEqual(score["mae"],0, channel)
        self.assertGreater(out["paired"]["centroAnillo"]["informative"],0)

    def test_clock(self):
        d,_ = make()
        d["decoded"][8]["us"]+=4001
        d["maximumOffsetUS"]=4001
        self.assertRaises(ValueError, analyze, d)
        self.assertEqual(pairs(np.arange(8)/30), [(0,7)])
        self.assertIn((1,8),pairs(np.arange(9)/30))
        self.assertIn((0,8),pairs(np.arange(9)*.03125))
        self.assertFalse(pairs(np.array([0,.05,.10,.151,.2,.25])))

    def test_reference(self):
        d,r = make()
        r["calibrated"]=False
        self.assertRaises(ValueError, analyze,d,r)
        r["calibrated"]=True
        for row in r["frames"]:
            row["us"]+=4001
        self.assertRaises(ValueError, analyze,d,r)

    def test_pair_integrity(self):
        d,_=make()
        d["direct"].pop()
        self.assertRaises(ValueError, analyze,d)
        d,_=make()
        d["regions"][0]["dx"]=.1
        self.assertRaises(ValueError, analyze,d)

    def test_independent(self):
        d,r=make()
        for j,f in enumerate(d["decoded"]):
            f["colors"][0]["g"]=120-j
            f["colors"][5]["g"]=115
        out=analyze(d,r)
        self.assertGreater(out["paired"]["centroAnillo"]["reversals"],0)
        self.assertEqual(out["paired"]["cercaLejos"]["reversals"],0)
        self.assertGreater(out["paired"]["cercaLejos"]["losses"],0)
        self.assertEqual(out["paired"]["anilloLejos"]["mae"],0)
        self.assertGreater(out["reference"]["decoded"]["centroAnillo"]["mae"],0)
        self.assertEqual(out["reference"]["direct"]["centroAnillo"]["mae"],0)

    def test_support(self):
        d,_=make()
        d["direct"][14]["colors"][1]["greenHigh"]=77
        a=analyze(d)
        self.assertLess(a["paired"]["centroAnillo"]["n"],a["paired"]["cercaLejos"]["n"])
        d["direct"][13]["settings"]["exposureLocked"]=False
        d["unlocked"]=1
        a=analyze(d)
        self.assertLess(a["lockedWindows"],a["windows"])

    def test_invariance(self):
        y = np.full((1,16,4,7),120.)
        y[0,:,1,0] += np.arange(16)
        obs = dict(pts=np.arange(16)[None]/30,signals=y,pixelError=np.zeros((1,16)))
        report = tracked(obs)
        self.assertEqual(report["centroAnillo"]["better"],1)
        self.assertEqual(report["centroAnillo"]["adaptive"],0)
        self.assertEqual(report["cercaLejos"]["fixed"],0)
        y[0,:,2] = np.nan
        self.assertEqual(tracked(obs)["centro"]["valid"],0)

    def test_independent_visibility(self):
        g = np.array([[100,100,100,100,100,105,np.nan]])
        result = contrasts(g)[0]
        self.assertEqual(result[2],0)
        self.assertTrue(np.isnan(result[6]))

    def test_green(self):
        self.assertRaises(ValueError, contrasts, np.zeros((10,7)))
        self.assertRaises(ValueError, contrasts, np.ones((10,6)))
        self.assertTrue(np.allclose(contrasts([[120,60,120,120,240,110,110]])[0,[2,6]],0))


if __name__ == "__main__":
    unittest.main()
