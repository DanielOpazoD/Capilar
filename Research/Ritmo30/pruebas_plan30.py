"""Comprobaciones previas sin modelo temporal ni métricas de evaluación."""
from pathlib import Path
import unittest
import numpy as np
from banco30 import design,SETS,deficit
from evaluar26 import group_by_scene


class Design(unittest.TestCase):
    def test_seeds(self):
        ids=set()
        noise=set()
        for s,(_,n,m) in SETS.items():
            rows=list(design(s))
            self.assertEqual(len(rows),n*m)
            for r in rows:
                self.assertNotIn(r['key'],ids)
                self.assertNotIn(r['noiseSeed'],noise)
                ids.add(r['key'])
                noise.add(r['noiseSeed'])

    def test_late(self):
        for s in ['forma30','final30']:
            for group in group_by_scene(list(design(s))):
                rows=[r for r in group.values() if r['shared'] and not r['control'] and not r['lit']]
                if not rows:
                    continue
                self.assertEqual(len(rows),3)
                for t in [0.,.5,rows[0]['knot']]:
                    self.assertLess(np.ptp([deficit(t,r) for r in rows]),1.e-8)
                for r in rows:
                    T=r['cfg']['t90']
                    self.assertAlmostEqual(deficit(T,r),.10)
                    self.assertTrue((np.diff([deficit(t,r) for t in np.linspace(.1,13.5,40)])<0).all())

    def test_no_blood(self):
        from banco29 import envelope
        for r in design('negativos30'):
            self.assertTrue(r['control'])
            self.assertEqual(envelope(2.,r)[0],0.)


if __name__=='__main__':
    unittest.main()
