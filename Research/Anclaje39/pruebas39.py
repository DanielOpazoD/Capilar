"""Pruebas independientes del lector, sus artefactos y los denominadores publicados."""
import csv
import json
from pathlib import Path
import unittest
from unittest.mock import patch
import numpy as np
from prefijos39 import ROOT,TICKS,prefixes
from evidencia39 import same
from modelo39 import matrix,predict,temporal
from entrenar39 import samples
from politica39 import policy
from politicaB39 import first as first_b
from politicaC39 import first as first_c
from calibrarB39 import features
from observar39 import examples
from analizar39 import read as read_a
from analizarB39 import read as read_b
from analizarC39 import read as read_c
from replica39 import GROUPS
from bancoC39 import SETS,new_group
from banco39 import BANKS,seeds

TRIALS = (('resultado','39','',960,360),('replica','39B','B',580,220),('ultima','39C','C',640,240))


def metrics(name):
    def reject(value):
        raise ValueError(value)
    return json.loads((ROOT/(name+'.json')).read_text(),parse_constant=reject)


def reports():
    for title,arm,tag,videos,hands in TRIALS:
        report = metrics(title)
        with (ROOT/(title+'.csv')).open(encoding='utf-8-sig') as f:
            rows = list(csv.DictReader(f))
        yield report,rows,arm,tag,videos,hands


class Reader(unittest.TestCase):
    def test_abstention(self):
        for reader in (read_a,read_b,read_c):
            out=reader(ROOT/'inexistente.mp4')
            self.assertEqual(out['estado'],'sin cifra')
            self.assertNotIn('t90_s',out)

    def test_closed_only(self):
        times=np.arange(0.,15.,1/20.)
        with patch('prefijos39.observe',side_effect=lambda t,a,b: ({'last':t[-1]},len(a))):
            seq=list(prefixes(times,times,times))
        self.assertEqual([v[0] for v in seq],[7,9,11,13])
        for tick,meta,n in seq:
            self.assertAlmostEqual(tick,meta['last'])
            self.assertEqual(n,20*tick+1)
        self.assertEqual(TICKS[-1],39)

    def test_identity(self):
        a=dict(tick=9,onset=3.,contact=[30,20],radius=10)
        b=dict(a,tick=11)
        self.assertTrue(same(a,b))
        for change in [dict(tick=15),dict(onset=3.5),dict(contact=[40,20]),dict(radius=15)]:
            self.assertFalse(same(a,dict(b,**change)))

    def test_no_labels_or_prep_in_time(self):
        q=next(x['obs'] for _,vs in examples('ajuste') for x in vs if 'obs' in x)
        changed=dict(q,rest_ratio=34.,rest_gap=100.)
        self.assertEqual(temporal(q),temporal(changed))
        self.assertEqual(features(q),features(changed))
        a,b=predict([q,changed])
        for k in ('direct','adjusted','native','anchor'):
            self.assertEqual(a[k],b[k])
        self.assertFalse(set(temporal(q)).intersection({'key','T','start','rest','kind','tick','seed'}))
        with self.assertRaises(ValueError):
            matrix([q],['rest_gap'])
        for name in ('prueba','borde','replica','ultima','ajuste','riesgo'):
            with self.assertRaises(ValueError):
                next(samples(name))

    def test_no_lookahead(self):
        paths=sorted((ROOT/'ajuste/escalas').glob('*.json'))
        for selector in (first_b,first_c):
            self.assertIsNone(selector([]))
            for path in paths:
                seq=json.loads(path.read_text())
                event=selector(seq)
                if event:
                    break
            self.assertTrue(event)
            previous=[x for x in seq if x['meta']['tick']<event['at']]
            now=seq[len(previous)]
            self.assertIsNone(selector(previous))
            self.assertEqual(event,selector(previous+[now,{}]))
            corrupted={**now,'extra':dict(now['extra'],time=float('nan'))}
            self.assertIsNone(selector(previous+[corrupted]))

    def test_separation(self):
        groups=[set(seeds(k)) for k in BANKS]+[set(v) for v in GROUPS.values()]
        groups.extend(set(v[1]) for v in SETS.values())
        self.assertEqual(len(set.union(*groups)),sum(map(len,groups)))
        prior=GROUPS.copy()
        self.assertEqual(new_group('ultima',1170001)[0]['seed'],1170001)
        self.assertEqual(GROUPS,prior)
        self.assertEqual(set(policy()),{'hashes','main','strict'})


class Outcomes(unittest.TestCase):
    def test_denominators_and_timing(self):
        for report,rows,key,tag,videos,hands in reports():
            self.assertEqual(len(rows),report['total']['cuts'])
            self.assertEqual(len({(r['key'],r['label']) for r in rows}),len(rows))
            self.assertEqual(len({r['key'] for r in rows}),videos)
            self.assertEqual(len({r['group'] for r in rows}),hands)
            grouped={}
            for r in rows:
                if r['flag']=='límite':
                    self.assertFalse(r[key] or r['38c'])
                    continue
                if r[key]:
                    self.assertLessEqual(float(r['at'+key]),float(r['stop'])+1.e-7)
                    self.assertAlmostEqual(float(r['start'+key])+float(r[key]),float(r['instant'+key]))
                    self.assertLess(float(r['instant'+key]),float(r['at'+key]))
                grouped.setdefault(r['key'],[]).append(r)
            for group in grouped.values():
                locked=None
                for r in sorted(group,key=lambda x:float(x['stop'])):
                    current=tuple(r[k] for k in (key,'start'+key,'instant'+key,'at'+key))
                    if locked:
                        self.assertEqual(current,locked)
                    if r[key]:
                        locked=current

    def test_success_and_safety(self):
        for report,rows,key,tag,_,_ in reports():
            for arm in ('38c',key):
                false=[r for r in rows if r['flag'] in ('control','antes','incompleto') and r[arm]]
                measured=report['safety']['all'][arm]
                self.assertEqual([len(false),len({r['key'] for r in false}),len({r['group']for r in false})],
                                 [measured['cuts'],measured['files'],measured['hands']])
                for ref in ('t90','t99'):
                    targets=[r for r in rows if r['label'].startswith(ref+'_') and float(r['T'])>10.]
                    useful=[r for r in targets if r['flag']=='observable']
                    self.assertEqual(len(targets)-len(useful),report[ref]['absent'])
                    e=[abs(float(r[arm])-float(r['T'])) for r in useful if r[arm]]
                    published=report[ref]['pooled'][arm]
                    self.assertEqual(len(useful),published['n'])
                    self.assertEqual(len(e),published['measured'])
                    self.assertEqual(sum(x<.5 for x in e),published['hits'])
                    self.assertEqual(sum(x>=1. for x in e),published['over1'])
                    if e:
                        self.assertAlmostEqual(sum(e)/len(e),published['mae'])

    def test_video_replay(self):
        for title,key,tag,count,_ in TRIALS:
            a=metrics(title)['audit'][key]
            r=metrics('relecturas'+tag)
            self.assertEqual(a['total'],count)
            self.assertGreater(r['n'],0)
            self.assertEqual(r['n'],a['issued'])
            for k in ('frames','identical','tail'):
                self.assertEqual(r[k],r['n'])
            if tag:
                self.assertEqual(r['full'],r['n'])
            else:
                self.assertLess(r['max_delta'],.00001)
                self.assertEqual(r['at'],r['n'])
                self.assertEqual(r['onset'],r['n'])


if __name__=='__main__':
    unittest.main(verbosity=2)
