"""Integridad del expediente, reproducibilidad del lector y límites de la nueva evidencia."""
import csv,json,unittest,tempfile
from pathlib import Path
import numpy as np
from banco60 import OUT,HERE,pool_init
from examen60 import sealed
from elegido60 import tag,SELECTED
from leer60 import checked
from candidato60 import prev,visit,decide,run,BASE,earlier,compute
from zonas60 import register
from soporte60 import follow
from perfil60 import profile
from extraer60 import decode_at
from politica60 import blend
from verificar60 import equivalent

def data(k):
    return json.loads((HERE/'datos'/(k+'.json')).read_text())

class Pruebas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pool_init()
        cls.path = OUT/'Ejemplo-1.mp4'
        cls.args0 = visit(cls.path,control=True)
        cls.t,cls.im,cls.raw = prev.decode(cls.path)
        cls.z = prev.read(cls.t,cls.im,cls.raw,prev.initial_frame(cls.path))

    def test_sellos_y_criterios(self):
        s = data('Examen')
        self.assertEqual(s['sello'],sealed())
        self.assertEqual(s['eleccion'],SELECTED)
        self.assertEqual(s['diferencias'][SELECTED]['newfp'] if SELECTED!='59' else 0,0)
        for k in ('Elegido','Replica','Conjunto'):
            a = data(k)
            self.assertEqual(a['sello'],tag())
            self.assertEqual(a['eleccion'],SELECTED)
            u,v = (a['resumen'][n] for n in ('59',SELECTED))
            self.assertEqual(a['diferencias']['lost'],0)
            self.assertEqual(a['diferencias']['newfp'],0)
            self.assertEqual(v['fp'],u['fp'])
            self.assertEqual(v['ok']+v['silent']+v['fp'],v['n'])
            if 'verificacion' in a:
                self.assertEqual(v['ok']+v['fp'],a['verificacion']['closed'])
        self.assertEqual(data('Auditoria')['unicos']['resumen'][SELECTED]['n'],4316)

    def test_parejas_archivos_y_grupos(self):
        keys,ids,hashes = set(),set(),{}
        for name in ('Elegido','Replica'):
            with (OUT/(name+'.csv')).open(encoding='utf-8-sig') as stream:
                obs = list(csv.DictReader(stream))
            hands = {r['mano'] for r in obs}
            self.assertFalse(hands&ids)
            ids.update(hands)
            stat = data(name)['resumen'][SELECTED]
            self.assertEqual(stat['hits'],sum(int(r['acierto']) for r in obs))
            self.assertEqual(stat['fp'],sum(int(r['falso']) for r in obs))
            for r in obs:
                self.assertNotIn(r['video'],keys)
                keys.add(r['video'])
                self.assertEqual(hashes.setdefault(r['sha256'],r['mano']),r['mano'])
                if r['T90_59_s']:
                    self.assertTrue(r['T90_elegido_s'])
                if r['T90_elegido_s']:
                    self.assertLessEqual(float(r['emision_s']),10.000001)
                if r['error_s']:
                    self.assertEqual(float(r['error_s'])<.5,bool(int(r['acierto'])))
                self.assertEqual(int(r['falso_nuevo']),0)
        self.assertEqual((len(keys),len(ids),len(hashes)),(4344,560,4316))

    def test_recorte_y_perfil(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'base.mp4'
            path.write_bytes(self.path.read_bytes())
            output = Path(profile(path).splitlines()[-1])
            with output.open(encoding='utf-8-sig') as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows),1150)
            for j in range(0,len(rows),25):
                frame = rows[j:j+25]
                self.assertAlmostEqual(sum(float(r['peso_optico']) for r in frame),1.,places=5)
                self.assertEqual(len({(r['fila'],r['columna']) for r in frame}),25)
                for r in frame:
                    self.assertLessEqual(max(float(r[k]) for k in ('cuadro_s','vecino1_s','vecino2_s')),
                                         float(r['visita_s'])+.000001)
            self.assertIn('T90 óptico estimado',checked(path))

    def test_sin_futuro(self):
        cut = self.args0[-1]['at']
        x = register(self.t,self.raw,self.z,cut,True)
        use = self.t<=cut+1.e-7
        y = register(self.t[use],self.raw[use],self.z,cut,True)
        for k in x:
            self.assertTrue(np.array_equal(x[k],y[k]))
        stamps = np.unique(x['triplets'])
        t,raw = decode_at(self.path,stamps)
        self.assertTrue(np.allclose(t,stamps,rtol=0.,atol=.0001))
        self.assertTrue(np.array_equal(raw,self.raw[np.searchsorted(self.t,stamps-1.e-5)]))

    def test_incompatibilidad_y_control(self):
        m,v,l,x,w,pack = self.args0
        earlier_event = earlier(m,v,l,x,w,BASE)[0]
        later = dict(pack,at=pack['at']+.2)
        self.assertEqual(earlier_event,decide(m,v,l,x,w,later,'60')[0])
        self.assertEqual(earlier_event,decide(m,v,l,x,w,None,'60')[0])
        self.assertEqual(earlier_event,decide(*self.args0,'59')[0])
        e,d = decide(*self.args0,SELECTED)
        self.assertTrue(equivalent(e,run(self.path,SELECTED)[0]))
        self.assertLessEqual(e['instant'],e['at']+1.e-7)
        self.assertLessEqual(e['at']-e['onset'],10.000001)
        self.assertAlmostEqual(sum(pack['local']['weights']),1.,places=5)
        with self.assertRaises(ValueError):
            decide(*self.args0,'inexistente')

    def test_reposo_y_tiempo(self):
        m,v,l,x,w,_ = self.args0
        args = (self.z,(self.t,self.im,self.raw),m,v,l,x)
        no_rest = dict(w,pre=[0.]*len(w['pre']))
        a,b = [compute(*args,record)['local'] for record in (w,no_rest)]
        for k in ('age','weights','c','risk','hit','expert'):
            self.assertEqual(a[k],b[k])
        self.assertFalse(b['authorized'])

    def test_sin_textura(self):
        im = np.full((12,160,90,3),122.,dtype='f')
        pos = np.stack([prev.grid(self.z['m'],np.zeros(2))[:25]]*len(im))
        shift,support = follow(im,pos,15.,6)
        self.assertFalse(shift.any())
        self.assertFalse(support.any())

    def test_relojes_y_desglose(self):
        q = data('Relojes')
        self.assertEqual(q['sello'],tag())
        for group in q['grupos']:
            for detail in group.values():
                if detail is None:
                    continue
                self.assertEqual(len(detail['tabla']),11)
                self.assertAlmostEqual(sum(t['peso'] for t in detail['tabla']),1.,places=6)
                self.assertEqual(sum(t['principal'] for t in detail['tabla']),detail['n'])
                self.assertEqual(detail['lector']['aciertos']+detail['posibles_perdidos']+detail['sin_acierto'],detail['n'])
                self.assertEqual(detail['n']-detail['sin_acierto']-detail['solo_mezcla'],detail['uno_o_mas'])
        b = data('Barreras')
        self.assertEqual(b['sello'],tag())
        self.assertEqual(b['positivos']['estado'],data('Auditoria')['total']['terminal'])
        for key in ('positivos','controles'):
            self.assertEqual(b[key]['n'],sum(b[key]['estado'].values()))

    def test_estres_separado(self):
        e = data('Estres')
        self.assertEqual(e['sello'],tag())
        for group in ('fijo','elastico'):
            self.assertEqual(e[group]['diferencias']['newfp'],0)
            self.assertEqual(e[group]['resumen'][SELECTED]['n'],480)
        self.assertEqual(data('Material')['comunes'],e[SELECTED]['comunes'])
        self.assertEqual(data('Asignacion')['n'],data('Componentes')['total']['aplicables'])

    def test_rechazar_desfase_y_exceso_de_duracion(self):
        from unittest.mock import patch
        from leer60 import checked
        with patch('leer60.equivalent',return_value=False):
            self.assertNotIn('T90 óptico estimado',checked(self.path))
        with patch('leer60.subprocess.check_output',return_value='40.5'):
            with self.assertRaises(ValueError):
                checked(self.path)

    def test_controles_y_geometria_conocida(self):
        v = data('Controles')
        self.assertEqual(v['sello'],tag())
        controls = v['pruebas']
        self.assertEqual(len(controls),12)
        self.assertEqual(len({(r['ejemplo'],r['condicion']) for r in controls}),12)
        self.assertFalse(any(row[k] for row in controls for k in ['59',SELECTED]))
        result = data('PosicionConocida')
        self.assertEqual(result['sello'],tag())
        self.assertEqual(result['examen']['n'],data('Asignacion')['n'])
        for key in ('fijo','elastico'):
            self.assertEqual(result[key]['n'],data('Material')[key]['total']['n'])
            self.assertEqual(result[key]['aciertos'][1]-result[key]['aciertos'][0],
                             result[key]['mejora']-result[key]['pierde'])

    def test_recorte_corto_sin_cifra(self):
        import subprocess
        with tempfile.TemporaryDirectory() as tmp:
            clip = Path(tmp)/'corto.mp4'
            subprocess.run(['ffmpeg','-v','error','-nostdin','-i',str(self.path),'-map','0:v:0',
                 '-t','3.66','-c:v','copy',str(clip)],check=True)
            msg = checked(clip)
            self.assertIn('Sin T90 confirmado',msg)
            self.assertIn('demasiado corto',msg)
            self.assertNotIn('sin fecha',msg)
            with self.assertRaisesRegex(ValueError,'Faltan imágenes'):
                profile(clip)

    def test_cota(self):
        rng = np.random.default_rng(60)
        c,p = rng.uniform(1.,9.,(32,11)),rng.normal(size=(32,40))
        ages,w,*_ = blend(c,p)
        self.assertTrue(np.all(np.abs(ages-c[:,0])<=.54001))
        self.assertTrue(np.allclose(w.sum(1),1.))
        self.assertTrue(np.all(w>=0.))

if __name__=='__main__':
    unittest.main()
