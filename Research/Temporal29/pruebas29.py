"""Pruebas sin pesos. Se comprueban el reloj, los pares, la mezcla y las abstenciones."""
import unittest
from copy import deepcopy

import numpy as np
import torch
from banco29 import design,deficit,envelope
from inverso29 import design as inverse,envelope as alternate
from aprender29 import paired_error
from doble29 import AXIS,shrink
from reloj29 import ideal
from leer29 import READERS,quantile,crossing
from calibrar29 import COLUMNS,OPTIONS,features,apply,interval,fit,predict,fixed
from cola29 import basis
from evaluar29 import bootstrap,compare,response
from integridad29 import admission


def inputs():
    return {**{k:np.full((3,4),5.+i*.30) for i,k in enumerate(READERS)},'curvas':np.array([6.1,6.3])}


def parameters():
    return dict(names=list(COLUMNS),weights=fixed('promedio'),simple=fixed('original'),factor=2.,family=3.)


def reading():
    return dict(combined=4.8,clean=5.3,prior=5.1,clipped=False)


class Cases(unittest.TestCase):
    def test_truth(self):
        for s in ('ritmos','lentos','camaras29'):
            for r in design(s):
                t=r['cfg']['t90']
                self.assertAlmostEqual(deficit(0.,r),1.)
                self.assertAlmostEqual(deficit(t,r),.1)
                self.assertGreater(deficit(t-.10,r),deficit(t+.10,r))

    def test_intervention(self):
        it=design('lentos')
        rows=[next(it) for _ in range(10)]
        self.assertEqual(len({r['noiseSeed'] for r in rows}),10)
        for t in (.3,1.,4.,8.):
            e=[envelope(t,r) for r in rows]
            self.assertEqual(len(set(v[1:] for v in e[1::2])),1)
            self.assertEqual(len(set(v[0] for v in e[:8:2])),4)
            for j in range(0,10,2):
                self.assertEqual(e[j][0],e[j+1][0])
                self.assertEqual(e[j][1:],(0.,0.))
            self.assertEqual(e[9][0],0.)

    def test_inverse(self):
        it=inverse()
        group=[next(it) for _ in range(8)]
        for a,b in zip(group[:4],group[4:],strict=True):
            self.assertEqual(a['cfg'],b['cfg'])
            self.assertNotEqual(a['rate'],b['rate'])
            self.assertAlmostEqual(alternate(4.,a)[0],alternate(4.,b)[0])
            self.assertNotEqual(alternate(4.,a)[1],alternate(4.,b)[1])

    def test_two_phases(self):
        from variable29 import design
        rates=set()
        for r in design():
            t=r['cfg']['t90']
            self.assertAlmostEqual(deficit(t,r),.1)
            rates.add((r['fast'],r['fraction']))
        self.assertEqual(len(rates),120)

    def test_shared_start(self):
        from evaluar_inicio29 import design,verify,group_by_scene
        groups=group_by_scene(list(design()))
        self.assertEqual(len(groups),144)
        for group in groups:
            verify(group)
        group=groups[0]
        group['comun2']['equal']=False
        self.assertRaises(ValueError,verify,group)

    def test_twins(self):
        from gemelos29 import experiment
        result=experiment(20)
        self.assertEqual(result['global']['mean'],.50)
        self.assertEqual(result['pulpejo']['tipMinusShaft'],.50)
        self.assertEqual(result['indistinguible']['alpha'],.50)

    def test_sensor(self):
        from sensor29 import design
        from evaluar_sensor29 import slopes
        from evaluar26 import group_by_scene
        groups=group_by_scene(list(design()))
        for g in groups:
            for row in g.values():
                row['p']=dict.fromkeys(('clean','combined','simple','time29','base','masa','rgb','doble',
                                        'yema','color','par','cola'),row['cfg']['t90'])
            for tag in ['fija0','local1','global0']:
                trio=[g[tag+str(k)] for k in range(3)]
                self.assertEqual(len(set(r['noiseSeed'] for r in trio)),1)
                self.assertEqual(len(set(deficit(3.,r) for r in trio)),1)
                self.assertEqual(len(set(deficit(6.,r) for r in trio)),3)
        groups[0]['fija00']['p'].pop('time29')
        result=slopes(groups,['fija0'])
        self.assertEqual(result['n'],47)
        self.assertEqual(result['fija0']['time29']['mean'],1.)

    def test_pair(self):
        index=torch.tensor([0,0,0,1,1])
        count=torch.tensor([3,2])
        t=torch.tensor([1.,4.,8.,6.,6.])
        self.assertAlmostEqual(float(paired_error(t+.5,t,index,count)),0.)
        self.assertGreater(float(paired_error(torch.ones_like(t)*5.,t,index,count)),0.)

    def test_clock(self):
        r=ideal()
        self.assertLess(r['slow']['max'],.004)
        t=torch.arange(201,dtype=torch.float32)/16.
        y=shrink(t[None,:,None])
        np.testing.assert_allclose(y[0,:,0].numpy(),AXIS)
        self.assertLessEqual(AXIS[-1],12.5)

    def test_distribution(self):
        t=torch.arange(1.,9.)
        p=torch.ones((2,8)).cumsum(1)/8
        np.testing.assert_allclose(quantile(p,t,.5),[4.5,4.5])
        a=crossing(1.-p,t,.5)
        np.testing.assert_allclose(a,[4.,4.])
        np.testing.assert_allclose(crossing(torch.ones_like(p),t,.5),[8.,8.])

    def test_profile(self):
        z=basis()
        np.testing.assert_allclose(z.mean(-1),0.,atol=1.e-8)
        np.testing.assert_allclose(np.linalg.norm(z,axis=-1),1.,atol=1.e-8)

    def test_reject(self):
        p={}
        apply(p,{},parameters())
        admission(p,{})
        self.assertEqual(interval(p,parameters()),(None,None))
        self.assertRaises(ValueError,admission,dict(time29=2.),{})
        self.assertRaises(ValueError,admission,dict(clean=3.,combined=2.),dict(clean=3.,combined=2.))

    def test_veto(self):
        p=dict(reading(),guardD=5.3)
        original=deepcopy(p)
        apply(p,inputs(),parameters())
        admission(p,original)
        self.assertIn('veto29',p)
        self.assertNotIn('strict29',p)
        self.assertNotIn('both29',p)
        self.assertLess(interval(p,parameters(),'family')[0],interval(p,parameters())[0])
        self.assertRaises(ValueError,admission,dict(p,strict29=6.),original)

    def test_reference(self):
        p=dict(reading(),clipped=True)
        x=inputs()
        first=features(p,x)
        for k,a in x.items():
            if k!='yema':
                a.fill(10.)
        p.update(combined=10.,prior=10.)
        for a,b in zip(first,features(p,x),strict=True):
            np.testing.assert_allclose(a,b)

    def test_missing(self):
        x=inputs()
        x['base'][0,0]=np.nan
        self.assertRaises(ValueError,features,reading(),x)
        self.assertRaises(ValueError,apply,reading(),inputs(),dict(parameters(),names=[]))

    def test_no_metadata(self):
        p=reading()
        q=dict(p,slot=3,control=True,group=2,t90=8.,camera='fija',key='alterada')
        for row in (p,q):
            apply(row,inputs(),parameters())
        self.assertEqual(p['time29'],q['time29'])

    def test_criterion(self):
        a=np.random.default_rng(71)
        y=a.uniform(1,9,66)
        g=np.arange(len(y))//3
        x=y[:,None]+a.normal(0,.45,(len(y),len(COLUMNS)))
        c=np.column_stack([np.ones(len(y)),np.tanh((x.mean(1)-4.8)/1.8)])
        for method in OPTIONS:
            b=fit(method,x,c,y,g)
            self.assertTrue(np.isfinite(predict(x,c,b)).all())
            if method!='simple':
                self.assertAlmostEqual(b[:-2].sum(),1.)
                self.assertGreaterEqual(min(b[:-2]),-1.e-6)
            if method=='sinCola':
                np.testing.assert_equal(b[-4:-2],0.)

    def test_pairs_and_cut(self):
        def example(t):
            return dict(cfg=dict(t90=t),series='lentos',control=False,p=dict(combined=t,clean=t+.5,time29=t))
        groups=[dict(a=example(6.),b=example(8.)),dict(a=example(6.2),b=example(8.2))]
        w=bootstrap(groups)
        self.assertTrue((w.sum(1)==2).all())
        delta=compare(groups,w,None,'clean')
        self.assertEqual(delta['gain'],4)
        self.assertEqual(delta['hitsPP'],100.)
        out=response(groups,w,[('a','b')])
        self.assertAlmostEqual(out['time29']['slope'],1.)
        self.assertAlmostEqual(out['clean']['mae'],0.)


if __name__=='__main__':
    torch.set_num_threads(1)
    unittest.main()
