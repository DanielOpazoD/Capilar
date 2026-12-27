import unittest
from types import SimpleNamespace
import math

from datos import score
from modelo import calibrate,conformal,infer
from series import verify,design
from refuerzo import extra


def constant(n):
    return dict(offset=0,trees=[[[-1,0,0,0,n]]])


def case():
    return SimpleNamespace(raw={'state':'estable'},x=[0,1/120]+41*[0],stable=True,
                           t=4,ref=4,base=(2.,6.),lab={'t90':'4.12'},seed=1)


class TestModel(unittest.TestCase):
    def test_seeds(self):
        self.assertEqual(len(verify()),3200)
        self.assertEqual(len(extra()),600)
        pairs={}
        for _,_,a in design('reflejos'):
            pairs.setdefault(a.seed,[]).append(a)
        self.assertEqual(len(pairs),240)
        for a,b in pairs.values():
            self.assertEqual({a.spot,b.spot},{'ninguno','fijo'})
            self.assertEqual((a.duration,a.recording,a.lag,a.motion,a.operator,a.site),
                             (b.duration,b.recording,b.lag,b.motion,b.operator,b.site))

    def test_prediction_without_labels(self):
        s=case()
        m=dict(lower=constant(-.05),upper=constant(.1),optics=constant(.1),
               threshold=.1,stable=1.,uncertain=2.)
        y=infer(m,s)
        self.assertFalse(y['light'])
        s.lab={'t90':'80','operator':'inexistente'}
        s.ref=80
        self.assertEqual(infer(m,s),y)
        self.assertAlmostEqual(y['hi'],4*math.exp(.1))
        m['threshold']=0
        self.assertEqual((infer(m,s)['lo'],infer(m,s)['hi']),s.base)
        s.raw['state']='no_alcanzada'
        self.assertNotIn('hi',infer(m,s))
        s.x[1]=1/300
        self.assertIsNone(infer(m,s))
        s.x=None
        self.assertIsNone(infer(m,s))

    def test_multiplier_and_loss(self):
        self.assertEqual(conformal(range(1,100),.96),96)
        with self.assertRaises(ValueError):conformal([1,2],.96)
        with self.assertRaises(ValueError):calibrate({},[case(),case()])
        self.assertEqual(score((2,4),3),2)
        self.assertEqual(score((2,4),1.5),22)
        self.assertEqual(score((2,4),4.5),22)


if __name__=='__main__':unittest.main()
