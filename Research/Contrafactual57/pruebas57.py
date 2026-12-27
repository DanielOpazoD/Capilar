"""Pruebas del paquete transportable, sin acceso a las carpetas de simulación."""
from hashlib import sha256
from pathlib import Path
import json,unittest
import numpy as np
from banco57 import HERE,OUT,pool_init
from candidato57 import decide,clock,admit,incompatible
from reconstruir57 import reconstruct
from registro55 import sample
from espectro57 import target
from observacion57 import analyze,predict_pair
from examen57 import sealed
from leer57 import checked,SELECTED
from unittest.mock import patch

class Reader(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pool_init()

    def test_sello(self):
        record = json.loads((HERE/'datos/Resultados.json').read_text())
        self.assertEqual(record['sello'],sealed())
        self.assertEqual(record['eleccion'],SELECTED)
        stats = record['conjunto']
        self.assertEqual(stats['manos'],616)
        self.assertEqual(stats['resumen']['56']['n'],4880)
        if SELECTED!='56':
            self.assertEqual(stats['diferencias'][SELECTED]['newfp'],0)
            a,b = [stats['resumen'][k] for k in ('56',SELECTED)]
            self.assertGreater(b['hits'],a['hits'])
            self.assertLess(b['mae'],a['mae'])
            self.assertGreaterEqual(b['ok'],a['ok']+(SELECTED=='57'))

    def track(self):
        t = np.arange(0.,10.,1/30)
        rng = np.random.default_rng(57)
        return dict(m=dict(at=2.,onset=0.,radius=10.),at=t,delta=np.zeros((len(t),2)),
                 spread=np.zeros_like(t),support=np.ones_like(t),
                 rgb=rng.uniform(.23,.73,(len(t),86,3)),rest=rng.random((86,3)))

    def test_prefijo_y_reposo(self):
        z = self.track()
        def measure():
            return predict_pair(*analyze([sample(z,6.)]),[6.])[0]
        before = measure()
        z['rest'][:] = np.nan
        for k in ('rgb','delta'):
            z[k][z['at']>6.001] = np.nan
        self.assertEqual(before,measure())
        self.assertIsNone(sample(z,10.2))
        z['support'][:]=0.
        self.assertIsNone(sample(z,6.))

    def test_reconstruccion_sin_gemelo(self):
        a,b = sample(self.track(),8.)
        one = reconstruct(a[None],b[None])
        batch = reconstruct(np.stack([a,np.zeros_like(a)]),np.stack([b,b]))
        for k in one:
            np.testing.assert_allclose(one[k][0],batch[k][0],rtol=.0001,atol=.0002)
        np.testing.assert_allclose(one['raw'],target(a[None]),atol=.0001)
        self.assertEqual(one['clean'].shape,(1,46,25))
        # Cada red centra su mediana final. La mediana del promedio puede ser distinta.
        from reconstruir57 import models,tensor,design,torch
        pars,nets = models('luz57')
        obs,z,c,_ = design(a[None],b[None])
        with torch.no_grad():
            pieces = [net(tensor(obs,pars),torch.from_numpy(z),torch.from_numpy(c))[0].numpy() for net in nets]
        for g in pieces:
            np.testing.assert_allclose(np.median(g[:,-4:],1),0.,atol=.00002)
        np.testing.assert_array_equal(np.mean(pieces,0),one['clean'])

    def test_saturacion(self):
        a,b = sample(self.track(),8.)
        for v in (0,30000,65535):
            a.fill(v)
            data = reconstruct(a[None],b[None])
            self.assertTrue(all(np.isfinite(x).all() for x in data.values()))
            np.testing.assert_allclose(data['raw'],0.,atol=.001)

    def test_veto(self):
        e = dict(t90=3.,at=5.,onset=1.)
        d = dict(trail=[],route='51')
        x = dict(at=5.,cal=[.1]*11,signal=[.7],base=3.,clean=dict(time=2.,visible=.3),raw=dict(visible=.35))
        u = dict(mad=.25,q10=2.,q90=3.4)
        x['raw'].update(u)
        x['clean'].update(u)
        m,v = {'m':dict(onset=1.)},dict(at=5.,memoria=u,testigo=u)
        with patch('candidato57.original',return_value=(e,d)):
            self.assertIsNone(decide(m,v,x)[0])
            self.assertEqual(decide(m,v,x,'56')[0],e)
            self.assertLess(decide(m,v,x,'reloj')[0]['t90'],e['t90'])
            self.assertEqual(decide(m,v,None)[0],e)
            e['t90']=6.
            self.assertIsNone(decide(m,v,None)[0])
            with self.assertRaises(ValueError):
                decide(m,v,x,'fallo')

    def test_reposo_solo_puede_vetar(self):
        x = dict(cal=[.1]*11,base=3.,signal=[.7],clean=dict(time=2.))
        a = clock(x)
        x['cal'][9:] = [.98,.03]
        self.assertEqual(clock(x),a)

    def test_permiso(self):
        p = dict(q90=3.,amplitude=.80,visible=.75,null=.01)
        m = dict(calls=[],m=dict(onset=1.))
        v = dict(memoria=p,testigo=p,check=dict(saturation=.001,halves=[3.,3.],confidence=[.7,.8],margins=[.9,.9]))
        x = dict(at=10.8,base=3.,clean=p,raw=p,cal=[.97]*11)
        with patch('candidato57.eligible',return_value=True):
            self.assertTrue(admit(m,v,x))
            self.assertFalse(admit(m,v,dict(x,at=10.7)))
            self.assertFalse(admit(m,v,dict(x,at=11.1)))
            self.assertFalse(admit(m,v,dict(x,raw=dict(p,null=.6))))
            v['check']['margins'][0] = .3
            self.assertFalse(admit(m,v,x))

    def test_mallas(self):
        from gradiente57 import ALL,grids,vector,field
        from malla57 import COARSE
        g = np.random.default_rng(578).normal(size=(3,46,len(ALL)))
        pos = grids(g)
        self.assertEqual([len(set(i)) for i in pos.values()],[25,49,49,81])
        self.assertTrue(set(COARSE).issubset(set(pos['adaptativa49'])))
        for j in pos.values():
            self.assertTrue(np.isfinite(vector(g,j)).all())
            self.assertAlmostEqual(float(field(g,j)[-1].sum()),1.)
        # Nunca seleccionar ubicaciones consultando las candidatas por medir.
        g[:,:,np.setdiff1d(np.arange(len(ALL)),COARSE)] = np.nan
        np.testing.assert_array_equal(grids(g)['adaptativa49'],pos['adaptativa49'])

    def test_gradiente_constante(self):
        from gradiente57 import grids,field,ALL,vector
        g = np.ones((3,46,len(ALL)))
        for ids in grids(g).values():
            self.assertTrue(np.isfinite(vector(g,ids)).all())
            self.assertEqual(abs(field(g,ids)[2]).max(),0.)

    def test_gradiente_control(self):
        from patrones57 import seal
        from perfil57 import report
        record = json.loads((HERE/'datos/Gradientes.json').read_text())
        self.assertEqual(record['seal'],seal())
        self.assertEqual(record['maps'],sum(record['counts'].values()))
        self.assertIn('adaptativa49',report(OUT/'Ejemplo-simulado.mp4'))

    def test_ejemplo(self):
        path = OUT/'Ejemplo-simulado.mp4'
        r = json.loads((HERE/'datos/Ejemplo.json').read_text())
        self.assertEqual(sha256(path.read_bytes()).hexdigest(),r['sha256'])
        text = checked(path)
        for v in ('t90','emision'):
            self.assertIn(f"{r[v]:.2f} s".replace('.',','),text)

if __name__=='__main__':
    unittest.main()
