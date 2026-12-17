"""Pruebas del lector y de las simulaciones exportadas. Funcionan también en el ZIP."""
import csv,json,unittest
from hashlib import sha256
from unittest.mock import patch
import numpy as np
from banco58 import HERE,OUT,pool_init
from campo58 import edges,MEAN,XY
from espacio58 import swapped
from llegadas58 import arrivals
from red58 import predict
from leer58 import SELECTED,checked
from examen58 import sealed
from examen58b import sealed as fingerprint
from candidato58 import clock
from candidato58b import decide,qualifies
from muestras58 import extract
from ver58 import perceive

def data(k):
    return json.loads((HERE/'datos'/(k+'.json')).read_text())

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pool_init()

    def test_firma_y_eleccion(self):
        a,b = data('Resultados'),data('Replica')
        self.assertEqual(a['sello'],sealed())
        self.assertEqual(b['sello'],fingerprint())
        self.assertEqual(a['eleccion'],'reloj')
        self.assertEqual(SELECTED,b['eleccion'])
        for r,v in [(a['conjunto'],'reloj'),(b,'58B')]:
            p,q = [r['resumen'][k] for k in ['57',v]]
            self.assertEqual(q['silent']+q['ok']+q['fp'],q['n'])
            self.assertLess(q['mae'],p['mae'])
            self.assertGreaterEqual(q['ok'],p['ok']+int(v=='58B'))
            self.assertGreater(q['hits'],p['hits'])
            self.assertEqual(r['diferencias']['57' if v=='58B' else v]['newfp'],0)
        self.assertEqual(b['diferencias']['reloj']['lost'],0)
        self.assertEqual(b['diferencias']['reloj']['maes'][0],b['diferencias']['reloj']['maes'][1])

    def test_pruebas_fisicas(self):
        for d,k,p in [(data('Resultados')['conjunto'],'reloj',data('Cortes-reloj')),
                      (data('Replica'),'58B',data('Replica')['verificacion'])]:
            r = d['resumen'][k]
            self.assertEqual(r['ok']+r['fp'],p['closed'])
            self.assertGreater(p['waits'],0)

    def test_falsos_y_separacion(self):
        def read(name):
            with (OUT/name).open(encoding='utf-8-sig') as f:
                return list(csv.DictReader(f))
        a,b = read('Por-video.csv'),read('Replica.csv')
        self.assertEqual((len(a),len(b)),(3904,1584))
        for field in ['mano','video','sha256']:
            self.assertFalse({r[field] for r in a}&{r[field] for r in b})
        for r in a:
            self.assertEqual(r['57_estado'],r['reloj_estado'])
            self.assertEqual(r['57_emision_s'],r['reloj_emision_s'])
        for r in b:
            if r['58B_falso']=='True':
                self.assertEqual(r['57_falso'],'True')
            if r['reloj_T90_s']:
                self.assertEqual(r['reloj_T90_s'],r['58B_T90_s'])

    def test_orden_y_exclusion(self):
        row = data('Espacio')['series']['final']
        self.assertEqual(row['trios'],144)
        self.assertLess(row['orden']['todos']['media']['pares'],288)
        self.assertEqual(data('Control')['58']['todos']['n'],data('Espacio')['todos']['campo']['n'])

    def test_aristas(self):
        f = XY[:,0].reshape(1,1,-1)
        g = edges(f)
        self.assertEqual(g.shape,(1,1,40))
        np.testing.assert_allclose(g[:,:,:20],.5)
        np.testing.assert_allclose(g[:,:,20:],0.)
        np.testing.assert_allclose(g,edges(f+8.))

    def test_llegadas_tiempo_y_amplitud(self):
        t = np.linspace(0.,9.,46)
        z = 2.6+.85*XY[:,0]+.52*XY[:,1]
        f = 14./(1.+np.exp((t[:,None]-z)/.24))
        q = arrivals(f,t)
        self.assertTrue(q['resuelto'])
        for u in (.75,1.,1.5):
            for a in (.5,1.,1.8):
                r = arrivals(a*f,u*t)
                self.assertEqual(q['resuelto'],r['resuelto'])
                self.assertAlmostEqual(q['transito']*u,r['transito'],places=3)
        self.assertFalse(arrivals(np.zeros_like(f),t)['resuelto'])

    def synthetic(self):
        t = np.arange(0.,10.,1/30)
        rng = np.random.default_rng(58)
        return dict(m=dict(at=2.,onset=0.,radius=10.,confidence=.9,first=.7),at=t,
            delta=np.zeros((len(t),2)),spread=np.zeros_like(t),support=np.ones_like(t),
            rgb=rng.uniform(.23,.73,(len(t),86,3)),rest=rng.uniform(.2,.8,(86,3)),rest_support=.95)

    def test_permuta_conserva_media(self):
        a,b,_,_ = extract(self.synthetic(),dict(at=6.,onset=0.))
        z,w = swapped(a[None],b[None])
        np.testing.assert_array_equal(z[:,:,:MEAN],w[:,:,:MEAN])
        self.assertEqual(predict(z,'media58'),predict(w,'media58'))
        self.assertGreater(np.max(abs(z-w)),.05)

    def test_sin_futuro(self):
        z = self.synthetic()
        def see():
            return perceive(*(v[None] for v in extract(z,dict(at=6.,onset=0.))))[0]
        a = see()
        for k in ['rgb','delta']:
            z[k][z['at']>6.001] = np.nan
        self.assertEqual(a,see())
        z['rest'][:] = np.nan
        b = see()
        self.assertNotEqual(a['pre'],b['pre'])
        self.assertEqual(a['campo'],b['campo'])
        self.assertEqual(a['media'],b['media'])
        self.assertIsNone(extract(z,dict(at=10.1,onset=0.)))
        self.assertIsNone(extract(z,dict(at=6.,onset=.5)))

    def test_extincion(self):
        m = dict(calls=[])
        m['m'] = dict(onset=1.)
        d = dict(wait=None,why='comprobación anterior')
        p = dict(time=3.,visible=.9)
        v,l = dict(memoria=p,testigo=p),dict(raw=p,clean=p)
        x = dict(at=10.8,onset=1.,campo=p,media=p,local=[.1,.1,.8],pre=[1.,.8,.02,.02],
                 cal=[.9]*14,base=[3.,3.1,3.],sat=.01)
        with patch('candidato58b.prev.eligible',return_value=True):
            self.assertTrue(qualifies(m,d,v,l,x))
            for q in [dict(at=10.79),dict(at=11.1),dict(pre=[1.,.8,.02,.18]),
                      dict(pre=[0.]*4),dict(pre=[1.,.8,.11,.01]),dict(sat=.05),dict(base=[5.1]*3)]:
                self.assertFalse(qualifies(m,d,v,l,dict(x,**q)))
            self.assertFalse(qualifies(m,dict(d,why='veto de reposo'),v,l,x))
            self.assertFalse(qualifies(m,dict(d,wait='más evidencia'),v,l,x))

    def test_preservacion(self):
        e,d = dict(t90=2.1),dict(wait=None)
        with patch('candidato58b.base.decide',return_value=(e,d)):
            self.assertEqual(decide(None,None,None,None),(e,d))
            with self.assertRaises(ValueError):
                decide(None,None,None,None,'otro')

    def test_muestras_en_paquete(self):
        for file,item in [('Ejemplo-simulado.mp4','Ejemplo'),('Adicional-58B.mp4','Adicional')]:
            r = data(item)
            self.assertEqual(sha256((OUT/file).read_bytes()).hexdigest(),r['sha256'])
            text = checked(OUT/file)
            for k in ['t90','emision']:
                self.assertIn(f"{r[k]:.2f} s".replace('.',','),text)

if __name__=='__main__':
    unittest.main()
