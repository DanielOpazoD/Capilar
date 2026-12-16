"""Comprobar los límites de información, los cortes de MP4 y el informe por archivo."""
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import torch
import numpy as np
import causal36
from observar36 import ROOT,decode
from escenarios36 import LABELS,STUDY,seeds,load as source
from datos36 import TRAIN,examples,AXIS,view
from inferir36 import score
from politica36 import load,strict,decision
from referencia36 import cut
from analizar36 import read
from secuencia36 import agree,scan
from probar_secuencia36 import SEEDS
from adicionales36 import STRESS
from evaluar36 import primary


def obj(name):
    return json.loads((ROOT/(name+'.json')).read_text())


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)
        with (ROOT/'resultado.csv').open(encoding='utf-8-sig') as f:
            cls.rows=list(csv.DictReader(f))
        cls.trial=obj('resultado')
        cls.policy=load()
        with np.load(ROOT/'elige/datos'/(source('elige',860001)[0]['key']+'.npz')) as f:
            cls.x=f['matrices']
        if not len(cls.x):
            with np.load(next(p for p in (ROOT/'elige/datos').glob('*.npz')
                              if len(np.load(p)['matrices']))) as f:
                cls.x=f['matrices']

    def test_partition(self):
        known=set()
        for name in [*STUDY,'demora','estres','serie']:
            with self.assertRaises(ValueError):
                examples(name)
        for group in [seeds('elige'),seeds('examen'),SEEDS,STRESS]:
            self.assertFalse(known.intersection(group))
            known.update(group)
        self.assertEqual(obj('integridad')['examen']['strata'],[80]*4)

    def test_future_ignored(self):
        a=self.x[-1:]
        b=a.copy()
        b[:,AXIS>2.25,:264]=.75
        for x,y in zip(view(a,2.25),view(b,2.25),strict=True):
            np.testing.assert_allclose(x,y,rtol=0,atol=1.e-6)

    def test_causal(self):
        a=self.x[-1:]
        b=a.copy()
        b[:,AXIS>3.25,:264]=.75
        x=causal36.features(a)
        y=causal36.features(b)
        mask=AXIS<=3.25
        np.testing.assert_array_equal(x[:,mask],y[:,mask])
        net,mu,sd=causal36.model(causal36.SEEDS[0])
        with torch.inference_mode():
            def run(z):
                return net(((torch.from_numpy(z)-mu)/sd).clamp(-6.,6.))
            for v,w in zip(run(x),run(y),strict=True):
                torch.testing.assert_close(v[:,mask],w[:,mask])

    def test_batch(self):
        a=self.x[-1:]
        out=score(a)
        both=score(np.vstack([a,self.x[:1]]))
        for k in out:
            self.assertAlmostEqual(float(out[k][0]),float(both[k][0]),delta=.0001)

    def test_filters(self):
        good=dict(time=2.,history=2.,old=2.,end=5.,signal=9.,std=.35,witness=8.,passed=3.,
                  crossed=4.,future=.002,steady=2.,plateau=2.)
        y=decision(good,self.policy)
        self.assertTrue(strict(good,y))
        for edit in [dict(witness=-2.),dict(signal=1.),dict(future=.25),dict(steady=-7.),
                     dict(end=1.),dict(history=5.),dict(reason='sin identidad')]:
            self.assertNotIn('final',decision(dict(good,**edit),self.policy))
        for edit in [dict(plateau=-.5),dict(steady=-.5),dict(end=2.3)]:
            q=dict(good,**edit)
            self.assertFalse(strict(q,decision(q,self.policy)))

    def test_stop(self):
        r=dict(second=7,point=[43,50],radius_px=11.,t90_s=3.,retirada_s=2.)
        s=dict(r,second=8)
        self.assertTrue(agree(r,s))
        self.assertFalse(agree(None,s))
        for edit in [dict(second=9),dict(point=[49,50]),dict(t90_s=3.26),dict(retirada_s=2.15)]:
            self.assertFalse(agree(r,dict(s,**edit)))

    def test_anonymous_mp4(self):
        with TemporaryDirectory() as folder:
            file=Path(folder)/'solo.mp4'
            for accept in [True,False]:
                r=next(q for q in self.rows if q['label']=='t99_3.0' and bool(q['final'])==accept
                       and q['kind']==('positivo' if accept else 'control'))
                config=next(v for v in source('examen',int(r['group'])) if v['key']==r['key'])
                size=round(config['start']*config['fps'])+config['stops'][r['label']]+1
                cut(ROOT/'examen/clips'/(r['key']+'.mp4'),file,size)
                out,_=read(file)
                self.assertEqual('t90_s' in out,accept)
                if accept:
                    self.assertAlmostEqual(out['t90_s'],float(r['final']),places=4)
                    self.assertAlmostEqual(out['retirada_s'],float(r['onset']))
                    self.assertAlmostEqual(out['t90_s'],out['fin_s']-out['retirada_s'])
                    strictout,_=read(file,confirm=True)
                    self.assertEqual('t90_s' in strictout,bool(r['strict']))
        self.assertNotIn('t90_s',read(file)[0])

    def test_no_future_stop(self):
        entries=list(map(json.loads,(ROOT/'secuencia.jsonl').read_text().splitlines()))
        r=min((a for a in entries if 't90_s'in a),key=lambda x:x['instante_video_s'])
        frames=decode(ROOT/'serie/clips'/(r['key']+'.mp4'))
        n=np.searchsorted(frames[0],r['instante_video_s'],side='right')
        out=scan(tuple(v[:n] for v in frames))
        self.assertEqual(out['instante_video_s'],r['instante_video_s'])
        self.assertAlmostEqual(out['t90_s'],r['t90_s'],places=4)

    def test_counts(self):
        self.assertEqual(len(self.rows),8960)
        self.assertEqual(len({(r['key'],r['label']) for r in self.rows}),8960)
        self.assertEqual(len({r['group'] for r in self.rows}),160)
        self.assertEqual(self.trial['verified'],200)
        for label,metrics in self.trial['byTime'].items():
            rows=[r for r in self.rows if r['label']==label and r['status']!='límite 40 s']
            for method,v in metrics.items():
                errors=[abs(float(r[method])-float(r['T'])) for r in rows if r[method]
                        and 0.<float(r['T'])<=float(r['duration'])+1.e-7]
                self.assertEqual(len(errors),v['read'])
                self.assertEqual(sum(e<.5 for e in errors),v['hits'])
                self.assertEqual(sum(bool(r[method]) and float(r['T'])==0 for r in rows),v['fp'])
                self.assertEqual(sum(bool(r[method]) and float(r['T'])>float(r['duration'])+1.e-7
                                     for r in rows),v['premature'])
                if errors:
                    self.assertAlmostEqual(float(np.mean(errors)),v['mae'])

    def test_support(self):
        for r in self.rows:
            if r['final']:
                self.assertLessEqual(float(r['final'])+.25,float(r['end']))
            if r['strict']:
                self.assertEqual(r['final'],r['strict'])
                self.assertLessEqual(float(r['final'])+float(r['radius']),float(r['end']))
            if r['prev']:
                self.assertEqual(r['prev'],r['raw'])
                self.assertGreaterEqual(float(r['end']),21.25)

    def test_controls(self):
        s=self.trial['controls']['final']
        self.assertEqual(s['controls'],320)
        self.assertFalse(s['newFiles'])
        self.assertFalse(s['earlyFiles'])
        for name in ['rampa','muyLento']:
            q=obj('rampas')[name]['final']
            self.assertEqual(q['incomplete'],192)
            self.assertEqual(q['premature'],0)

    def test_sequential_counts(self):
        a=obj('secuencia')
        self.assertEqual(a['result']['n']+a['noRead'],a['n'])
        self.assertEqual(a['n'],80)
        self.assertEqual(a['controls'],80)
        self.assertEqual(a['false'],0)
        for k in ('n','hits'):
            self.assertEqual(a['result'][k],sum(a[n][k] for n in
                             ['early','before99','under5','fiveToTen','later']))


if __name__=='__main__':
    unittest.main(verbosity=2)
