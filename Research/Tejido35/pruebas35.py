"""Pruebas del motor y de los denominadores. Ningún umbral se aprende aquí."""
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import numpy as np
import torch

from simular35 import design,SETS,deficit
from campos35 import grid,AXIS,ROOT,source,TRAIN
from laboratorio35 import manifest,rows,gather
from decidir35 import load,predict,signals
from evaluar35 import apply,report
from analizar35 import read
from formar35 import examples
from optica35 import encode,spectral
from predecir35 import score


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)

    def test_simulator(self):
        for name,(start,n) in SETS.items():
            for s in range(start,start+n):
                m={r['kind']:r for r in design(s,name)}
                for r in m.values():
                    if r['T']:
                        v=deficit(np.linspace(0,r['T']*1.3,261),r)
                        self.assertAlmostEqual(v[200],.1,places=6)
                        self.assertTrue((np.diff(v)<=1.e-6).all())
                    else:
                        self.assertTrue((deficit(AXIS,r)==0.).all())
                if 'a' in m:
                    z=np.linspace(0,m['a']['knot'],80)
                    for k in ('b','c'):
                        np.testing.assert_allclose(deficit(z,m['a']),deficit(z,m[k]))
                    self.assertLess(m['a']['T'],m['b']['T'])
                    self.assertLess(m['b']['T'],m['c']['T'])
                    for kind,param in [('ruido','noise'),('sinFoco','sweep')]:
                        self.assertNotEqual(m['b'][param],m[kind][param])
                        for key in set(m['b'])-{'key','kind','replica',param}:
                            self.assertEqual(m['b'][key],m[kind][key])

    def test_separation(self):
        seeds=set()
        keys=set()
        hashes=set()
        for bank in SETS:
            start,n=SETS[bank]
            families={r['seed'] for r in manifest(bank).values()}
            self.assertEqual(families,set(range(start,start+n)))
            self.assertFalse(families&seeds)
            seeds.update(families)
        for bank in (*TRAIN,*[b for b in SETS if b not in TRAIN]):
            with np.load(ROOT/'campos'/(bank+'.npz')) as f:
                a,b=set(f['keys']),set(f['hashes'])
            self.assertFalse(keys&a or hashes&b)
            keys.update(a)
            hashes.update(b)
        for bank in set(SETS)-set(TRAIN):
            with self.assertRaises(ValueError):
                examples(bank,'color')

    def test_specular(self):
        # Una luz aditiva blanca en RGB lineal debe dar mucho menos componente
        # de tejido que una perturbación de absorción con idéntico cambio verde.
        base=np.broadcast_to(np.array([.34,.15,.09]),(1,1,50,3))
        amount=np.linspace(0.,.04,40)[None,:,None,None]
        mask=np.ones((1,40,1))
        a=spectral(base+amount,base,mask,mask)
        b=spectral(base+amount*base*[.14,1,1]/.15,base,mask,mask)
        self.assertLess(abs(a[0]).mean(),abs(b[0]).mean()*.08)
        self.assertGreater(abs(a[1]).mean(),abs(b[1]).mean()*5.)

    def test_time(self):
        with self.assertRaises(ValueError):
            grid(dict(t=np.arange(9)))
        self.assertEqual(len(AXIS),106)
        self.assertAlmostEqual(float(AXIS[-1]),21.25)
        with np.load(ROOT/'campos/elige.npz') as f:
            x=f['x'][:2]
        y=x.copy()
        y[:,AXIS>14.,:261]=.8
        self.assertTrue((x!=y).any())
        for b in ('color','tejido'):
            np.testing.assert_allclose(encode(x,b,14.),encode(y,b,14.),atol=1.e-6)
            self.assertTrue(np.isfinite(encode(x,b)).all())

    def test_mask(self):
        with np.load(ROOT/'campos/elige.npz') as f:
            x=f['x'][:2]
        x[:,:,:261]=1.
        z,d=encode(x,diagnostics=True)
        self.assertTrue(np.isfinite(z).all())
        self.assertTrue((d['support']==0.).all())

    def test_veto(self):
        p=load()
        with np.load(ROOT/'campos/elige.npz') as f:
            x=f['x'][:3]
        obs,stats=score(x)
        q=dict(**obs,luz=stats,base=np.ones(3)*4.,stable=np.ones(3)*4.,radius=np.ones(3),
               admit=np.array([False,True,True]))
        for k in ('tejido','ritmo'):
            q[k][1,:,1]=-50.
        q['luz'][1,:2]=.3
        q['luz'][2,8]=.001
        y=predict(q,p)
        self.assertFalse(y['admit'].any())
        self.assertTrue(y['glare'][1])
        self.assertFalse(y['support'][2])

    def test_file(self):
        use=apply(gather('elige'),load())
        r=next(r for r in use if 'final' in r and not r['rep'])
        path=source('elige')/'clips'/(r['key']+'.mp4')
        with TemporaryDirectory() as folder:
            anon=Path(folder)/'anonimo.mp4'
            anon.write_bytes(path.read_bytes())
            result,trace=read(anon,True)
        self.assertAlmostEqual(result['t90_s'],r['final'],places=4)
        self.assertAlmostEqual(result['retirada_s'],r['onset'])
        self.assertAlmostEqual(result['fin_s']-result['retirada_s'],result['t90_s'])
        self.assertAlmostEqual(result['intervalo_simulado_s'][1]-result['t90_s'],r['radius'],places=4)
        self.assertEqual(len(trace['optical']['seen']),len(AXIS))
        self.assertEqual(trace['t_desde_retirada_s'],AXIS.tolist())
        self.assertNotIn('t90_s',read(anon)[0])
        ctrl=next(s for s in use if not s['T'] and 'obs' in s and 'final' not in s)
        self.assertNotIn('t90_s',read(source('elige')/'clips'/(ctrl['key']+'.mp4'))[0])

    def test_counts(self):
        d=json.loads((ROOT/'examen.json').read_text())
        with (ROOT/'examen.csv').open(encoding='utf-8-sig') as f:
            allrows=list(csv.DictReader(f))
        self.assertEqual(len(allrows),2400)
        self.assertFalse([r for r in allrows if r['final'] and not r['base']])
        primary=[r for r in allrows if r['rep']=='False']
        self.assertEqual(len([r for r in primary if not float(r['T'])]),1120)
        for label,filt in [('overall',primary),('slow',[r for r in primary if float(r['T'])>=6.])]:
            for method,stats in d[label].items():
                positive=[r for r in filt if float(r['T'])>0]
                errors=[abs(float(r[method])-float(r['T'])) for r in positive if r[method]]
                self.assertEqual(len(positive),stats['n'])
                self.assertEqual(len(errors),stats['read'])
                self.assertEqual(sum(e<.5 for e in errors),stats['hits'])
                self.assertAlmostEqual(np.mean(errors),stats['mae'])
                self.assertEqual(sum(not float(r['T']) and bool(r[method]) for r in filt),stats['fp'])
        self.assertEqual(d['overall']['final']['n'],960)
        self.assertFalse(d['alarms']['added'])

    def test_pairs(self):
        d=json.loads((ROOT/'examen.json').read_text())
        for k,count in [('adyacentes',320),('independiente',320),('extremos',160),
                        ('reflejo',160),('ruido',160)]:
            self.assertEqual(d['pairs'][k]['base']['n'],count)
        v=json.loads((ROOT/'prefijos-examen.json').read_text())
        self.assertEqual(v['identical'],160)


if __name__=='__main__':
    unittest.main(verbosity=2)
