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
from analizar35 import read,protect
from cruce35 import crossing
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

    def test_crossing(self):
        # Cruce interpolado a 9,4 s. No inferir un cruce dentro de un hueco.
        d=np.clip(.1+(9.4-AXIS)*.02,0,1)
        curves=dict(tejido=d,ritmo=d)
        self.assertAlmostEqual(crossing(np.ones_like(d),curves),9.4,places=5)
        for mask in (AXIS<9.,AXIS>10.,abs(AXIS-9.4)>.5,AXIS<0):
            self.assertIsNone(crossing(mask,curves))

    def test_window(self):
        for t in [12.,15.,18.,21.05,21.25]:
            r=dict(t90_s=4.,ultimo_dato_s=t)
            out=protect(r)
            self.assertEqual('t90_s' in out,t>=21.25)
            self.assertIn('t90_s',r)
        denied=dict(estado='sin cifra')
        self.assertIs(protect(denied),denied)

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

    def test_controls(self):
        with (ROOT/'examen.csv').open(encoding='utf-8-sig') as f:
            rows=list(csv.DictReader(f))
        with (ROOT/'destellos.csv').open(encoding='utf-8-sig') as f:
            rows+=list(csv.DictReader(f))
        controls=[r for r in rows if not float(r['T'])]
        self.assertEqual(len({r['key'] for r in controls}),1680)
        self.assertEqual(len({r['digest'] for r in controls}),1680)
        self.assertFalse([r for r in rows if r['final'] and not r['base']])
        mobile=[r for r in controls if float(r['sweep'])>0.]
        d=json.loads((ROOT/'destellos.json').read_text())['moviles']
        self.assertEqual(len(mobile),1200)
        self.assertEqual(sum(bool(r['base']) for r in mobile),d['old'])
        self.assertEqual(sum(bool(r['final']) for r in mobile),d['new'])
        self.assertFalse(d['alarms']['added'])
        shadow=json.loads((ROOT/'sombra.json').read_text())['all']
        self.assertEqual(sum(bool(r['final']) for r in controls),shadow['original']['fp'])
        self.assertLessEqual(shadow['alternate']['fp'],shadow['original']['fp'])
        for b in ('examen','reto','destellos'):
            for r in apply(gather(b),load()):
                if 'final' in r:
                    self.assertEqual(r['obs']['luz'][8],AXIS[-1])

    def test_cuts(self):
        c=json.loads((ROOT/'recorte.json').read_text())
        rows=[json.loads(r) for r in (ROOT/'recorte.jsonl').read_text().splitlines()]
        for m,k in ((-1,'antes'),(1,'despues')):
            sub=[r for r in rows if r['margin']==m]
            self.assertEqual(len({r['key'] for r in sub}),c['completo']['read'])
            self.assertEqual(sum(r['value'] is not None for r in sub),c[k]['read'])
            self.assertTrue(all(-.1<r['duration']-r['T']-m<1.e-6 for r in sub))
            self.assertEqual(c[k]['protected'],0)
        stats=json.loads((ROOT/'ventana.json').read_text())
        for k,v in stats.items():
            raw,safe=(v['byMode'][j] for j in ('raw','safe'))
            self.assertEqual((raw['n'],raw['controls']),(144,96))
            self.assertLessEqual(safe['fp'],raw['fp'])
            if k!='completo':
                self.assertEqual(safe['read']+safe['fp'],0)

    def test_tint(self):
        from formar_tinte35 import data
        from tinte35 import features
        with self.assertRaises(ValueError):
            data('luzPrueba')
        with np.load(ROOT/'campos/luzForma.npz') as f:
            x=f['x'][:3]
        np.testing.assert_array_equal(features(x)[0],features(x[:1])[0])
        with (ROOT/'color.csv').open(encoding='utf-8-sig') as f:
            rows=[r for r in csv.DictReader(f) if r['bank']=='luzPrueba']
        self.assertEqual(len({r['group'] for r in rows}),192)
        self.assertEqual(len({r['key'] for r in rows}),960)
        self.assertEqual(len([r for r in rows if not float(r['T'])]),384)
        self.assertFalse([r for r in rows if r['tinte'] and r['tinte']!=r['final']])
        d=json.loads((ROOT/'color.json').read_text())['validation']
        self.assertFalse(d['added'])
        self.assertEqual(d['overall']['tinte']['hits'],sum(bool(r['tinte']) and float(r['T'])>0 and
                         abs(float(r['tinte'])-float(r['T']))<.5 for r in rows))
        for keep in [True,False]:
            row=next((r for r in rows if r['final'] and bool(r['tinte'])==keep),None)
            if row:
                path=source('luzPrueba')/'clips'/(row['key']+'.mp4')
                result,_=read(path,tint_filter=True)
                if keep:
                    self.assertAlmostEqual(result['t90_s'],float(row['tinte']),places=4)
                else:
                    self.assertNotIn('t90_s',result)

    def test_replay(self):
        # La extracción compartida con el filtro posterior debe reproducir
        # exactamente las dos representaciones guardadas del examen original.
        for bank in ('examen','reto','destellos'):
            with np.load(ROOT/'campos'/(bank+'.npz')) as f:
                x=f['x']
            for mode in ('color','tejido'):
                with np.load(ROOT/'optica'/(bank+'-'+mode+'.npz')) as f:
                    saved=f['z']
                for i in range(0,len(x),32):
                    np.testing.assert_allclose(encode(x[i:i+32],mode),saved[i:i+32],rtol=1.e-6,atol=1.e-7)

    def test_pairs(self):
        d=json.loads((ROOT/'examen.json').read_text())
        for k,count in [('adyacentes',320),('independiente',320),('extremos',160),
                        ('reflejo',160),('ruido',160)]:
            self.assertEqual(d['pairs'][k]['base']['n'],count)
        v=json.loads((ROOT/'prefijos-examen.json').read_text())
        self.assertEqual(v['identical'],160)


if __name__=='__main__':
    unittest.main(verbosity=2)
