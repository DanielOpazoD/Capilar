"""Pruebas locales. Ninguna de estas comprobaciones necesita ni utiliza una cuenta Cloud."""
import unittest,io,json,tempfile,contextlib
from unittest.mock import patch
from pathlib import Path
import comparar as bench
import piloto

class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest,cls.ref=piloto.source()
        cls.rows=[bench.run(i) for i in range(5)]
    def test_paridad(self):
        d=bench.summarize(self.manifest,self.rows)
        bench.equivalent(self.ref,d)
        self.assertEqual(d['inferences'],125870)
        self.assertEqual(d['scores']['red_completa']['hits'],2542)
    def test_pliegue_duplicado(self):
        with self.assertRaises(ValueError):
            bench.summarize(self.manifest,self.rows[:4]+[self.rows[0]])
    def test_lote_incorrecto(self):
        with self.assertRaises(ValueError):
            bench.summarize(self.manifest,self.rows[:4]+[dict(self.rows[-1],ref='otro')])
    def test_archivo_irrelevante(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            (p/'manifest.json').write_text(json.dumps(self.manifest))
            (p/'otro.mov').touch()
            with patch.object(bench,'FOLDER',p),self.assertRaises(ValueError):
                piloto.source()
    def test_diferencia_rechazada(self):
        d=bench.summarize(self.manifest,self.rows)
        d['scores']['red_completa']['hits']+=1
        with self.assertRaises(ValueError):
            bench.equivalent(self.ref,d)
    def exercise(self,failure):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)
            calls=[]
            def mock(*args,**kw):
                calls.append(args)
                if args[:3]==('billing','accounts','list'):
                    return json.dumps([dict(open=True,currencyCode='CLP',displayName='Mi cuenta de facturación',
                                             name='billingAccounts/prueba')])
                if args[:2]==('logging','read'):
                    return json.dumps([dict(jsonPayload=dict(c60=u)) for u in self.rows])
                if failure and args[:3]==('run','jobs','execute'):
                    raise RuntimeError('Fallo sintético')
                return ''
            with patch.object(piloto,'BASE',path),patch.object(piloto,'call',mock),contextlib.redirect_stdout(io.StringIO()):
                if failure:
                    with self.assertRaisesRegex(RuntimeError,'Fallo sintético'):
                        piloto.execute()
                else:
                    piloto.execute()
                    self.assertTrue((path/'Cloud.json').is_file())
            begin=next(c for c in calls if c[:3]==('run','jobs','create'))
            for f in ('--tasks=5','--parallelism=5','--memory=1Gi','--cpu=1','--task-timeout=180s','--max-retries=0'):
                self.assertIn(f,begin)
            self.assertEqual(sum(c[:3]==('run','jobs','execute') for c in calls),1)
            self.assertEqual(calls[-1][:3],('billing','projects','unlink'))
            self.assertEqual(calls[-1][3],calls[1][2])
            self.assertTrue(all('evaluar@' not in str(c) for c in calls if 'add-iam-policy-binding' in c))
            self.assertTrue(any(c[:3]==('run','jobs','delete') for c in calls))
            self.assertTrue(any(c[:3]==('artifacts','repositories','delete') for c in calls))
            self.assertTrue(any(c[:3]==('storage','rm','--recursive') for c in calls))
    def test_fallo(self):
        self.exercise(True)
    def test_exito(self):
        self.exercise(False)
if __name__=='__main__':
    unittest.main()
