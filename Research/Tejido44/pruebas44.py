"""Regresiones del lector, la métrica y los conjuntos de prueba."""
import csv
import json
from pathlib import Path
import unittest
import numpy as np
import torch
from analizar44 import read as analyze,inspect
from analizarC44 import config as fixed
from banco44 import ROOT,IDS,samples,design,curve
from examen44 import check,score
from estable44 import load
from optica44 import packet
from fija44 import BASE,infer
from politica44 import config,match,rapid,timeline,DONE
from piloto44 import develop
from red44 import infer as predict
from resumen44 import get,all_rows,OUT,report
from replica44 import SETS
from serie44 import HANDS


class TestLectura(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.cfg = config()
        cls.item = next((r,w,s,g) for r,w,s,g in develop() if w and w['clock'] and w['guard']
            and any(y['event'] and y['event']['branch']=='rápido' for y in timeline(s,w,g,cls.cfg)))
        cls.z = load('desarrollo',cls.item[0])

    def test_sellado(self):
        check()
        self.assertNotEqual(self.cfg['weights'],fixed()['weights'])
        self.assertEqual(self.cfg['prior'],fixed()['prior'])
        self.assertEqual(self.cfg['limit'],fixed()['limit'])

    def test_bancos(self):
        families = [*IDS.values(),*(v for k,v in SETS.items() if k not in IDS)]
        self.assertEqual(len(set().union(*map(set,families))),sum(map(len,families)))
        self.assertEqual(sum(map(len,families)),1780)
        for bank in ('breves','mixto'):
            for seed in IDS[bank]:
                cases = list(design(bank,seed))
                self.assertEqual(len({r['light_seconds'] for r in cases}),1)
                for r in cases:
                    self.assertNotEqual(r['duration'],r['light_seconds'])
                    if r['T']:
                        self.assertAlmostEqual(curve(r['T'],r),.1,places=6)
                    if r['group']=='parcial':
                        self.assertGreater(curve(40.,r),.1)

    def test_veto_de_reposo(self):
        z = self.z
        p = packet(z)
        altered = packet(dict(z,rest=np.clip(.75*z['rest'],.05,.95)))
        np.testing.assert_array_equal(p['f'],altered['f'])
        np.testing.assert_array_equal(p['mask'],altered['mask'])
        _,w,s,g = self.item
        self.assertFalse(any(o['event'] and o['event']['branch']=='rápido'
                             for o in timeline(s,w,{},self.cfg)))

    def test_mascara_de_futuro(self):
        p = packet(self.z)
        x = p['f'][None]
        mask = p['mask'][None].copy()
        mask[:,36:] = 0.
        y = x.copy()
        y[:,36:] = 1.
        np.testing.assert_array_equal(predict(x,mask),predict(y,mask))

    def test_mismo_dedo(self):
        _,w,s,g = self.item
        m = dict(w['m'],contact=[-200.,-200.])
        for x in s:
            self.assertFalse(match(m,x,x['m']['tick']))
        path = list(timeline(s,dict(w,m=m),g,self.cfg))
        self.assertFalse(any(v['event'] and v['event']['branch']=='rápido' for v in path))

    def test_perturbacion_color(self):
        z = self.z
        rgb = z['rgb'].copy()
        rgb[z['at']>z['m']['onset']+1.5,50:86,1] *= .82
        a,b = infer(z,17.),infer(dict(z,rgb=rgb),17.)
        self.assertTrue(a['clock'])
        self.assertEqual(a,b)

    def test_primer_cierre(self):
        _,w,s,g = self.item
        v = list(timeline(s,w,g,self.cfg))
        self.assertEqual(sum(bool(a['event']) for a in v),1)
        self.assertTrue(v[-1]['event'])
        self.assertTrue(v[-1]['event']['at']>v[-1]['event']['instant'])
        self.assertEqual(v[-1]['event']['branch'],'rápido')

    def test_rechazo_de_entrada(self):
        self.assertEqual(inspect(np.array([]),None,None,None),[])
        self.assertEqual(inspect(np.array([0.,9.,8.]),None,None,None),[])
        self.assertNotIn('t90_s',analyze(ROOT/'archivo-no-existente'))

    def test_prematuro(self):
        def one(T,at,t):
            return score(dict(T=T,start=5.),[dict(event=dict(t90=t,at=at),at=at,state=DONE,reason='x')])
        self.assertTrue(one(None,9.,3.)['fp'])
        self.assertTrue(one(3.,7.,3.)['early'])
        self.assertFalse(one(3.,7.,3.)['ok'])
        self.assertTrue(one(3.,8.,3.)['hit'])
        self.assertFalse(one(3.,8.,3.50)['hit'])


class TestExamen(unittest.TestCase):
    def test_recortes(self):
        for filename,base,pairs in [('comprobacion',ROOT,450),('comprobacion2',ROOT,450),
                ('comprobacion44',BASE,180),('comprobacionC',BASE,180),('comprobacionS',ROOT,120),
                ('original4',ROOT,120),('fija4',ROOT,120)]:
            r = get(filename,base)
            self.assertFalse(any(r['failed'].values()))
            self.assertEqual(pairs,r['pairs'])
            self.assertFalse(r['traces'])

    def test_recuento(self):
        a,b,c = all_rows()
        self.assertEqual([len(s) for s in (a,b,c)],[1140,1140,540])
        self.assertEqual(len({r['seed'] for r in a+b+c}),900)
        last = get('seguridad')
        self.assertEqual(len(last),360)
        self.assertEqual({r['seed'] for r in last},set(range(1448001,1448121)))
        for row in last:
            p = row['predictions']['44S']['value']
            if p and p['branch']!='rápido':
                self.assertEqual(row['predictions']['43']['value'],p)
        for group,n in [(a,510),(b,510),(c,180)]:
            for m in ('41C','43','44'):
                p = report(group,m)
                self.assertEqual(p['positive'],n)
                self.assertEqual(p['fp']+p['abstain']+p['accepted'],len(group))
                self.assertLessEqual(p['hits']+p['large'],p['accepted'])
                self.assertLessEqual(p['limits']['4.5'][1],p['hits'])
        with (OUT/'Mediciones44.csv').open(encoding='utf-8-sig') as f:
            self.assertEqual(len(list(csv.DictReader(f))),sum(len(r['predictions']) for r in a+b+c+get('seguridad')))

    def test_deriva(self):
        self.assertEqual(get('reto')['prefix']['worst'],0.)
        self.assertEqual(get('resultados',BASE)['44C']['attack']['over3'],0)
        self.assertGreater(get('espacial')['paired'],0)
