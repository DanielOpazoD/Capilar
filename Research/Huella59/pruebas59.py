"""Regresión local del lector elegido y del expediente distribuido."""
import csv,json,unittest,tempfile
from pathlib import Path
import numpy as np
from banco59 import OUT,HERE,pool_init
from examen59 import sealed
from lectura59 import tag,SELECTED
from leer59 import checked
from candidato59 import prev,observe,decide,run
from medir59 import measure,project
from muestras58 import extract
from perfil59 import profile

def data(k):
    return json.loads((HERE/'datos'/(k+'.json')).read_text())

class Pruebas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pool_init()

    def test_dos_muestras(self):
        s = data('Resultados')
        self.assertEqual(s['sello'],sealed())
        self.assertEqual(SELECTED,s['eleccion'])
        self.assertEqual(s['eleccion'],'ampliacion')
        for k in ('Elegido','Replica'):
            r = data(k)
            self.assertEqual(r['sello'],tag())
            p,q = [r['resumen'][a] for a in ('58B',SELECTED)]
            self.assertEqual(r['diferencias']['newfp'],0)
            self.assertEqual(r['diferencias']['lost'],0)
            self.assertEqual(q['fp'],p['fp'])
            self.assertEqual(q['ok']+q['fp'],r['verificacion']['closed'])
            self.assertEqual(*r['diferencias']['maes'])
            self.assertAlmostEqual(p['mae'],r['diferencias']['maes'][0])

    def test_identidades_y_conservacion(self):
        seen = set()
        hands = set()
        for k in ('Elegido','Replica'):
            with (OUT/(k+'.csv')).open(encoding='utf-8-sig') as f:
                rows = list(csv.DictReader(f))
            for r in rows:
                self.assertNotIn(r['video'],seen)
                seen.add(r['video'])
                hands.add(r['mano'])
                if r['T90_58B_s']:
                    self.assertEqual(r['T90_58B_s'],r['T90_59_s'])
                if r['T90_59_s']:
                    self.assertLessEqual(float(r['emision_s']),10.000001)
                if int(r['falso']):
                    self.assertTrue(r['T90_58B_s'])
        self.assertEqual((len(seen),len(hands)),(4344,560))

    def test_reposo_solo_veto(self):
        path = OUT/'Ejemplo-1.mp4'
        t,im,raw = prev.decode(path)
        z = prev.read(t,im,raw,prev.initial_frame(path))
        a,b,r,u = extract(z,None)
        self.assertGreater(np.max(r),0.)
        p,q = [measure(a[None],b[None],s[None],u[None],show=True)[0] for s in (r,r*0.)]
        self.assertTrue(p['pre'][0])
        self.assertFalse(q['pre'][0])
        for k in ('origin','maps','trail','post'):
            self.assertEqual(p[k],q[k])
        self.assertTrue(np.all(np.array(q['maps'])<=np.array(q['origin'])+.00001))
        m = prev.first(path,prev.analyze(path,prev.SPACE),prev.SPACE)
        rows = observe(path,m)
        self.assertTrue(decide(*rows,SELECTED)[0])
        w = rows[-1]
        for key,i,new in [('pre',0,0.),('pre',9,.3),('pre',15,.3),('post',28,.4)]:
            arr = list(w[key])
            arr[i] = new
            self.assertIsNone(decide(*rows[:-1],dict(w,**{key:arr}),SELECTED)[0])
        self.assertIsNone(decide(*rows[:-1],dict(w,at=w['at']+.03),SELECTED)[0])

    def test_proyeccion(self):
        f = np.arange(1,26)[None]/25.
        ratios = np.array([1.,.3,.1,0.])[None,:,None]
        self.assertTrue(np.allclose(project(ratios*f[:,None],f),ratios[:,:,0]))
        self.assertTrue(np.isfinite(project(ratios*f[:,None],f*0.)).all())

    def test_perfil_y_recorte(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp)/'clip.mp4'
            f.write_bytes((OUT/'Ejemplo-1.mp4').read_bytes())
            out = Path(profile(f).splitlines()[-1])
            with out.open(encoding='utf-8-sig') as stream:
                self.assertEqual(len(list(csv.DictReader(stream))),1150)
            self.assertIn('T90 óptico estimado',checked(f))

    def test_errores_y_grupos(self):
        y = data('Trayectoria')
        p = y['resumen']['59']
        self.assertEqual(p['yes'],sum(data('Causas')['flujo'].values()))
        self.assertEqual(p['ok']+p['fp']+p['silent'],4344)
        self.assertEqual(p['hits'],429)
        self.assertEqual(data('Espacial')['todos']['pares'],61)
        self.assertEqual(sum(data('Causas')['lateral'].values()),384)

if __name__=='__main__':
    unittest.main()
