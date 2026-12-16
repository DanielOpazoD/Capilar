"""Pruebas de representación y auditoría sintética. Sin material personal."""
from collections import Counter
import unittest
import numpy as np
import torch
from banco43 import ROOT,BANKS,AXIS,curve,records
from red43 import predict
from incremento43 import model
from suave43 import IDS,Still
from mapas43 import HISTORY
from examen43 import check
from politica43 import config,timeline
from replica43 import DEST,sample
from confirmacion43 import DEST as LAST,sample as confirmation
from resumen43 import get,metrics,OUT


class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)

    def test_signatures(self):
        check()
        self.assertGreater(config()['temporal']['hands'],20)

    def test_distinct_subjects(self):
        old = {s['seed'] for k in HISTORY for s in get(ROOT/'entradas'/k/'lista.json')}
        with np.load(ROOT.parent/'r41'/'datos.npz',allow_pickle=False) as f:
            old.update(f['family'].tolist())
        groups = [old,set(BANKS['escuela']),set(BANKS['examen']),set(IDS),set(sample()),set(confirmation())]
        self.assertEqual(len(set.union(*groups)),sum(map(len,groups)))
        self.assertEqual(list(map(len,groups[1:])),[144,180,48,90,90])

    def test_truth(self):
        for root,n in ((ROOT,600),(DEST,300),(LAST,300)):
            group = [r for path in (root/'examen'/'manos').glob('*.json') for r in get(path)]
            self.assertEqual(len(group),n)
            self.assertEqual(len(set(r['key'] for r in group)),n)
            self.assertEqual(sum(bool(r['T']) for r in group),n*11//20)
            for r in group:
                if r['T']:
                    self.assertAlmostEqual(curve(r['T'],r),.10,places=6)
                    self.assertGreater(curve(r['T']-.01,r),.10)
                    self.assertLess(curve(r['T']+.01,r),.10)
                elif r['group']=='parcial':
                    self.assertGreater(curve(40.,r),.10)
                else:
                    self.assertEqual(curve(0.,r),0.)
        for seed in IDS:
            r = get(ROOT/'suave'/'manos'/f'{seed}.json')
            self.assertGreater(Still.profile(None,40.,r),.10)

    def test_level_invariance(self):
        rng = np.random.default_rng(4321)
        z = rng.normal(scale=.05,size=(1,len(AXIS),80)).astype('f')
        mask = np.ones((1,len(AXIS)),dtype='f')
        p = predict(z,mask)
        # Permutar todas las posiciones posteriores a la referencia y variar la calidad.
        ix = np.r_[np.arange(8),rng.permutation(np.arange(8,len(AXIS)))]
        z[:, :,9] += 100.
        np.testing.assert_allclose(p[:,ix],predict(z[:,ix],mask),atol=1.e-6)
        mask[:,90:] = 0.
        np.testing.assert_allclose(p[:,:90],predict(z,mask)[:,:90],atol=1.e-6)
        observed = get(ROOT/'copia_resumen.json')
        self.assertTrue(observed['n']>100)
        self.assertLess(observed['new']['copy']['maximum'],1.e-6)

    def test_increment_symmetry(self):
        net,_ = model()
        g = torch.Generator().manual_seed(432)
        f = torch.randn(20,158,generator=g)
        a,b = f.chunk(2,-1)
        m,s = net(f)
        v,u = net(torch.cat((-a,b),-1))
        torch.testing.assert_close(m,-v)
        torch.testing.assert_close(u,s)
        torch.testing.assert_close(net(torch.cat((a*0.,b),-1))[0],m*0.)

    def test_causal_lock(self):
        from diferencias43 import load as complete
        cfg = config()
        checked = 0
        for r,seq in complete('examen43'):
            v = list(timeline(seq,cfg))
            e = v[-1]['event']
            if not e:
                continue
            def guarded():
                yield from seq[:len(v)]
                raise AssertionError('El lector pidió un cuadro posterior al cierre')
            self.assertEqual(v,list(timeline(guarded(),cfg)))
            self.assertAlmostEqual(e['instant'],e['onset']+e['t90'])
            self.assertLess(e['instant'],e['at'])
            checked += 1
            if checked==4:
                break
        self.assertEqual(checked,4)

    def test_decision_accounting(self):
        def case(fp,delay,err):
            return dict(T=None if fp else 3.,seed=1,predictions={'t':dict(
                ok=not fp,fp=fp,early=False,late=delay,error=err,wrong_state=fp,value=dict(interval=.5))})
        rows = [case(False,4.5,.4999),case(False,4.5,.50),case(False,4.51,.10),case(True,None,None)]
        self.assertEqual(metrics(rows,'t')['fp'],1)
        self.assertEqual(metrics(rows,'t',4.5)['hits'],1)
        self.assertEqual(metrics(rows,'t',4.5)['accepted'],2)

    def test_remaining_failures(self):
        summary = get(ROOT/'Resultados43.json')['pooled']
        self.assertEqual(summary['compare']['43']['new_fp'],0)
        cases = [r for r in summary['failures'] if r['model']=='43']
        self.assertTrue(all(r['group']=='parcial' for r in cases))
        self.assertEqual(Counter(r['level'] for r in cases),{.11:3,.12:2,.15:1})

    def test_replays(self):
        result = get(ROOT/'Resultados43.json')
        for audit in result['checks']:
            self.assertEqual(audit['same'],audit['common'])
            self.assertGreater(audit['emitted'],0)
            for k in ('matches','shortened','tail'):
                self.assertEqual(audit['emitted'],audit[k])
        for root,keys in ((ROOT,['41C','43']),(DEST,['41C','43','43+']),(LAST,['41C','43A'])):
            have = Counter((z['mode'],z['key']) for z in get(root/'relectura.json'))
            expected = Counter((k,r['key']) for r in get(root/'cierres.json') for k in keys
                               if r['predictions'][k]['value'])
            self.assertEqual(have,expected)
        self.assertEqual(result['pooled']['metrics']['total']['43']['positive'],660)
        self.assertEqual(result['pooled']['metrics']['total']['43']['negative'],588)


if __name__=='__main__':
    unittest.main()
