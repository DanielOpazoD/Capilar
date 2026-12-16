"""Comparabilidad del filtro, causalidad, reproducción de archivos recortados y cifras finales."""
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import numpy as np
import torch

from analizar37 import read as earlier
from analizar38 import read as current
from banco38 import BANKS,ROOT,seeds,stream
from datos38 import build,colors
from observar38 import single,AXIS
from observar36 import single as previous
from inferir38 import clocks
from politica38 import decision,policy
from referencia36 import cut
from lecturas38 import read
import fase38


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.rows = list(read('ajuste'))
        cls.p = policy()
        cls.x = next(x for r,x in stream('ajuste') if x is not None and r['last']>24.)

    def test_partitions(self):
        known = set()
        for bank in BANKS:
            self.assertFalse(known.intersection(seeds(bank)))
            known.update(seeds(bank))
            if bank!='curso':
                with self.assertRaises(ValueError):
                    build(bank)
        self.assertEqual(len(known),904)

    def test_causal(self):
        model,mu,sd = fase38.network(fase38.SEEDS[0])
        z = torch.from_numpy(colors(self.x[None]))
        m = torch.from_numpy(self.x[None,:,-1])
        v = z.clone()
        v[:,65:] = 11.
        altered = m.clone()
        altered[:,65:] = 0.
        with torch.inference_mode():
            for a,b in zip(model((z-mu)/sd,m),model((v-mu)/sd,altered),strict=True):
                torch.testing.assert_close(a[:,:65],b[:,:65],rtol=0.,atol=0.)

    def test_missing_and_batch(self):
        x = self.x.copy()
        x[AXIS>15.,-1] = 0.
        y = x.copy()
        y[AXIS>15.,:-1] = .78
        a = clocks(x[None])[0]
        b = clocks(np.stack([y,self.x]))[0]
        for k in a:
            self.assertAlmostEqual(a[k],b[k],delta=.0006,msg=k)

    def test_policy(self):
        n = corrected = 0
        for _,b,v in self.rows:
            out = decision(b,v,self.p)
            strict = decision(b,v,self.p,require=True)
            self.assertEqual('final' in b,'final' in out)
            if 'final' in out:
                n += 1
                corrected += out['route']=='corregida'
                self.assertTrue(.0<out['final']<v['end'])
                if b['final']<=7.8:
                    self.assertEqual(b['final'],out['final'])
                if 'final' in strict:
                    self.assertEqual(strict['final'],out['final'])
                self.assertNotIn('final',decision(b,dict(v,phase=float('nan')),self.p))
                self.assertNotIn('final',decision(b,dict(v,frac_future=1.),self.p,require=True))
            else:
                self.assertNotIn('final',strict)
        self.assertGreater(corrected,0)
        self.assertGreater(n,corrected)

    def test_anonymous(self):
        kinds = set()
        for r,b,v in self.rows:
            out = decision(b,v,self.p)
            if r['reason']:
                continue
            if 'final' in out:
                k = ('temprano' if r['T']>r['duration'] else 'extendido' if v['end']>21.25 and
                     out['route']=='corregida' else out['route'])
            elif r['kind']=='control':
                k = 'control'
            else:
                continue
            if k in kinds:
                continue
            kinds.add(k)
            with TemporaryDirectory() as tmp:
                path = Path(tmp)/'anónimo.mp4'
                cut(ROOT/'ajuste/clips'/(r['key']+'.mp4'),path,r['count'])
                meta0,x0 = previous(path)
                meta1,x1 = single(path)
                self.assertEqual(meta0,meta1)
                np.testing.assert_array_equal(x0,x1[:106])
                old = earlier(path)
                now = current(path)
                if k=='control':
                    self.assertNotIn('t90_s',old)
                    self.assertNotIn('t90_s',now)
                else:
                    self.assertAlmostEqual(old['t90_s'],b['final'],delta=.001)
                    self.assertAlmostEqual(now['t90_s'],out['final'],delta=.002)
                    self.assertAlmostEqual(now['cruce_en_archivo_s'],out['final']+r['onset'],delta=.002)
                    if k=='temprano':
                        self.assertNotIn('t90_s',current(path,confirm=True))
            if len(kinds)==5:
                break
        self.assertEqual(kinds,{'original','corregida','temprano','extendido','control'})
        self.assertNotIn('t90_s',current(ROOT/'ausente.mp4'))

    def test_report(self):
        report = json.loads((ROOT/'resultado.json').read_text())
        with (ROOT/'resultado.csv').open(encoding='utf-8-sig') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows),7560)
        for r in rows:
            self.assertEqual(bool(r['37']),bool(r['38']))
            if r['confirmado']:
                self.assertEqual(r['confirmado'],r['38'])
        for key in ('37','38','confirmado'):
            for ref in ['t90','t99']:
                subset = [r for r in rows if r['flag']=='observable' and float(r['T'])>10.
                          and r['label'].startswith(ref+'_')]
                err = [abs(float(r[key])-float(r['T'])) for r in subset if r[key]]
                result = report[ref]['pooled'][key]
                self.assertEqual(len(subset),result['n'])
                self.assertEqual(len(err),result['measured'])
                self.assertEqual(sum(x<.5 for x in err),result['hits'])
                self.assertAlmostEqual(sum(err)/len(err),result['mae'])
            for kind in ('antes','control','incompleto'):
                events = [r for r in rows if r['flag']==kind and r[key]]
                result = report['all_safety'][kind][key]
                self.assertEqual(len(events),result['cuts'])
                self.assertEqual(len({r['key']for r in events}),result['files'])
                self.assertEqual(result['added'],0)


if __name__=='__main__':
    unittest.main(verbosity=2)
