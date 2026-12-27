"""Pruebas adicionales de las salvaguardas y de la prueba de diagnóstico."""
import unittest
from informe41 import read,aggregate
from salvaguarda41 import config
from analizarS41 import read as clip
from banco41 import ROOT


class TestS(unittest.TestCase):
    def test_prefix(self):
        for mode in ('41S','41C'):
            self.assertEqual(config(mode)['mode'],mode)
            for a,b,c in zip(*(iter(read('cierres'+mode[-1])),)*3,strict=True):
                self.assertEqual(a['key'],c['key'])
                self.assertEqual(b['arm'],'40C')
                self.assertEqual(c['arm'],mode)
                if not c['value']:
                    continue
                e = c['value']
                if mode=='41C':
                    self.assertIsNotNone(b['value'])
                    self.assertLessEqual(b['value']['at'],e['at'])
                elif 'proposed_at' in e:
                    self.assertTrue(2<=e['at']-e['proposed_at']<=4)

    def test_compared(self):
        a = aggregate()
        self.assertEqual(a['pairs']['identical'],24)
        self.assertEqual(a['pairs']['premature'],0)
        for mode in ('41S','41C'):
            b = a['checks'][mode]
            for k in ('matches','shortened','tail'):
                self.assertEqual(b['n'],b[k])
            self.assertEqual(a['all'][mode]['fp'],a['all']['40C']['fp'])
            self.assertEqual(a['all'][mode]['measured'],a['gain'][mode]['common']+a['gain'][mode]['added'])
            failed = [r for r in read('cierres'+mode[-1]) if r['arm'] in ('40C',mode) and r['false']]
            self.assertEqual(len({r['key'] for r in failed}),1)
            self.assertEqual(read('resultado'+mode[-1])['negatives']['control'][mode]['bad_files'],0)
        self.assertEqual(len(read('causa')['variants']),48)
        self.assertEqual(sum(a['interventions']['noise']),12)

    def test_reader(self):
        for mode in ('41S','41C'):
            self.assertNotIn('t90_s',clip(ROOT/'archivo_ausente.mov',mode))


if __name__=='__main__':
    unittest.main()
