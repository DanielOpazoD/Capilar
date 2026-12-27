"""Comprobaciones numéricas de la segunda prueba sin contactar a Google."""
import json
import tempfile
import unittest
from pathlib import Path
import numpy as np
import torch
from comparar import BASE
from evaluar_replica import evaluate,validate_rule
from lote_gpu import schedule
from traslado import solve,predict,features,dev


class Tests(unittest.TestCase):
    def test_exclusividad(self):
        scale = np.random.default_rng(602)
        x=scale.normal(size=(12,6))
        t=scale.normal(size=12)+4.
        y=t+scale.normal(size=12)
        tr,te=np.arange(8),np.arange(8,12)
        vals=solve(x,t,y,tr,te,'cpu')
        y[te]=999.
        check=solve(x,t,y,tr,te,'cpu')
        np.testing.assert_array_equal(vals[0],check[0])
        # El escalado tampoco se puede estimar con las manos de contraste.
        x[te]=999.
        again=solve(x,t,y,tr,te,'cpu')
        np.testing.assert_array_equal(vals[2],again[2])
        np.testing.assert_array_equal(vals[3],again[3])

    def test_grupos(self):
        d=[dict(base=np.arange(80)+k*100,z=np.arange(80)+k*100+3) for k in range(5)]
        job=schedule(d,618171)
        self.assertEqual(len(job),5)
        for i,v in enumerate(job):
            self.assertCountEqual(d[i]['base'],v['base'])
            np.testing.assert_equal(v['base']+3,v['z'])
            self.assertFalse(np.array_equal(v['base'],d[i]['base']))

    def test_sin_seleccion(self):
        x=np.zeros((3,46,27),'f')
        x[:,:,0]=np.arange(46)
        t=np.array([4.,5.,6.])
        np.testing.assert_array_equal(predict(x,np.zeros((3,265)),t,dict(count=0)),t)

    def test_desarrollo(self):
        where=BASE/'transferencia'
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'prueba.npz'
            dev(BASE/'independiente',p)
            with np.load(p,allow_pickle=False) as a,np.load(where/'ajuste.npz',allow_pickle=False) as b:
                for k in b.files:
                    np.testing.assert_array_equal(a[k],b[k])
                self.assertEqual(len(features(b['a'],b['f'],b['t'])),10)
                self.assertEqual(set(b['part']),set(range(5)))
        self.assertEqual(validate_rule(where,where)['candidates'],5880)

    def test_reproduccion(self):
        trial=BASE/'lote-cuda'
        if not (trial/'replica.json').exists():
            self.skipTest('Se requiere el contraste GPU.')
        expected=json.loads((trial/'replica.json').read_text())
        with tempfile.TemporaryDirectory() as temp:
            tmp=Path(temp)
            for f in ('ajuste.json','regla.npz'):
                (tmp/f).write_bytes((trial/f).read_bytes())
            p=evaluate(tmp,BASE/'transferencia',BASE/'replica')
            self.assertEqual(p['global_stats'],expected['global_stats'])
            self.assertEqual(p['ci95']['hands'],96)
            self.assertEqual(p['by_grid']['variable']['n'],960)
            self.assertEqual(p['by_grid']['fija']['n'],960)


if __name__=='__main__':
    torch.set_num_threads(1)
    unittest.main()
