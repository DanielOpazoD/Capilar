"""Invariantes de simulación, separación, admisión e inferencia. Sin aprender umbrales."""
import csv
import json
import tempfile
import unittest
from pathlib import Path
import numpy as np
import torch
from analizar34 import read
from datos34 import DEV,EXAM,HISTORY,metadata,arrays
from decidir34 import load,predict
from evaluar34 import infer_bank
from recuperar34 import attach
from rejilla34 import ROOT,grid,source
from red34 import infer,ARMS
from simular34 import design,deficit,SETS
from formar34 import TRAIN,targets
from predecir34 import weights


class Pilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)
        cls.rows=infer_bank('seleccion',load())
        cls.base=next(r for r in cls.rows if 'base' in r and not r['rep'])
        cls.path=source('seleccion')/'clips'

    def test_physics(self):
        for bank,(start,n) in SETS.items():
            if bank=='gemelos':
                continue
            for seed in range(start,start+n):
                rows=list(design(seed,bank))
                for r in rows:
                    if r['T']:
                        t=r['T']
                        d=deficit(np.linspace(0,t*1.2,241),r)
                        self.assertTrue((np.diff(d)<=1.e-6).all())
                        self.assertAlmostEqual(d[200],.1,places=5)
                    else:
                        self.assertTrue((deficit(np.arange(15),r)==0).all())
                if rows[-1]['replica']:
                    for a,b in [(2,10),(5,11)]:
                        self.assertNotEqual(rows[a]['noise'],rows[b]['noise'])
                        for k in set(rows[a])-{'noise','replica','key'}:
                            self.assertEqual(rows[a][k],rows[b][k])
                    axis=np.linspace(0,rows[4]['knot'],50)
                    np.testing.assert_allclose(deficit(axis,rows[4]),deficit(axis,rows[5]))

    def test_separation(self):
        banks=(*TRAIN,*DEV,'calibracion',*EXAM,'transferencia','examen','reto','lento','confirma',*HISTORY)
        keys=set()
        hashes=set()
        families=set()
        if (ROOT/'replica.json').exists():
            banks+=('gemelos','replica','adversos')
        for bank in banks:
            data=metadata(bank)
            h={r['digest'] for r in data}
            ids={r['key'] for r in data}
            self.assertEqual(len(h),len(data))
            self.assertFalse(h & hashes)
            self.assertFalse(ids & keys)
            keys.update(ids)
            hashes.update(h)
            if bank in SETS and bank!='gemelos':
                group={r['group'] for r in data}
                self.assertFalse(families & group)
                families.update(group)
        for name in (*DEV,*EXAM,'replica','adversos','transferencia'):
            with self.assertRaises(ValueError):
                targets(name,None,None,None)

    def test_physical_clock(self):
        with np.load(ROOT/'trazas/seleccion'/(self.base['key']+'.npz')) as f:
            o=dict(f)
        x=grid(o)
        np.testing.assert_allclose(x[:,-1],np.linspace(.30,13.70,72))
        valid=o['t']<=14.000001
        for k in ('a','t','xy','quality'):
            o[k]=o[k][valid]
        np.testing.assert_array_equal(grid(o),x)
        with self.assertRaises(ValueError):
            grid(dict(o,t=o['t'][:18]))

    def test_attention(self):
        with np.load(ROOT/'trazas/seleccion'/(self.base['key']+'.npz')) as f:
            x=grid(f)[None]
        for arm in ARMS:
            self.assertEqual(weights(arm),load()['weights'][arm])
            _,a=infer(x,arm,attention=True)
            np.testing.assert_allclose(a.sum(2),1.,atol=2.e-6)
            self.assertTrue((a>0.).all())
            if arm=='fijo':
                self.assertLess(np.max(a.std(1)),1.e-6)
            if arm=='mapa':
                self.assertGreater(np.max(a.std(1)),1.e-4)

    def test_common(self):
        # Cambiar nombre y ubicación. El lector desconoce el manifiesto de la escena.
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'video.mp4'
            path.write_bytes((self.path/(self.base['key']+'.mp4')).read_bytes())
            result,att=read(path,attention=True)
        self.assertEqual(result['via'],'común')
        self.assertAlmostEqual(result['t90_s'],self.base['comun'],places=4)
        self.assertAlmostEqual(result['fin_s']-result['retirada_s'],result['t90_s'])
        self.assertEqual(np.shape(att['pesos']),(72,5,5))

    def test_rescue(self):
        r=next(r for r in self.rows if 'senal' in r)
        path=self.path/(r['key']+'.mp4')
        self.assertNotIn('t90_s',read(path)[0])
        result,_=read(path,rescue=True)
        self.assertEqual(result['via'],'señal')
        self.assertAlmostEqual(result['t90_s'],r['senal'],places=4)

    def test_edge(self):
        a=attach(metadata('seleccion'),'seleccion')
        q,x,_=arrays(a)
        ans=predict(q,x,load(),renewed=True)
        i=np.flatnonzero(ans['admit'])[0]
        path=self.path/(a[i]['key']+'.mp4')
        self.assertNotIn('t90_s',read(path,rescue=True)[0])
        result,_=read(path,rescue=True,contour=True)
        self.assertEqual(result['via'],'contorno')
        self.assertAlmostEqual(result['t90_s'],ans['value'][i],places=4)

    def test_abstain(self):
        control=next(r for r in self.rows if not r['T'] and not r['reason'])
        for path in [self.path/(control['key']+'.mp4'),self.path/'inexistente.mp4']:
            self.assertNotIn('t90_s',read(path,rescue=True,contour=True)[0])
        with tempfile.NamedTemporaryFile(suffix='.mp4') as f:
            self.assertNotIn('t90_s',read(f.name)[0])

    def test_comparison(self):
        path=self.path/(self.base['key']+'.mp4')
        result,_=read(path,contrast=True)
        self.assertAlmostEqual(result['comparacion']['mapa_s'],self.base['mapa'],places=4)
        self.assertGreater(result['comparacion']['estable_s'],0.)
        self.assertAlmostEqual(result['t90_s'],self.base['comun'],places=4)
        self.assertNotIn('intervalo_simulado_s',result['comparacion'])

    def test_early_motion(self):
        a=attach(metadata('calibracion'),'calibracion')
        controls=[r for r in a if r['group']==630076 and not r['T']]
        q,x,_=arrays(controls)
        self.assertFalse(predict(q,x,load(),renewed=True)['admit'].any())
        q['timing'][:]=True
        self.assertEqual(predict(q,x,load(),renewed=True)['admit'].sum(),2)

    def test_frozen_result(self):
        # Control de regresión sobre las dos decisiones que se registraron antes de medir.
        for name,k in [('principal','total'),('replica','estable')]:
            path=ROOT/(name+'.json')
            if not path.exists() and name=='replica':
                continue
            d=json.loads(path.read_text())
            a=d['overall']['base']
            b=d['overall'][k]
            self.assertGreater(b['read'],a['read'])
            self.assertGreater(b['hits'],a['hits'])
            self.assertLess(b['mae'],a['mae'])
            self.assertLessEqual(b['fp'],a['fp'])
            with (ROOT/(name+'.csv')).open(encoding='utf-8-sig') as f:
                controls=[r for r in csv.DictReader(f) if not float(r['T'])]
            self.assertFalse({r['key'] for r in controls if r[k] and not r['base']})

    def test_site_audit(self):
        primary=json.loads((ROOT/'principal.json').read_text())
        site=json.loads((ROOT/'sitio.json').read_text())
        att=json.loads((ROOT/'atencion.json').read_text())
        self.assertEqual(site['prefijos'],192)
        self.assertEqual(site['total']['n'],primary['overall']['total']['read'])
        self.assertEqual(site['total']['center'],site['total']['n'])
        self.assertEqual(site['total']['neighbor'],0)
        self.assertEqual(att['n'],site['total']['n'])
        for k in ('uniforme','fijo','mapa'):
            self.assertLessEqual(att[k]['high'],att[k]['target'])
            self.assertLessEqual(att[k]['target']+att[k]['neighbor'],1.00001)

    def test_scores(self):
        for name in ('principal','anterior','historico','transferencia','lentos','finos','replica'):
            if name=='replica' and not (ROOT/'replica.json').is_file():
                continue
            d=json.loads((ROOT/(name+'.json')).read_text())
            with (ROOT/(name+'.csv')).open(encoding='utf-8-sig') as f:
                rows=[r for r in csv.DictReader(f) if r['rep']=='False']
            for k,m in d['overall'].items():
                a=[r for r in rows if float(r['T']) and r[k]]
                b=[r for r in rows if not float(r['T']) and r[k]]
                self.assertEqual((len(a),len(b)),(m['read'],m['fp']))
                self.assertEqual(m['hits'],sum(abs(float(r[k])-float(r['T']))<.5 for r in a))
            self.assertFalse(d['addedAlarms'])


if __name__=='__main__':
    unittest.main(verbosity=2)
