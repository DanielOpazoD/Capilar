"""Pruebas de ejecución e invariantes de Capilar 33 sobre los artefactos locales."""
from pathlib import Path
import json
import unittest
from hashlib import sha256
import tempfile
import numpy as np
import torch

from datos33 import ROOT,source,records,DEV,EXAM,REPLAY
from red33 import ARMS,SEEDS
from formar33 import TRAIN,truth
from simular33 import BANK,deficit,design
from series33 import view,series
from inferir33 import weights
from decidir33 import load
from evaluar33 import run
import analizar32
from analizar33 import analyze
from extraer33 import decode,sampled
from leer import sample


class Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)

    def test_policy(self):
        q=load()
        self.assertAlmostEqual(sum(q['weights']),1.)
        self.assertEqual(q['hashes'],{arm:weights(arm) for arm in ARMS})
        self.assertEqual(q,json.loads(Path('datos/Politica.json').read_text()))
        for line in Path('congelado33.sha256').read_text().splitlines():
            h,name=line.split()
            self.assertEqual(sha256((ROOT/name).read_bytes()).hexdigest(),h)

    def test_splits(self):
        seen=set()
        for bank,(first,n) in BANK.items():
            self.assertTrue(seen.isdisjoint(range(first,first+n)))
            seen.update(range(first,first+n))
        self.assertFalse(set(TRAIN)&set(DEV+EXAM+REPLAY))
        with self.assertRaises(ValueError):
            truth('examen',[],[])

    def test_deficit(self):
        for bank,(first,n) in BANK.items():
            for seed in range(first,first+n):
                for r in design(seed,bank):
                    t=np.linspace(0.,16.,145)
                    d=deficit(t,r)
                    if r['T']:
                        self.assertAlmostEqual(float(deficit(r['T'],r)),.1,places=6)
                        self.assertTrue(np.all(np.diff(d)<=1.e-8))
                    else:
                        self.assertFalse(d.any())

    def test_replica(self):
        for b in ('elige','examen'):
            a=list(design(BANK[b][0],b))
            for i,j in [(2,10),(5,11)]:
                changed={k for k in a[i] if a[i][k]!=a[j][k]}
                self.assertEqual(changed,{'noise','key','replica'})

    def test_no_future(self):
        rng=np.random.default_rng(3329)
        t=np.arange(.25,24.01,.05)
        o=dict(t=t,quality=np.ones(len(t)),tip=[40,60,11],xy=np.zeros((len(t),2)))
        raw=rng.uniform(45,200,(len(t),87,3)).astype('f')
        orig=series(raw,o)
        raw[t>14.001]=247.
        altered=series(raw,o)
        np.testing.assert_array_equal(orig,altered)
        # Una alteración a 12 s no debe recentrar los primeros cuatro segundos.
        raw[t>=12.]=30.
        z=view(np.stack([orig,series(raw,o)]),False)
        np.testing.assert_array_equal(z[0,:28],z[1,:28])

    def test_single_clip(self):
        # Un clip por vía y dos rechazos, incluida una abstención anatómica.
        rows=run('elige',load())
        chosen=[next(r for r in rows if r['keep'] and r['T']),
                next(r for r in rows if r['rescue']),next(r for r in rows if r['reason']),
                next(r for r in rows if not r['T'] and not r['reason'])]
        for r in chosen:
            path=source('elige')/'clips'/(r['key']+'.mp4')
            t,im,_=decode(path)
            for a,b in zip(sampled(t,im),sample(path),strict=True):
                np.testing.assert_array_equal(a,b)
            old=analizar32.analyze(path)
            if r['keep']:
                self.assertAlmostEqual(r['previo'],old['t90_s'],places=4)
                self.assertAlmostEqual(r['onset'],old['inicio_reloj_s'],places=6)
            else:
                self.assertIsNone(old['t90_s'])
            p=analyze(path,True)
            if 'total' in r:
                self.assertAlmostEqual(p['t90_s'],r['total'],places=4)
                self.assertAlmostEqual(p['fin_estimado_s'],r['total']+r['onset'],places=4)
            else:
                self.assertIsNone(p['t90_s'])
        self.assertIsNone(analyze(source('elige')/'clips'/(chosen[1]['key']+'.mp4'))['t90_s'])

    def test_no_reuse(self):
        seen=set()
        for bank in (*TRAIN,*DEV,'calibra',*EXAM,*REPLAY,'lento','contraste','ajuste','confirma','codec'):
            with np.load(ROOT/'series'/(bank+'.npz')) as f:
                hashes=f['hashes'].tolist()
            self.assertEqual(len(hashes),len(set(hashes)))
            self.assertTrue(seen.isdisjoint(hashes))
            seen.update(hashes)
        self.assertEqual(len(seen),21556)

    def test_secondary(self):
        import contraste33
        p=json.loads(Path('datos/PoliticaB.json').read_text())
        self.assertEqual(p['weights'],contraste33.checksum())
        rows=contraste33.inferred('ajuste')
        contraste33.measure(rows,p['selected'])
        r=next(r for r in rows if r.get('total',0)>8.)
        result=analyze(source('ajuste')/'clips'/(r['key']+'.mp4'),True,True)
        self.assertAlmostEqual(result['comparacion_33B']['t90_s'],r['second'],places=4)
        self.assertIsNone(result['comparacion_33B']['intervalo_s'])

    def test_invalid_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'vacio.mp4'
            path.write_bytes(b'')
            self.assertIsNone(analyze(path,True)['t90_s'])


if __name__=='__main__':
    unittest.main(verbosity=2)
