"""Pruebas rápidas independientes del banco y de los resultados de Capilar."""
from collections import Counter
import contextlib
import io
import math
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Factores15.escenas import Camera, FAMILIES, SEEDS, SITES, Take, bundle, plan, render_group
from Research.Factores15.crear import options
from Research.Factores15.contrastes import lights


class Simulator(unittest.TestCase):
    def test_panels(self):
        seeds=set()
        for name in SEEDS:
            cases=plan(name)
            self.assertEqual(cases,plan(name))
            fresh={a.seed for g,i,a in cases}
            self.assertTrue(fresh.isdisjoint(seeds))
            seeds.update(fresh)
            if name in ('prueba','replica'):
                cells=Counter((int(a.duration),a.family,a.site in SITES[1],a.operator=='sin_guante')
                              for g,i,a in cases if a.kind=='completo')
                self.assertEqual(len(cells),160)
                self.assertEqual(set(cells.values()),{3})
                self.assertEqual(sum(a.kind=='corte' and a.recording<a.duration for g,i,a in cases),80)
                self.assertEqual(sum(a.kind=='control' for g,i,a in cases),240)
        self.assertEqual(len(seeds),2472)
        self.assertTrue(seeds.isdisjoint(a.seed for _,_,a in lights()))
        self.assertEqual(len(bundle(plan('cruces'))),224)
        self.assertEqual(len(bundle(plan('pares'))),360)

    def test_recovery(self):
        for family in FAMILIES:
            for i in range(30):
                c=Camera(Take(i,'basal','gris',family,5,20,1,.1))
                self.assertAlmostEqual(c.recovery(1),.1,places=10)
                samples=[c.recovery(t) for t in [0,.25,.5,.999,1,1.001,2,4,10]]
                self.assertTrue(all(a>b for a,b in zip(samples,samples[1:])))
                self.assertAlmostEqual(samples[0],1)

    def test_exposures(self):
        c=Camera(Take(1,'basal','azul','simple',5,20,1,.1,repeat=.4))
        self.assertEqual([c.digital(bytes([i]),t,t) for i,t in enumerate([.4,.52,.71,.89,.91])],
                         [bytes([i]) for i in (0,1,1,1,4)])
        self.assertEqual(c.copies,2)

    def test_cli(self):
        with TemporaryDirectory() as d:
            path=str(Path(d)/'salida')
            for args in [['--t90','nan'],['--t90','0'],['--control','--t90','1'],['--control','--fps','0']]:
                with contextlib.redirect_stderr(io.StringIO()),self.assertRaises(SystemExit):
                    options([path]+args)
            _,control=options([path,'--control','--escena','vecino'])
            gain=np.ones((5,5,3))
            Camera(control[0]).prepare(0,gain,None,None,False)
            self.assertFalse(np.any(gain))
            _,pair=options([path,'--t90','6','--despues','4','--comparar-crf','22','--fps','25'])
            self.assertEqual(pair[0].kind,'corte')
            with contextlib.chdir(d):
                rows=render_group([('demo',i,a) for i,a in enumerate(pair)])
                self.assertEqual(rows[0]['sha_rgb'],rows[1]['sha_rgb'])
                self.assertEqual(rows[0]['fps'],25)
                self.assertNotEqual(Path('build/demo/0000.mp4').read_bytes(),Path('build/demo/0001.mp4').read_bytes())
                self.assertTrue(0<rows[0]['t90_continuo']-rows[0]['t90_visible']<.04)


if __name__=='__main__':
    unittest.main()
