"""Pruebas de separación entre señal, referencias, tiempos y etiquetas."""
import unittest
import numpy as np
from laboratorio27 import sample
from optica27 import decompose,encode,center,FIT,CHECK
from perfil27 import diagnostic,restricted,cross_reference
from escenas27 import design,light,SETS
import interferencia27
from combinar27 import INPUTS,decision,bounds
from evaluar26 import group_by_scene,performance


class Tests(unittest.TestCase):
    def test_design(self):
        all_seeds=set()
        for s,(_,n,m) in SETS.items():
            rows=list(interferencia27.design() if s=='interferencia' else design(s))
            self.assertEqual(len(rows),n*m)
            self.assertEqual(len(set(r['noiseSeed'] for r in rows)),n*m)
            seeds={r['cfg']['seed'] for r in rows}
            self.assertEqual(len(seeds),n)
            self.assertFalse(seeds&all_seeds)
            all_seeds|=seeds

    def test_crossed(self):
        for g in group_by_scene(design('examen')):
            for a,b in [('ab','ba'),('ba','ab')]:
                self.assertEqual(g[a]['cfg']['t90'],g[b]['gloss'])
                r=g[a]
                self.assertAlmostEqual(light(r['cfg']['t90'],r)[0],.1*r['strength'])
                self.assertAlmostEqual(light(r['gloss'],r)[1],.1)
            for k in ('ceroA','ceroB','ceroLocal'):
                self.assertEqual(light(2.,g[k])[0],0.)
            self.assertAlmostEqual(light(2.,g['ab'])[1],light(2.,g['ceroB'])[1])
            self.assertEqual(g['limpio']['cfg'],g['ab']['cfg'])

    def test_interference(self):
        for g in group_by_scene(interferencia27.design()):
            for s in ['limpio','falange','punta']:
                a,b=map(lambda key:interferencia27.light(1.,g[key]),[s,'nulo'+s.capitalize()])
                self.assertEqual(b[0],0.)
                self.assertEqual(a[1:],b[1:])
                self.assertNotEqual(a[0],0.)

    def test_separate(self):
        self.assertFalse(set(CHECK)&set(FIT))
        a=sample(glare=5.)
        b=dict(a,shaft=a['shaft'].copy())
        b['shaft'][:,CHECK]*=1.+.12*np.sin(a['t']*2.)[:,None,None]
        s=decompose(a); z=decompose(b)
        np.testing.assert_array_equal(encode(s),encode(z))
        self.assertNotEqual(cross_reference(a,s),cross_reference(b,z))

    def test_no_reference(self):
        a=sample()
        b=dict(a,shaft=np.ones_like(a['shaft'])*74)
        b['shaft'][:40,:,0]+=27
        np.testing.assert_array_equal(encode(decompose(a,False)),encode(decompose(b,False)))
        self.assertFalse(np.allclose(encode(decompose(a)),encode(decompose(b))))

    def test_gain(self):
        a=decompose(sample())
        b=decompose(sample(gain=.11))
        np.testing.assert_allclose(a['y'],b['y'],atol=1.e-12)
        self.assertAlmostEqual(diagnostic(a),diagnostic(b),places=4)

    def test_scale(self):
        for k in [.8,1.25,2.]:
            obs=sample()
            obs['t']*=k
            self.assertAlmostEqual(diagnostic(decompose(obs)),3*k,delta=.02*3*k)

    def test_gamma(self):
        for gamma in [.75,1.,1.35]:
            self.assertAlmostEqual(restricted(decompose(sample(gamma=gamma)))['optical'],3.,delta=.05)

    def test_concurrent(self):
        for shine in [.75,3.,9.]:
            self.assertAlmostEqual(restricted(decompose(sample(glare=shine)))['optical'],3.,delta=.10)

    def test_local(self):
        a=sample(t90=None,glare=5.,kind='local')
        self.assertNotIn('optical',restricted(decompose(a)))
        self.assertAlmostEqual(restricted(decompose(sample(glare=6.,kind='local')))['optical'],3.,delta=.1)

    def test_truncated(self):
        for end in [10.1,12.,15.]:
            for shape in [.85,1.]:
                for t in [5.,6.,7.4]:
                    self.assertAlmostEqual(diagnostic(decompose(sample(t,shape,end=end))),t,delta=.15)

    def test_invalid(self):
        obs=sample(end=6.)
        with self.assertRaises(ValueError):
            decompose(obs)
        obs=sample()
        obs['aligned'][5,0,1]=np.nan
        with self.assertRaises(ValueError):
            decompose(obs)

    def test_flat(self):
        flat=sample(t90=None)
        self.assertIsNone(diagnostic(decompose(flat)))
        self.assertNotIn('optical',restricted(decompose(flat)))
        self.assertNotIn('optical',restricted(decompose(sample(kind='permuted'))))

    def test_all_clipped(self):
        o=sample()
        o['shaft'].fill(255.)
        o['aligned'].fill(255.)
        self.assertTrue(np.isfinite(encode(decompose(o))).all())
        self.assertNotIn('optical',restricted(decompose(o)))

    def test_threshold(self):
        params=dict(mix={k:[0,1]+[0]*(len(v)-1) for k,v in INPUTS.items()},
                    factor=1.5,limit=.90,temporal=.92,color=.92)
        p=decision(dict(dual=2.,x=2.,prior=2.,plain=2.,spread=.1),params)
        self.assertEqual(p['combined'],2.)
        np.testing.assert_allclose(bounds(p,params),[1.4,2.6])
        v=dict(amplitude=True,support=.91,score=.94,chromatic=.95,xRaw=2.,priorRaw=2.,net=2.1)
        self.assertNotIn('combined',decision(dict(v),params))
        self.assertIn('expanded',decision(dict(v),params))
        for change in [dict(score=.92),dict(net=2.5),dict(support=.90),dict(old=3.),dict(amplitude=False)]:
            self.assertNotIn('expanded',decision(dict(v,**change),params))

    def test_strict(self):
        r=[dict(control=False,p=dict(c=t),cfg=dict(t90=2.)) for t in [1.5,2.49,2.5,None]]
        r.append(dict(control=True,p=dict(c=1.)))
        p=performance(r,'c')
        self.assertEqual([p[k] for k in ['n','read','hits','fp']],[4,3,1,1])


if __name__=='__main__':
    unittest.main()
