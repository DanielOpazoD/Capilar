"""Pruebas funcionales, físicas y de integridad de Capilar 45."""
import csv
from collections import Counter
import json
from pathlib import Path
import unittest
import numpy as np
import torch
from analizar45 import inspect,read
from banco45 import ROOT,BANK,curve,load_track
from doble45 import candidate,evidence
from examenE45 import check
from examenB45 import isolated
from red45 import pair,predict
from optica45 import photo
from patron45 import map_views
from politica45 import config,proposal,decide,veto
from residuo45 import reference,residual
from resumen45 import get,OUT,dataset,outcomes
from sellar45 import partition

BANKS = ('brusca','gradual','umbral','replica','final')


class TestModel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.cfg = config()
        cls.rows = dataset('umbral')
        cls.r = next(r for r in cls.rows if r['predictions']['45D']['ok'])
        cls.z = load_track(ROOT/'umbral'/'estable'/(cls.r['key']+'.npz'))
        cls.p = photo(cls.z)
        cls.sample = next(s for s in get('pliegues') if any(proposal(v,cls.cfg) for v in s['views']))

    def test_seals(self):
        check()
        self.assertEqual(partition(),self.cfg['hands'])
        self.assertEqual(len(self.cfg['input']['weights']),6)

    def test_antisymmetry(self):
        x = self.p['x'][self.p['mask']][:10]
        y = np.roll(x,3,axis=0)
        a,b = pair(x,y),pair(y,x)
        np.testing.assert_allclose(a[:,0],-b[:,0],atol=2.e-6)
        np.testing.assert_allclose(a[:,1],b[:,1],atol=2.e-6)
        np.testing.assert_allclose(pair(y,y)[:,0],0.,atol=1.e-7)

    def test_future(self):
        p = self.p
        mask = p['mask'][None].copy()
        mask[:,31:] = False
        x = p['x'][None]
        y = x.copy()
        y[:,31:] = -9.
        a,b = predict(x,mask),predict(y,mask)
        np.testing.assert_allclose(a[mask],b[mask],atol=1.e-7)

    def test_rest_isolated(self):
        other = dict(self.z,rest=self.z['rest']*.7)
        np.testing.assert_array_equal(self.p['x'],photo(other)['x'])
        np.testing.assert_array_equal(map_views(self.z),map_views(other))
        v = next(v for v in self.sample['views'] if proposal(v,self.cfg))
        empty = dict(v,veto=None)
        self.assertEqual(proposal(v,self.cfg),proposal(empty,self.cfg))
        self.assertTrue(veto(empty,self.cfg['rest']))
        self.assertIsNone(decide(None,[empty],self.cfg))
        self.assertIsNone(candidate(None,self.sample['views'],{k:v for k,v in self.z.items() if k!='rest'})[0])

    def test_veto_prefix(self):
        z = self.z
        at = self.r['predictions']['45D']['value']['at']
        value = residual(reference(z),at)
        self.assertIsNotNone(value)
        altered = z['rgb'].copy()
        altered[z['at']>at+1.e-7] = .99
        self.assertEqual(value,residual(reference(dict(z,rgb=altered)),at))

    def test_no_identity_no_confirmation(self):
        v = next(v for v in self.sample['views'] if proposal(v,self.cfg))
        for k,x in [('loc',1.),('onset',.3),('amp',.001),('p',.1),('support',.4)]:
            bad = dict(v,data=dict(v['data'],**{k:x}))
            self.assertIsNone(proposal(bad,self.cfg))
            self.assertFalse(evidence(bad))

    def test_invalid_inputs(self):
        self.assertEqual(inspect(np.asarray([0.,8.,7.]),None,None,None),[])
        self.assertEqual(inspect(np.asarray([0.,1.]),None,None,None),[])
        self.assertNotIn('t90_s',read(ROOT/'ausente.mp4'))

    def test_crossing_and_wait(self):
        r = dict(T=12.,start=4.)
        e = dict(at=21.,t90=12.5,interval=1.,branch='test')
        x = isolated(e,r)
        self.assertTrue(x['ok'])
        self.assertFalse(x['hit'])
        a = [dict(r,predictions={'m':x})]
        self.assertEqual(outcomes(a,'m',5)['accepted'],0)
        self.assertEqual(outcomes(a,'m',10)['accepted'],1)
        self.assertTrue(isolated(dict(e,at=15),r)['early'])
        self.assertTrue(isolated(e,dict(r,T=None))['fp'])


class TestExam(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary = get('Resultados45')
        cls.all = {k:dataset(k) for k in BANKS}

    def test_new_hands(self):
        ids = set()
        files = set()
        for k,n in zip(BANKS,(96,96,96,192,192),strict=True):
            rows = self.all[k]
            seeds = {r['seed'] for r in rows}
            self.assertEqual(len(seeds),n)
            self.assertFalse(seeds&ids)
            ids.update(seeds)
            for r in rows:
                self.assertNotIn(r['key'],files)
                files.add(r['key'])
        self.assertEqual(len(files),1728)

    def test_truth(self):
        for bank,rows in self.all.items():
            count = Counter()
            for r in rows:
                t = r['T']
                if t is not None:
                    self.assertAlmostEqual(float(curve(t,r)),.10,places=6)
                    self.assertGreater(float(curve(t-.01,r)),.10)
                if r['group'] in ('frontera','parcial'):
                    count[round(100*(1.-r['level']))]+=1
                    self.assertAlmostEqual(float(curve(34.,r)),r['level'])
                    self.assertEqual(t is None,r['level']>.10)
            self.assertEqual(set(count),{88,89,90,91})
            self.assertEqual(len(set(count.values())),1)

    def test_pairs_and_replay(self):
        for bank in BANKS:
            z = self.summary[bank]
            p = z['prefix']
            self.assertTrue(p['same']==p['n']==p['decisions'])
            self.assertEqual(p['early'],0)
            for m,x in z['audit'].items():
                self.assertEqual(x['n'],sum(bool(r['predictions'][m]['value']) for r in self.all[bank]))
                for k in ('matches','shortened','tail'):
                    self.assertEqual(x[k],x['n'])
                self.assertLess(x['max_t'],1.e-4)

    def test_consensus(self):
        from consenso45 import event,model
        from politica45 import observations
        from entradas45 import prior_seq
        for r in self.all['final']:
            e = r['predictions']['45E']['value']
            if not e:
                continue
            inp = get('final/entradas/'+r['key'])
            z = load_track(ROOT/'final'/'estable'/(r['key']+'.npz'))
            views = observations(prior_seq('final',r),inp)
            old = r['predictions']['44']['value']
            now = [v for v in views if v['at']<=e['at']]
            self.assertEqual(event(old,now,z),e)
            self.assertIsNone(event(old,now,{k:v for k,v in z.items() if k!='rest'}))
            if e.get('proposed') is not None:
                self.assertLess(e['proposed'],e['at'])
            self.assertGreater(e['interval'],0.)

    def test_counts(self):
        for bank in BANKS:
            sub = self.summary[bank]
            for m,z in sub['metrics']['total'].items():
                self.assertEqual(z['fp'],z['negative_fp']+z['early'])
                self.assertEqual(z['n'],z['positive']+z['negative'])
                self.assertLessEqual(z['hits'],z['accepted'])
                waits = [v[m]['accepted'] for v in sub['windows'].values()]
                self.assertEqual(sorted(waits),waits)
                self.assertEqual(sum(sub['pairs']['frontera'][m].values()),sub['metrics']['parcial'][m]['n'])
            if bank!='brusca':
                for r in self.all[bank]:
                    a,b = [r['predictions'][m] for m in ('45','45B')]
                    for k in ('ok','early','fp','late'):
                        self.assertEqual(a[k],b[k])

    def test_files(self):
        with (OUT/'Mediciones45.csv').open(encoding='utf-8-sig') as f:
            rows = list(csv.DictReader(f,delimiter=';'))
        expected = sum(len(v['predictions']) for bank in BANKS for v in self.all[bank])
        self.assertEqual(len(rows),expected)
        self.assertEqual(len({(s['archivo'],s['motor']) for s in rows}),len(rows))
        self.assertNotIn('__DATA__',(OUT/'Capilar45.html').read_text())
        self.assertEqual(len(list((OUT/'ejemplos').glob('*.mp4'))),16)


if __name__=='__main__':
    unittest.main()
