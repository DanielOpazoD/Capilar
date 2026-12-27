from pathlib import Path
import unittest
from unittest.mock import patch
import numpy as np
import torch
from analizar31 import analyze
from reloj31 import represent
from evaluar31 import resampled_q,compare
from predecir31 import outputs
from formar31 import batches,loss
from elegir31 import get
from banco31 import NAMES,total


class Tests(unittest.TestCase):
    def test_no_mixture(self):
        x=np.random.default_rng(51).normal(0,.1,(5,104,124)).astype('f')
        x[:,:,-1]=1.
        np.testing.assert_array_equal(represent(x)[1],represent(x[1:2])[0])
        with self.assertRaises(ValueError):
            x[2,1,45]=np.nan
            represent(x)

    def test_quantiles(self):
        vals=np.array([7.,4.,9.,0.,10.,18.])
        w=np.array([[0,0,1,0,0,5],[0,0,1,0,0,0],[1,1,1,1,1,1],[3,1,1,5,1,2]])
        for q in (0.,.50,.95,1.):
            expected=[np.quantile(np.repeat(vals,r),q) for r in w]
            np.testing.assert_allclose(resampled_q(vals,w,q),expected)

    def test_short_video(self):
        with patch('analizar31.observe',return_value={'onset':1.1,'t':np.array([1.,9.99])}),patch('analizar31.pose'):
            result=analyze(Path('ejemplo'))
            self.assertIsNone(result['t90_s'])
            self.assertIsNone(result['intervalo_s'])
            self.assertEqual(result['retirada_s'],1.1)
            self.assertIn('Menos',result['motivo'])

    def test_keep_detection(self):
        p=dict(gate=np.array([False,True]),old=np.array([1.,3.]),rad30=np.ones(2),
               pareado=np.ones((2,5))*2.,escala=np.ones((2,5))*3.)
        result=outputs(p,dict(method='esperanza',new=.5,factor=1.3))
        self.assertIsNone(result[0])
        self.assertAlmostEqual(result[1]['t90_s'],2.75)
        self.assertEqual(outputs(dict(gate=np.zeros(3,bool)),{}),[None]*3)

    def test_selection_rejects_exam(self):
        with self.assertRaises(ValueError):
            get(Path('.'),Path('.'),'final31')

    def test_replicas(self):
        lookup=np.array([v//3 if v%3==0 else -1 for v in range(128)])
        count=0
        for src,idx,g,pair in batches([[i,i+1] for i in range(0,128,2)],np.random.default_rng(43),lookup,128):
            for a,c in pair:
                self.assertEqual(g[a],g[c])
                self.assertEqual(idx[a],idx[c])
                self.assertEqual(src[c],128+lookup[idx[a]])
                count+=1
        self.assertEqual(count,43)

    def test_only_extra_cost(self):
        z=torch.zeros(2,104,3)
        z[1,8,0]=10.
        args=(z,torch.ones(2),torch.ones(2,104),torch.zeros(2,dtype=torch.long),torch.tensor([False,False]),
              torch.tensor([[0,1]]))
        self.assertGreater(loss(*args,'pareado')[0].item(),loss(*args,'testigo')[0].item())
        z.zero_()
        self.assertEqual(loss(*args,'pareado')[0].item(),loss(*args,'testigo')[0].item())

    def test_strict_half(self):
        rows=[dict(group=('g',i),T=1.,old=1.5,main=1.499) for i in range(5)]
        self.assertEqual(compare(rows,'old','main')['gained'],5)
        self.assertEqual(sum(map(total,NAMES)),6116)


    def test_end_cannot_change_early_samples(self):
        from ventana31 import read_short
        t=np.arange(540)/20.
        x=np.zeros((len(t),16,9,3),dtype='uint8')
        x[50:56]=255
        x[57:]=65
        y=x.copy()
        y[380:]=210
        a,sa=read_short(t,x)
        c,sc=read_short(t,y)
        self.assertEqual(sa,sc)
        for l,r in zip(a,c,strict=True):
            np.testing.assert_array_equal(l,r)

    def test_unchanged_rest(self):
        from senal30 import features
        t=np.arange(3,241)/16.
        n=len(t)
        rng=np.random.default_rng(31205)
        raw=rng.uniform(65.,213.,(n,87,3))
        o=dict(t=t,aligned=raw[:,:25],central=raw[:,25:50],shaft=raw[:,50:86],
               background=raw[:,86],tip=np.array([43.,70.,12.]),
               xy=np.ones((n,2)),quality=np.ones(n))
        ref=np.median(np.log(raw[t>=t[-1]-1.4]/255.),axis=0)
        x=features(o)
        np.testing.assert_array_equal(x,features(o,reference=ref))
        z=features(o,reference=ref+.01)
        self.assertFalse(np.array_equal(x,z))
        np.testing.assert_array_equal(x[:,107:114],z[:,107:114])
        with self.assertRaises(ValueError):
            features(o,reference=np.zeros((86,3)))

    def test_two_windows(self):
        from adaptar31 import blend
        x=np.array([[2.,4.],[5.,1.],[8.,9.]])
        p=dict(x=x,short=x[:,0],long=x[:,1],sa=np.ones(3),sb=np.ones(3),ok=np.array([1,1,0],bool))
        model=('fijo',(np.zeros(0),np.ones(0),np.array([0.])))
        pred,_,w=blend(model,p)
        np.testing.assert_array_equal(w,[.5,.5,0.])
        np.testing.assert_array_equal(pred,[3.,3.,8.])

    def test_absent_recovery(self):
        from adaptar31 import predict
        with patch('adaptar31.observe',return_value=None):
            out=predict(None,None,(np.zeros(1),np.zeros(1),True,14.,1.,24.))
        self.assertIsNone(out['t90_s'])


if __name__=='__main__':
    unittest.main()
