"""Contratos de diseño, integridad del vídeo, óptica y abstención."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import unittest
import numpy as np
import torch
import banco26,luces26,nulos26,replica26
from evaluar26 import read,performance,contrasts,group_by_scene,join,COUNTS
from resultados26 import calibration,bounds
from entrenar26 import targets
from espectral26 import opponent
from duracion26 import interpolate
from red26 import sample,integrate,TIMES
from campo26 import valid
from lector26 import combine
from confirmar26 import decide
import camaras26,sensores26,desafio26,cruzados26
from relojes26 import slope,corr_stats
from auditoria26 import guard
from respuesta26 import tone
from tonos26 import merge
from contraste26 import amplitude
from evidencia26 import rescue
from protegido25 import protected


class Contratos(unittest.TestCase):
    def test_disjuntos(self):
        seen=set()
        for s,(n,m) in COUNTS.items():
            if s=='cruzados':
                rows=list(cruzados26.design())
            elif s in ('camaras','sensores','auditoria'):
                rows=list({'camaras':camaras26,'sensores':sensores26,'auditoria':desafio26}[s].design())
            elif s in ('contraste','umbral'):
                rows=list(nulos26.design(s))
            elif s=='replica':
                rows=list(replica26.design())
            elif s=='luces':
                rows=list(luces26.design())
            else:
                rows=list(banco26.scenes(s))
            self.assertEqual(len(rows),m)
            self.assertEqual(len({r['key'] for r in rows}),m)
            seeds={r['cfg']['seed'] for r in rows}
            self.assertFalse(seeds&seen)
            self.assertEqual(len(seeds),n)
            seen|=seeds

    def test_ejes(self):
        for group in group_by_scene(replica26.design()):
            a,b,c,d=[group[n] for n in ('rapido','lento','otroRapido','otroLento')]
            for key in ('source','rate','camera','strength','stress'):
                self.assertTrue(all(v[key]==a[key] for v in (b,c,d)))
            self.assertEqual(a['cfg'],b['cfg'])
            self.assertEqual(c['cfg'],d['cfg'])
            self.assertEqual(a['gloss'],c['gloss'])
            self.assertEqual(b['gloss'],d['gloss'])
            self.assertNotEqual(a['cfg']['t90'],c['cfg']['t90'])
            self.assertLess(a['gloss'],b['gloss'])
            self.assertEqual(banco26.envelope(2.,a)[0],banco26.envelope(2.,b)[0])
            self.assertEqual(banco26.envelope(2.,a)[1],banco26.envelope(2.,c)[1])
            self.assertAlmostEqual(banco26.envelope(a['cfg']['t90'],a)[0],.1*a['strength'])
            for n in ('nuloRapido','nuloLento','nuloMixto'):
                self.assertEqual(banco26.envelope(2.,group[n])[0],0.)

    def test_una_duracion(self):
        for g in group_by_scene(luces26.design()):
            self.assertEqual(len(g),5)
            self.assertEqual(len({v['cfg']['t90'] for v in g.values()}),1)
            self.assertEqual(len({v['cfg']['shape'] for v in g.values()}),1)
            self.assertEqual(len({v['strength'] for v in g.values()}),1)

    def test_objetivo(self):
        o=targets(torch.tensor([3.]),torch.tensor([3.,3.,3.,0.]),torch.tensor([0.,.85,1.7,1.]))
        np.testing.assert_allclose(o[:,0,1],[.1,.1,.1,0],atol=1e-6)
        np.testing.assert_allclose(o[:,0,0],[.5,.5,.5,0])

    def test_oponente(self):
        a,b=np.random.default_rng(91).uniform(size=(2,12,13))
        z=np.stack([a+b,a,a-b],axis=-1)
        np.testing.assert_allclose(opponent(z),0.,atol=1e-12)
        np.testing.assert_allclose(opponent(z+[0,.13,0]),.13,atol=1e-12)

    def test_familias(self):
        z=torch.tensor([1.,1.,2.,3.])
        np.testing.assert_array_equal(interpolate(z[:,None,None],z[:,None]==z[None,:]).ravel(),z)

    def test_reloj(self):
        x=torch.arange(201.).view(1,-1,1)/16.
        t=torch.tensor(TIMES)
        out=sample(x,t,torch.tensor([1.20]))
        np.testing.assert_allclose(out.ravel(),t/1.2,rtol=1e-5)
        self.assertAlmostEqual(float(integrate(torch.zeros(1,len(t),2),t)[0]),10.25/2,places=5)

    def test_apoyo(self):
        self.assertTrue(valid(dict(t=np.linspace(.2,10.,36))))
        for t in [np.linspace(.2,9.99,36),np.linspace(.9,11.,36),np.r_[np.linspace(.2,10,35),9.],
                  np.r_[np.linspace(.2,10,35),11.],np.r_[np.linspace(.2,10,35),np.nan]]:
            self.assertFalse(valid(dict(t=t)))
        obs=dict(baseline=2.,t=np.linspace(.2,12,64),aligned=np.full((64,25,3),128.))
        self.assertEqual(protected(obs,None,None)['reason'],'amplitud')

    def test_puertas(self):
        net=dict(net=1.,spread=.1)
        self.assertNotIn('value',combine(net,None,1.,.92))
        self.assertNotIn('extended',combine(net,None,.92,.92))
        self.assertIn('extended',combine(net,None,.921,.92))
        self.assertNotIn('candidate',decide(combine(net,None),net))
        self.assertNotIn('candidate',decide(combine(net,6.97),net))
        self.assertAlmostEqual(decide(combine(net,1.),net)['candidate'],1.)

    def test_estricto(self):
        rows=[dict(cfg=dict(t90=2.),control=False,p=dict(a=y)) for y in (None,2.5,2.4999)]
        rows.append(dict(control=True,p=dict(a=0.)))
        score=performance(rows,'a')
        self.assertEqual([score[k] for k in ('n','read','hits','fp')],[3,2,1,1])

    def test_intervalo(self):
        rows=[dict(control=False,p=dict(value=1.,scale=1.),cfg=dict(t90=i+1)) for i in range(19)]
        self.assertEqual(calibration(rows),dict(n=19,rank=18,factor=17.))
        self.assertEqual(bounds(rows[0]['p'],2.),(0.,3.))
        with self.assertRaises(ValueError):
            calibration(rows[:4])

    def test_veto(self):
        p=dict(tone=3.,spread=.2,net=3.,chromatic=.91)
        self.assertFalse(guard(p,.91))
        self.assertEqual(guard(p,.86)['safe'],3.)
        self.assertFalse(guard(dict(p,chromatic=np.nan),.86))
        self.assertFalse(guard(dict(p,tone=None),.86))

    def test_rescate(self):
        p=dict(net=2.,old=None,chromatic=.97)
        self.assertIsNone(merge(p,2.,2.5,2.,.90))
        self.assertIsNone(merge(dict(p,old=6.),2.,2.,2.,.90))
        self.assertIsNone(rescue(p,{},dict(net=2.5),1.,.9,1.,.9))
        self.assertIsNone(rescue(p,{},dict(net=2.),1.,.9,.9,.9))
        self.assertEqual(rescue(p,{},dict(net=2.),1.,.9,1.,.9),2.)
        self.assertFalse(amplitude(dict(t=np.linspace(0,12,128),aligned=np.full((128,25,3),130.))))

    def test_gris(self):
        gray=np.repeat(np.arange(256)[:,None],3,axis=1)
        out=tone(gray)
        self.assertTrue(np.all(np.isfinite(out)))
        self.assertTrue(np.all(np.diff(out,axis=0)>=0))
        self.assertEqual(np.ptp(out,axis=1).max(),0.)
        self.assertTrue(np.all((out>=0)&(out<=255)))

    def test_pares_de_camara(self):
        data=list(camaras26.design())
        for first,second in zip(data[::2],data[1::2]):
            self.assertEqual({k for k in first if first[k]!=second[k]},{'camera','key'})

    def test_nulos_extra(self):
        for r in desafio26.design():
            if r['control']:
                for t in (0.,.5,3.4,6.,12.):
                    self.assertEqual(desafio26.light(t,r)[0],0.)

    def test_cruces(self):
        rows=list(cruzados26.design())
        self.assertEqual(len(set(r['noiseSeed'] for r in rows)),1680)
        for g in group_by_scene(rows):
            self.assertEqual(g['ab']['gloss'],g['ba']['cfg']['t90'])
            self.assertEqual(g['ab']['cfg']['t90'],g['ba']['gloss'])
            self.assertEqual(g['ab']['cfg'],g['limpio']['cfg'])
            for x,y in [('ab','ceroB'),('ba','ceroA')]:
                u=cruzados26.light(1.,g[x])
                v=cruzados26.light(1.,g[y])
                self.assertAlmostEqual(u[1],v[1])
                self.assertEqual(v[0],0.)
                self.assertAlmostEqual(cruzados26.light(g[x]['gloss'],g[x])[1],.1)

    def test_pendientes(self):
        rows=list(cruzados26.design())
        for r in rows:
            r['p']=dict(a=r['cfg']['t90'],b=r['gloss'])
        groups=group_by_scene(rows)
        weights=np.ones((3,len(groups)))
        self.assertEqual(slope(groups,'a',weights)['params'],[0.,1.,0.])
        self.assertEqual(slope(groups,'b',weights)['params'],[0.,0.,1.])
        self.assertEqual(corr_stats(groups,'b',weights)['pearson'],1.)

    def test_integridad(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            d=root/'calibrar'
            (d/'clips').mkdir(parents=True)
            rows=[]
            for i in range(96):
                path=d/'clips'/f'{i}.mp4'
                path.write_bytes(str(i).encode())
                rows.append(json.dumps(dict(key=str(i),hash=hashlib.sha256(path.read_bytes()).hexdigest())))
            for f in ('truth.jsonl','pred.jsonl'):
                (d/f).write_text('\n'.join(rows))
            self.assertEqual(len(join(root,'calibrar')),96)
            path.write_bytes(b'*')
            with self.assertRaises(ValueError):
                join(root,'calibrar')
            (d/'pred.jsonl').write_text('\n'.join(rows[:-1]+[rows[0]]))
            with self.assertRaises(ValueError):
                read(d/'pred.jsonl',96)


if __name__=='__main__':
    unittest.main()
