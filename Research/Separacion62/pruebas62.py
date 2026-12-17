"""Pruebas de contrato, aislamiento y concordancia con los videos completos."""
from pathlib import Path
import csv,json,unittest
import numpy as np
import torch
from inferir62 import *
from decision62 import estimate,accept
from evaluar61 import score
from banco62 import TEST,SETS
from pixeles61 import observe
from mundo62 import volume
from elegido60 import tag

class Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)
        cls.policy=json.loads((HERE/'Politica.json').read_text())
        cls.arm=cls.policy['selected']

    def test_lock(self):
        check()
        self.assertEqual(self.policy['base60'],tag())
        self.assertEqual(self.policy['prior'],old.seal())
        for f in weights():self.assertEqual(digest(f),self.policy['weights'][f.name])

    def test_boundaries(self):
        row=dict(T=6.,start=2.)
        self.assertTrue(score(row,dict(at=8.,t90=6.49999))['hit'])
        self.assertFalse(score(row,dict(at=8.,t90=6.5))['hit'])
        self.assertTrue(score(row,dict(at=7.99,t90=6.))['fp'])
        self.assertTrue(score(dict(T=None,start=2.),dict(at=9.,t90=6.))['fp'])
        self.assertFalse(score(row,None)['fp'])
        self.assertFalse(score(row,None)['valid'])

    def test_threshold(self):
        a=self.arm
        v=dict(estimate=np.array([5.49,5.5,9.1,9.11,6.,6.,6.]),initial=np.full(7,.7),
             upper=np.array([.03]*4+[.10,.04,.04]))
        v[a['rule']]=np.array([a['threshold']]*5+[a['threshold']-.001,1.])
        g=dict(ok=np.array([True]*6+[False]))
        self.assertEqual(accept(v,g,a).tolist(),[False,True,True,False,False,False,False])
        for t in self.policy['candidates']:
            self.assertGreaterEqual(t['policy']['threshold']+1.e-9,max(t['maxima'])+.025)
            self.assertEqual(t['direct']['all']['newfp'],0)

    def test_causal_pair(self):
        torch.manual_seed(6284)
        blank=torch.randint(40,220,(16,64,24,12,3))
        torch.manual_seed(62113)
        x,y,d,r,m=volume(blank,24,True)
        self.assertTrue((y[:12]>0).all() and (y[12:]<0).all())
        self.assertTrue(torch.equal(r[:12],r[12:]))
        self.assertTrue(torch.equal(m[:12,:,1:],m[12:,:,1:]))
        for kind in ('fixed','dull'):
            torch.manual_seed(62113)
            xx,yy,dd,rr,mm=volume(blank,24,True,kind)
            self.assertTrue(torch.equal(y,yy) and torch.equal(d,dd))
            self.assertGreater((xx-x).abs().sum().item(),0.)
            if kind=='fixed':self.assertFalse(rr.any())
            else:self.assertFalse(mm[:,:,1].any())

    def test_splits(self):
        hands=set();hashes=set()
        for name in list(SETS)+['frontera']:
            rows=json.loads((ROOT/(name+'.json')).read_text())
            seeds={r['seed'] for r in rows}
            self.assertFalse(hands&seeds);hands.update(seeds)
            values={r['sha'] for r in rows}
            self.assertEqual(len(rows),len(values))
            self.assertFalse(hashes&values);hashes.update(values)
            if name in TEST:
                self.assertEqual(sum(bool(r['T']) for r in rows),8*len(seeds))
                self.assertEqual(sum((r['T'] or 0)>=6. for r in rows),5*len(seeds))
                self.assertTrue(all(digest(ROOT/name/'clips'/(r['key']+'.mp4'))==r['sha'] for r in rows))
        self.assertTrue(min(hands)>=1810001)
        self.assertFalse(hands.intersection(range(1817001,1817025)))

    def test_emissions(self):
        for name in TEST:
            rows,z=read_bank(name)
            out=json.loads((ROOT/f'out-{name}.json').read_text())
            report=json.loads((HERE/f'{name}.json').read_text())
            self.assertEqual(report['lock'],signature())
            self.assertEqual(report['hashes']['npz'],digest(ROOT/(name+'.npz')))
            self.assertEqual(report['hashes']['json'],digest(ROOT/(name+'.json')))
            for i,r in enumerate(rows):
                a,b,c=out['v61'][i],out['direct'][i],out['combined'][i]
                if r['base']:self.assertEqual(r['base'],b)
                self.assertEqual(c,a or b)
                if b:self.assertTrue(0.<b['t90']<=b['at']-b['onset']+1.e-6<=10.00001)
            # La prueba vuelve a ejecutar todos los casos admitidos por el filtro experimental en CPU.
            with np.load(ROOT/f'pred-{name}.npz') as f:v=estimate(fields(dict(f),self.arm['family']))
            g=guard(z)
            idx=np.flatnonzero(accept(v,g,self.arm))
            if not len(idx):continue
            raw=forward(z['x'][idx],weights(GROUPS[self.arm['family']]),device='cpu',batch=8)
            obs=estimate(raw)
            self.assertTrue(accept(obs,{k:h[idx] for k,h in g.items()},self.arm).all())
            self.assertLess(np.max(abs(obs['estimate']-v['estimate'][idx])),.01)
            j=idx[0]
            row=rows[z['index'][j]]
            q,msg=observe(ROOT/name/'clips'/(row['key']+'.mp4'))
            self.assertEqual(msg,'ok')
            self.assertTrue(np.array_equal(q['x'],z['x'][j]))

    def test_totals(self):
        with (OUT/'Decisiones.csv').open(encoding='utf-8-sig') as f:tab=list(csv.DictReader(f))
        self.assertEqual(len(tab),3264)
        bal=json.loads((HERE/'Balance.json').read_text())
        self.assertEqual(len({r['mano'] for r in tab}),272)
        for label,route,case in [('60','direct','base'),('61','v61','candidate'),
                                ('62','direct','candidate'),('acumulada','combined','candidate')]:
            for group in ['total','lentos']:
                rows=[r for r in tab if group=='total' or float(r['T90_real'] or 0)>=6.]
                stats=bal[route][group][case]
                self.assertEqual(sum(int(r['FP_'+label]) for r in rows),stats['fp'])
                self.assertEqual(sum(int(r['acierto_'+label]) for r in rows),stats['hit'])
                self.assertEqual(sum(bool(r['error_'+label]) for r in rows),stats['valid'])
                self.assertEqual(sum(bool(r['T90_real']) for r in rows),stats['crossings'])
if __name__=='__main__':unittest.main()
