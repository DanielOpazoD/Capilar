"""Pruebas unitarias y de separación de regiones, sin cargar pesos ni videos."""
import unittest
from copy import deepcopy
import numpy as np
from sklearn.metrics import roc_auc_score
from laboratorio27 import sample
from limpiar28 import excess,adjust as clean
from recuperacion28 import design as final_design,envelope as last_envelope
from iluminacion28 import pair
from transferir28 import features
from selector28 import bounds
from contexto28 import apply,bounds as boundsB,LOCAL,TAGS
from transitorios28 import descriptor,adjust
from evaluar26 import performance
from evaluar_destellos28 import auc_differences
from banco28 import design,envelope,PAIRS
from replica28 import design as extra
from destellos28 import design as flashes,envelope as pulse


def estimate():
    return dict(shared=.7,pOnly=3.,sOnly=5.,combined=4.,adapted=4.87,scale28=.50)


class Tests(unittest.TestCase):
    def test_no_training_leak(self):
        self.assertEqual(set(LOCAL),{'aprende','interferencia','examen','reto','umbral','visibilidad'})
        for name,rows,n in [('ciego',design('ciego'),1920),('replica',extra('contraste28'),1920),
                            ('destellos',flashes('repuntes'),1008)]:
            with self.subTest(name=name):
                rows=list(rows)
                self.assertEqual(len({r['key'] for r in rows}),n)
                self.assertEqual(len({r['noiseSeed'] for r in rows}),n)
                self.assertEqual(len({r['cfg']['seed'] for r in rows}),n//(6 if name=='destellos' else 8))

    def test_matching(self):
        it=design('ciego')
        g={r['variant']:r for r in (next(it) for _ in range(8))}
        for t in [0.,.4,1.,3.,7.]:
            e={k:envelope(t,r) for k,r in g.items()}
            self.assertEqual(len({e[k][0] for k in PAIRS}),1)
            self.assertEqual(e['AA'][1],e['AB'][1])
            self.assertEqual(e['BB'][2],e['AB'][2])
            self.assertEqual(e['A0'][2],0.)
            self.assertEqual(e['00'][1:],(0.,0.))
            self.assertEqual(e['AA'][1:],e['AA_n'][1:])
            self.assertEqual(e['AB_n'][0],0.)
        r=g['AA']
        self.assertAlmostEqual(envelope(r['cfg']['t90'],r)[0]/r['strength'],.1,places=5)

    def test_pulses(self):
        it=flashes('repuntes')
        g={r['variant']:r for r in (next(it) for _ in range(6))}
        r=g['AA']
        self.assertEqual(r['lightA'],r['lightB'])
        t=r['bumpA']
        a,b=pulse(t,r),pulse(t,g['AB'])
        self.assertEqual(a[:2],b[:2])
        self.assertNotEqual(a[2],b[2])
        self.assertAlmostEqual(a[1]*r['rho'],a[2])
        self.assertEqual(pulse(t,g['AA_n'])[1:],a[1:])

    def test_reserved_row(self):
        a=sample(glare=3.,noise=.001)
        b=deepcopy(a)
        b['shaft'][:,27:]=255
        np.testing.assert_array_equal(features(a),features(b))
        np.testing.assert_array_equal(pair(a),pair(b))
        self.assertEqual(features(a).shape,(594,))
        self.assertEqual(pair(a).shape,(2,201,84))

    def test_regions(self):
        a=sample(glare=5.)
        b=deepcopy(a)
        b['shaft'][:]=0
        np.testing.assert_array_equal(pair(a)[0],pair(b)[0])
        self.assertGreater(np.max(abs(pair(a)[1]-pair(b)[1])),.01)
        self.assertEqual(features(b)[-11:-8].sum(),0.)
        c=deepcopy(a)
        c['aligned'][:]=0
        np.testing.assert_array_equal(pair(a)[1],pair(c)[1])

    def test_invalid(self):
        for a in (sample(end=5.),sample()):
            if len(a['t'])>100:
                a['aligned'][3,0,1]=np.nan
            self.assertRaises(ValueError,features,a)
        for v in [np.zeros(6),np.full(594,np.nan)]:
            self.assertRaises(ValueError,apply,estimate(),.4,v)
        self.assertRaises(ValueError,apply,estimate(),1.5,np.ones(594))
        self.assertRaises(ValueError,adjust,estimate(),[.5,.4,.4])

    def test_weight(self):
        p=estimate()
        apply(p,.75,np.ones(594))
        self.assertAlmostEqual(p['shaftWeight'],.75*.7)
        self.assertAlmostEqual(p['context'],.25*4.+.75*(3.+.7*2))
        for f,c in [(0.,.5),(1.,1.),(.25,0.)]:
            a=estimate()
            a['shared']=c
            apply(a,f,np.ones(594))
            self.assertAlmostEqual(a['context'],(1.-f)*4.+f*(3.+2.*c))
            self.assertAlmostEqual(sum(a[k] for k in ('baseWeight','pulpWeight','shaftWeight')),1.)

    def test_keep_rejections(self):
        p=dict(shared=.6)
        apply(p,.8,np.ones(594))
        adjust(p,[.4,.2,.4])
        self.assertFalse(any(k in p for k in [*TAGS,'guardB','transient']))
        self.assertEqual(boundsB(p,{}),(None,None))
        self.assertEqual(bounds(p,{}),(None,None))
        p=estimate()
        p['guarded']=4.87
        apply(p,.99,np.zeros(594))
        adjust(p,[0.,0.,1.])
        self.assertTrue(p['clipped'])
        self.assertEqual(p['transient'],3.)
        self.assertEqual(p['guardC'],3.)
        self.assertNotIn('strictC',p)
        self.assertEqual(boundsB(p,dict(factor=8.)),(0.,7.))

    def test_transient(self):
        x=descriptor(pair(sample(glare=7.))[None])
        self.assertEqual(x.shape,(1,648))
        self.assertTrue(np.isfinite(x).all())
        for v in [[1.,0.,0.],[0.,1.,0.],[0.,0.,1.]]:
            a=estimate()
            apply(a,.5,np.ones(594))
            adjust(a,v)
            self.assertEqual(a['transient'],[a['context'],a['onlyP'],a['onlyS']][v.index(1.)])

    def test_cut(self):
        vals=[dict(p=dict(value=v),cfg=dict(t90=3.),control=False) for v in (2.5,3.499,3.5)]
        vals.extend([dict(control=False,p={},cfg=dict(t90=3.)),dict(control=True,p=dict(value=4.))])
        r=performance(vals,'value')
        self.assertEqual([r[k] for k in ['n','read','hits','fp']],[4,3,1,1])

    def test_opening(self):
        t=np.arange(.20,12.2,.04)
        for v in [np.ones_like(t),np.exp(-.50*t),-np.exp(-.50*t)]:
            self.assertLess(np.max(excess(t,v[:,None,None])),1.e-6)
        v=np.exp(-.5*((t-4.)/.20)**2)
        self.assertGreater(np.max(excess(t,v[:,None,None])),.80)

    def test_blend(self):
        p=estimate()
        apply(p,.6,np.ones(594))
        adjust(p,[1.,0.,0.])
        clean(p,9.,10.)
        self.assertEqual(p['clean'],p['transient'])
        adjust(p,[0.,1.,0.])
        clean(p,2.,7.)
        self.assertAlmostEqual(p['clean'],.4*4.+.6*2.)
        self.assertNotIn('guardD',p)

    def test_quiet(self):
        self.assertEqual(len({r["noiseSeed"] for r in final_design()}),1440)
        it=final_design()
        g={r['variant']:r for r in (next(it) for _ in range(8))}
        r=g['AA']
        t=r['bumpA']
        a=last_envelope(t,r)
        b=last_envelope(t,g['continuo'])
        c=last_envelope(t,g['limpio'])
        self.assertEqual(a[0],b[0])
        self.assertEqual(a[0],c[0])
        self.assertGreater(a[1],b[1])
        self.assertEqual(c[1:],(0.,0.))

    def test_bootstrap(self):
        rng=np.random.default_rng(281)
        groups=[{k:dict(p=dict(shared=float(rng.random()),sharedC=float(rng.random()))) for k in PAIRS} for _ in range(5)]
        groups[1]['BA']['p']={}
        weights=np.array([[2,1,0,1,1],[0,1,2,2,0]])
        expected=[]
        for w in weights:
            rows=[(k,r['p']) for i,n in enumerate(w) for _ in range(n) for k,r in groups[i].items() if r['p']]
            auc=[roc_auc_score([k[0]==k[1] for k,p in rows],[p[key] for k,p in rows]) for key in ['shared','sharedC']]
            expected.append(auc[1]-auc[0])
        np.testing.assert_allclose(auc_differences(groups,weights),expected,atol=1.e-8)


if __name__=='__main__':
    unittest.main()
