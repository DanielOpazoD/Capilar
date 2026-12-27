"""Pruebas unitarias y de integración con los pesos y los bancos congelados."""
import csv
import json
import unittest
from hashlib import sha256
from pathlib import Path
import numpy as np
import torch

from escena32 import Hand,examples
from red32 import heatmap,coordinates,load,predict
from seguir32 import BUILD,sample,pose,observe_samples,tracks,routes,timed,identity
from soporte32 import grid
from grafico32 import DEMO
from analizar32 import analyze
from testigo32 import check,witness
from banco32 import BANKS
from fisica import remaining

M = BUILD/'r32'
torch.set_num_threads(2)


class Proof(unittest.TestCase):
    def test_grid(self):
        a = grid(27,17)
        self.assertEqual(a.shape,(400,2))
        np.testing.assert_allclose(a.mean(0),0,atol=1.e-9)

    def test_true_time(self):
        for shape in [.78,1.,1.35,1.7,0.]:
            for t in [1.,3.,5.,6.,9.]:
                self.assertAlmostEqual(float(remaining(t,t,shape)),.1)

    def test_shared_rest(self):
        for seed in [320003,320004,320008,320010]:
            a,b = examples(seed,True)
            np.testing.assert_array_equal(a[0][:,:,3:],b[0][:,:,3:])
            self.assertFalse(np.array_equal(a[0][:,:,:3],b[0][:,:,:3]))
            self.assertGreater(np.linalg.norm(a[2]-b[2]),16)

    def test_labels(self):
        for seed in [320003,320004,320008,320010]:
            h = Hand(seed)
            for j in h.index:
                before,after = h.labels(j)
                self.assertTrue((after<=3).all())
                self.assertEqual(np.any(before==6),h.glove)
                self.assertFalse(np.any((before==5)&(after==5)))
                self.assertTrue(np.all((h.owner==j)==((after==1)|(after==2))))

    def test_modes(self):
        c = np.array([[19.,55.],[71.,44.]],'f')
        g = heatmap(c)
        out,mass = coordinates(np.log(g+1.e-26))
        np.testing.assert_allclose(out,c,atol=.3)
        self.assertTrue(np.all(mass>.9))
        u,m = coordinates(np.log(g.sum(0,keepdims=True)+1.e-26))
        self.assertLess(m[0],.55)
        self.assertGreater(abs(u[0,0]-45),19.)

    def test_abstain(self):
        r = dict(old=dict(t90=3.,reasons=[]),new=dict(t90=4.,reasons=['salto de sitio']))
        self.assertIsNone(routes(r)['verificada'])
        self.assertIsNone(routes(r)['final32'])
        self.assertTrue(identity({},None))

    def test_no_family_leak(self):
        seeds,files = set(),set()
        for bank in [*BANKS,*[f'previa{i}' for i in range(4)]]:
            block = list(map(json.loads,(M/bank/'truth.jsonl').read_text().splitlines()))
            local = {x['seed'] for x in block}
            digests = {x['sha256'] for x in block}
            self.assertEqual(len(digests),len(block))
            self.assertFalse(files.intersection(digests))
            self.assertFalse(seeds.intersection(local))
            seeds.update(local)
            files.update(digests)
        self.assertFalse(seeds.intersection(range(320001,321201)))

    def test_no_change_to_31(self):
        q = BUILD/'r31/mezcla31'
        with (q/'truth.jsonl').open() as f:
            row = json.loads(next(f))
        p = q/'clips'/(row['key']+'.mp4')
        self.assertEqual(sha256(p.read_bytes()).hexdigest(),row['hash'])
        now = observe_samples(sample(p),pose(BUILD/'r24'))
        with np.load(q/'cache'/(row['key']+'.npz')) as orig:
            for k in ('pose','central','aligned','shaft','xy','onset','t'):
                np.testing.assert_allclose(now[k],orig[k],atol=1.e-5)

    def test_file_and_batch(self):
        base = M/'previa0'
        key = 'd62d96421e444cee6558'
        p = [base/'clips'/(a+'.mp4') for a in (DEMO,key)]
        result = timed([tracks(v,M) for v in p],M)
        for r,v in zip(result,p,strict=True):
            evidence = check(r,sample(v),load(M/'testigo32.pt'))
            self.assertAlmostEqual(r['estimate32'],next(d['estimate32'] for d in map(json.loads,
                (base/'salida.jsonl').read_text().splitlines()) if d['key']==v.stem),places=4)
            single = analyze(v,M)
            if v.stem==DEMO:
                self.assertTrue(evidence['ok'])
                self.assertAlmostEqual(single['t90_s'],r['estimate32'],places=4)
            else:
                self.assertFalse(evidence['ok'])
                self.assertIsNone(single['t90_s'])
                self.assertTrue(single['motivos'])

    def test_short(self):
        p = M/'previa0/clips'/(DEMO+'.mp4')
        t,im,j,fps = sample(p)
        short = observe_samples((t[:60],im[:60],j,fps),pose(BUILD/'r24'))
        from senal30 import usable
        self.assertFalse(usable(short))


if __name__=='__main__':
    unittest.main()
