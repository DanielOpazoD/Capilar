import copy
import json
import unittest

from datos import HERE,training,diagnosis,reference
from selector import vector,route,evaluate
from evaluar import report,ci,METHODS
from confirmacion import separate
from destellos import challenge
from tomas import closeups


class TestSelector(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.train,cls.dev=training()

    def test_denominators(self):
        summary=diagnosis(self.dev)
        self.assertEqual(summary['intervalos']['cruce_y_ajuste'],[83,33])
        self.assertEqual(summary['resumen']['en_margen_sin_cifra'],120)
        self.assertEqual(summary['resumen']['aciertos'],18)
        self.assertEqual(len(self.train),2803)

    def test_independent(self):
        separate()
        self.assertEqual(len({a.seed for _,_,a in closeups()}),120)
        self.assertEqual(len({a.seed for _,_,a in challenge()}),240)

    def test_limits(self):
        row=next(a for a in self.dev if route(a['obs']) is not None)
        r=row['obs']
        name,x=route(r)
        self.assertEqual(len(x),43)
        for k,v in dict(point=True,locked=False,learnedLight=True,state='no_alcanzada',
                        rescued=True,limits=list(METHODS),following=1,fitReps=47,
                        longest=2,spatial='desigual',follow='control_variable').items():
            self.assertIsNone(route({**r,k:v}),k)
        for k,v in [(0,.6),(20,4),(22,0),(23,1),(42,.01)]:
            b=copy.deepcopy(r)
            b['colorFeatures'][k]=v
            self.assertIsNone(route(b))
        self.assertIsNone(vector({'seconds':1,'colorFeatures':[float('nan')]*43}))

    def test_no_labels(self):
        r=next(a['obs'] for a in self.dev if route(a['obs']) is not None)
        self.assertEqual(route(r),route({**r,'t90':14,'id':'personal','operator':'guante'}))

    def test_controls(self):
        base=dict(tipo='control',lectura=True,punto_antes=True,via='')
        result=report([base],METHODS)
        self.assertEqual(result['control']['lecturas'],1)
        self.assertEqual(result['control']['puntuales_antes'],1)
        self.assertEqual(result['control']['puntuales_despues'],1)
        self.assertEqual(result['despues']['n'],0)
        self.assertIsNone(ci(0,0))
        self.assertLess(ci(10,10)[0],.70)


if __name__=='__main__':unittest.main()
