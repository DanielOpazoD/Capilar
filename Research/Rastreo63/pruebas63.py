import csv,json,unittest
import numpy as np
import torch
from inferir63 import HERE,ROOT,OUT,read,predict,paths,digest,cached,old
from ajustar63 import verify
from revision63 import retime,inverse
from evidencia63 import observability
from decision63 import eligible,apply63
from campo63 import read as observe
from evaluar61 import score
from banco63 import SETS

class Contracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)
        cls.p=verify()

    def test_separation(self):
        seeds=set();sha=set()
        for name in [*SETS,'pares','coincide','frontera','replica']:
            rows=json.loads((ROOT/f'{name}.json').read_text())
            now={r['seed'] for r in rows}
            self.assertFalse(now&seeds)
            seeds.update(now)
            keys={r['sha'] for r in rows}
            self.assertEqual(len(keys),len(rows))
            self.assertFalse(sha&keys)
            sha.update(keys)

    def test_temporal(self):
        t=torch.linspace(0.,9.8,64)[None]
        a=torch.linspace(-.75,.75,38)[:,None]
        u=retime(t,a)
        self.assertTrue((torch.diff(u)>0).all())
        self.assertTrue(torch.allclose(inverse(u,a),t.expand_as(u),atol=1.e-5))
        for x in (0,-1):self.assertTrue(torch.allclose(u[:,x],t[:,x].expand(len(u))))

    def test_metrics(self):
        r=dict(T=1.,start=2.)
        self.assertFalse(score(r,dict(at=3.,t90=1.5))['hit'])
        self.assertTrue(score(r,dict(at=2.999,t90=1.))['fp'])
        self.assertTrue(score(dict(T=None),dict(at=8.,t90=1.))['fp'])

    def test_blackout(self):
        d=dict(free=np.full((3,64),12),saturated=np.zeros((3,64)))
        d['saturated'][1,10:14]=8
        d['free'][2,:]=4
        np.testing.assert_array_equal(observability(d,np.array([2.,2.,2.]))[0],[True,False,False])

    def test_no_override(self):
        r=[dict(why=k,at=9.8,onset=0.) for k in ['registro','saturación','veto anterior','registro','registro','registro']]
        z=dict(index=np.arange(6))
        first=dict(t90=6.,at=9.,onset=0.)
        prev=[first,None,None,None,None,None]
        q={k:np.ones(6)*x for k,x in dict(first=.65,event=.95,tail=.01,spread=.3,confidence=.7,confirm=.1).items()}
        q.update(coverage=np.ones(6,bool),estimate=np.array([2.,2.,2.,2.,5.,2.]))
        q['coverage'][3]=False
        self.assertEqual(apply63(r,z,prev,q,self.p),[first,None,None,None,None,dict(at=9.8,onset=0.,t90=2.)])

    def test_numbers(self):
        result=json.loads((HERE/'Resultados.json').read_text())
        with (OUT/'Decisiones.csv').open(encoding='utf-8-sig') as f:r=list(csv.DictReader(f))
        self.assertEqual(len(r),2304)
        self.assertTrue(all(x['t62']==x['t63'] for x in r if x['t62']))
        for label,subset in [('total',r),('intenso',[v for v in r if v['brillo']=='1'])]:
            q=result['groups'][label]['all']
            for k,ref in [('t62','base'),('t63','candidate')]:
                false=sum(bool(x[k]) and bool(int(x['falso'])) for x in subset)
                hits=sum(bool(x[k]) and bool(int(x['acierto'])) for x in subset)
                valid=sum(bool(x[k]) for x in subset)-false
                self.assertEqual((valid,hits,false),tuple(q[ref][m] for m in ('valid','hit','fp')))
        self.assertEqual(sum(bool(int(x['falso'])) and not x['t62'] for x in r),result['groups']['total']['all']['newfp'])

    def test_three_dimensional(self):
        _,z=read('piloto')
        y=z['z'][:2]
        net=predict(y,paths('fin')[:1])
        self.assertEqual(net['flow'].shape,(2,64,8,6,2))
        self.assertTrue((abs(net['flow'])<=4.0001).all())
        self.assertTrue((net['p'].sum(2)<=1.0001).all())
        self.assertTrue((net['spec']>=0).all())

    def test_shield(self):
        from proteccion63 import check,second_lock
        check()
        note=json.loads((HERE/'Proteccion.json').read_text())
        self.assertEqual(note['lock'],second_lock())
        self.assertTrue(note['passes'])
        for file in ['ProteccionRetrospectiva.csv','Replica.csv']:
            with (OUT/file).open(encoding='utf-8-sig') as f:r=list(csv.DictReader(f))
            self.assertTrue(all(x['t62']==x['conProteccion'] for x in r if x['t62']))
            self.assertTrue(all(x['original']==x['conProteccion'] for x in r if x['conProteccion']))
            self.assertEqual(sum(int(x['veto']) for x in r),2)
            self.assertTrue(all(x['banco'] in ('coincide','replica') for x in r if int(x['veto'])))
        self.assertEqual(len(r),320)
        self.assertEqual(len(set(x['mano'] for x in r)),80)
        self.assertEqual(sum(int(x['acierto']) for x in r),20)
        self.assertEqual(sum(int(x['falso']) for x in r),1)

    def test_shield_on_video(self):
        from lector63 import audit
        with (OUT/'Replica.csv').open(encoding='utf-8-sig') as f:r=next(x for x in csv.DictReader(f) if x['veto']=='1')
        msg=audit(ROOT/'replica'/'clips'/(r['clip']+'.mp4'))
        self.assertIn('El reflejo altera el color',msg)

    def test_example(self):
        from lector63 import audit
        rows,z=read('giro')
        with (OUT/'Decisiones.csv').open(encoding='utf-8-sig') as f:
            item=next(v for v in csv.DictReader(f) if v['sha256']==digest(OUT/'ejemplo.mp4'))
        if item['banco']!='giro':rows,z=read(item['banco'])
        idx=next(k for k,r in enumerate(rows) if r['key']==item['clip'])
        j=np.flatnonzero(z['index']==idx)[0]
        x,_=observe(OUT/'ejemplo.mp4')
        np.testing.assert_array_equal(x['z'],z['z'][j])
        msg=audit(OUT/'ejemplo.mp4')
        if json.loads((HERE/'Resultados.json').read_text())['passes']:
            self.assertIn('T90 de %.2f'%float(item['t63']),msg)
        else:self.assertIn('Sin T90 confirmado',msg)

if __name__=='__main__':unittest.main(verbosity=2)
