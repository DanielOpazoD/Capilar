"""Verificaciones sobre los tres bancos completos, con los pesos y el lector base bloqueados."""
from collections import Counter
import unittest
from resolver61 import *
from evaluar61 import score
from balance61 import BANKS
from pixeles61 import extract
from candidato60 import prev
from elegido60 import tag

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)
        cls.config=json.loads((HERE/'Politica.json').read_text())
        cls.rule=cls.config['selected']

    def test_seal(self):
        self.assertEqual(seal(),(HERE/'candado.sha256').read_text().strip())
        self.assertEqual(tag(),self.config['base60'])
        for f in weights():self.assertEqual(digest(f),self.config['pesos'][f.name])

    def test_strict_half_second_and_controls(self):
        r=dict(T=6.,start=2.)
        self.assertFalse(score(r,dict(at=9.,t90=6.5))['hit'])
        self.assertTrue(score(r,dict(at=9.,t90=6.4999))['hit'])
        self.assertTrue(score(r,dict(at=7.99,t90=6.))['early'])
        self.assertTrue(score(dict(r,T=None),dict(at=9.,t90=6.))['fp'])
        self.assertFalse(score(dict(r,T=None),None)['fp'])

    def test_separation(self):
        seeds=set()
        digests=set()
        for name,count in ([('entrena'+str(i),480) for i in range(8)]+
                           [('ajuste0',960),('seguridad0',640),('examen0',1440),('estres0',768),('replica0',1200)]):
            rows=json.loads((ROOT/(name+'.json')).read_text())
            self.assertEqual(len(rows),count)
            ids=Counter(r['seed'] for r in rows)
            self.assertEqual(set(ids.values()),{2} if name=='seguridad0' else {12})
            self.assertFalse(seeds&set(ids))
            seeds.update(ids)
            digests.update(r['sha'] for r in rows)
        self.assertEqual(len(seeds),1004)
        self.assertEqual(len(digests),8848)

    def test_cpu_replay_and_untouched_base(self):
        self.assertEqual(self.rule['family'],'temporal')
        for name in BANKS:
            rows,z=read_bank(name)
            p=read_net(z['x'],weights()[:4],device='cpu',)
            g=optical(**{k:z[k] for k in ('x','q','rest','support')})
            out=combine(rows,z,summary(p),g,self.rule)
            expected=json.loads((ROOT/(name+'-adicionales.json')).read_text())
            additions=[(r['key'],v['t90']) for r,v in zip(rows,out) if v and not r['base']]
            self.assertEqual(additions,[(e['key'],e['new']['t90']) for e in expected])
            for r,v in zip(rows,out):
                if r['base']:self.assertEqual(v,r['base'])
                elif v:
                    self.assertFalse(score(r,v)['fp'])
                    self.assertLessEqual(v['at']-v['onset'],10.)

    def test_negative_interventions(self):
        for name in BANKS:
            table=json.loads((HERE/(name+'.json')).read_text())
            for details in table['falsacion'].values():self.assertEqual(details['survive'],0)

    def test_prefix_pixels(self):
        for name in BANKS:
            for item in json.loads((ROOT/(name+'-adicionales.json')).read_text()):
                path=ROOT/name/'clips'/(item['key']+'.mp4')
                t,im,_=prev.decode(path)
                at=item['new']['at']
                cut=t<=at+1.e-7
                prefix,_=extract(t[cut],im[cut])
                full,_=extract(t,im)
                self.assertIsNotNone(prefix)
                for k in ('x','rest','q','at','onset'):
                    self.assertTrue(np.array_equal(full[k],prefix[k]),item['key'])

if __name__=='__main__':unittest.main(verbosity=2)
