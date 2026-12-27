"""Pruebas locales de la política de comparación. No consumen créditos."""
from pathlib import Path
import copy
import json
import tempfile
import unittest
import numpy as np
import torch
import acelerador as model
import comparar
import rendimiento
from contraste_gpu import replace, bootstrap, summary, verified


class PilotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = model.load_bank(comparar.FOLDER)
        cls.small = {k:v[:11] for k,v in cls.bank[0].items()}

    def test_no_evaluation_labels_in_inputs(self):
        d = self.small
        x = model.inputs(d['a'],d['f'])
        self.assertEqual(x.shape,(8,11,896))
        np.testing.assert_array_equal(x[0,:,:30],d['f'][:,:30])
        x2 = model.inputs(d['a']+1.,d['f'])
        np.testing.assert_array_equal(x[:2],x2[:2])
        np.testing.assert_array_equal(x[2],model.inputs(d['a'],d['f']+1.)[2])
        self.assertGreater(np.abs(x[3]-x2[3]).sum(),0.)

    def test_no_time_loss_on_controls(self):
        d = dict(self.small,event=np.zeros(11))
        out = torch.zeros(64,11,42,requires_grad=True)
        value = model.objective(out,torch.as_tensor(model.targets(d)),torch.ones(64,1))
        value.backward()
        self.assertEqual(out.grad[:,:,:41].abs().sum().item(),0.)
        self.assertGreater(out.grad[:,:,41].abs().sum().item(),0.)

    def test_numerical_replay(self):
        torch.set_num_threads(1)
        params = model.parameters(np.random.default_rng(71),'cpu',96)
        a, f = self.small['a'],self.small['f']
        shape = (8,1,896)
        mu,sd = np.zeros(shape,'f'),np.ones(shape,'f')
        prob = model.infer(a,f,mu,sd,params,'cpu')
        for j in range(16):
            pick = dict(idx=j,fraction=.5)
            bundle = model.save_candidate(params,mu,sd,pick)
            pred = model.fixed_model(a,f,bundle)
            np.testing.assert_allclose(pred,.5*model.correction(prob[j]),atol=1e-5)

    def test_cannot_create_or_extrapolate(self):
        self.assertIsNone(replace(None,5.,-.1,8.))
        self.assertEqual(replace(3.,5.,.2,4.),3.)
        self.assertEqual(replace(3.,9.9,.2,14.),3.)
        self.assertEqual(replace(3.,.2,-.2,4.),3.)
        self.assertEqual(replace(3.,5.,-.5,6.),4.5)
        with self.assertRaises(ValueError):
            replace(3.,5.,np.nan,8.)

    def test_strict_half_second(self):
        rows = [dict(valid=True,goal=4,before=4.5,after=4.499,changed=True,
                     false=False,early=False,seed=i) for i in (7,7,8,8)]
        a = summary(rows)
        self.assertEqual((a['original']['hits'],a['candidate']['hits']),(0,4))
        self.assertEqual(bootstrap(rows)['hands'],2)
        self.assertEqual(bootstrap(rows)['hit_pp'],[100.,100.])

    def test_job_definition(self):
        manifest, _ = rendimiento.entrada()
        self.assertEqual(manifest['id'],model.BANK)
        self.assertEqual(sorted(len(d['base']) for d in self.bank),[2356,2446,2590,2597,2598])
        self.assertEqual(model.N*len(model.WIDTHS)*len(model.OUTER),960)
        for j in range(3):
            self.assertEqual({o[j] for o in rendimiento.ORDEN},{1,2,5})

    def test_crossvalidation_and_integrity(self):
        path = comparar.BASE/'cuda'
        if not (path/'entrenamiento.json').exists():
            self.skipTest('Requiere el registro de la ejecución CUDA.')
        res = verified(path)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p/'red.npz').write_bytes((path/'red.npz').read_bytes())
            data = copy.deepcopy(res)
            data['folds'][0]['train']=[0,1,4]
            (p/'entrenamiento.json').write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError,'Fuga'):
                verified(p)
            (p/'red.npz').write_bytes(b'cambio')
            with self.assertRaisesRegex(ValueError,'Pesos diferentes'):
                verified(p)


if __name__ == '__main__':
    unittest.main()
