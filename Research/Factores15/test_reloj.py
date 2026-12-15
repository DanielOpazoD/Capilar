import unittest
from reloj import timeline


class Time(unittest.TestCase):
    def test_cadence(self):
        pts=[j/20 for j in range(60)]
        row={'fps':20,'release':1,'grabado':2,'registro':'completo','t90':1.12,
             'retencion':.4,'copias':26,'id':'A'}
        r=timeline(row,pts)
        self.assertAlmostEqual(r['espera'],.18)
        self.assertAlmostEqual(r['exposiciones'],34)
        with self.assertRaises(ValueError):timeline(row,pts[:-1])
        with self.assertRaises(ValueError):timeline(row,pts[:5]+[0]+pts[6:])
        with self.assertRaises(ValueError):timeline(dict(row,copias=0),pts)
        with self.assertRaises(ValueError):timeline(dict(row,registro='corte'),pts)


if __name__=='__main__':
    unittest.main()
