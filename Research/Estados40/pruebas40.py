"""Regresiones del estado, independencia de la visita y recuentos de videos."""
import csv
import json
from pathlib import Path
import unittest
import tempfile
import numpy as np
from banco40 import ROOT,SETS,TEST,curve,frames
from banco39 import frames as history
from replica40 import GROUPS
from representacion40 import state,ACTIVE,DONE,STALLED,EMPTY
from politica40 import first,series,policy,timeline,times,veto
from politicaB40 import config,clock,timeline_b
from analizar40 import read
from analizarB40 import read as read_b
from analizarC40 import read as read_c


def load(name):
    def fail(v):
        raise ValueError(v)
    return json.loads((ROOT/(name+'.json')).read_text(),parse_constant=fail)


class Test40(unittest.TestCase):
    def test_threshold(self):
        self.assertEqual(state(.10,.9,4.),DONE)
        self.assertEqual(state(.101,.8,4.),ACTIVE)
        self.assertEqual(state(.15,.16,2.),STALLED)
        self.assertEqual(state(.15,.16,1.999),ACTIVE)
        self.assertEqual(state(.15,.1601,2.),ACTIVE)
        self.assertEqual(state(0.,0.,8.,True),EMPTY)

    def test_transition(self):
        items = list(frames('pares'))
        for a,b in zip(items[::2],items[1::2],strict=True):
            t = a['resume']
            self.assertEqual(a['seed'],b['seed'])
            self.assertEqual(state(curve(t,a),curve(t-2.,a),t),STALLED)
            self.assertAlmostEqual(curve(a['T'],a),.1)
            self.assertEqual(state(curve(a['T'],a),curve(a['T']-2.,a),a['T']),DONE)
            self.assertEqual(state(curve(a['T'],b),curve(a['T']-2.,b),a['T']),STALLED)
            grid = np.arange(0,t,.04)
            np.testing.assert_array_equal(curve(grid,a),curve(grid,b))

    def test_separate(self):
        groups = []
        for name in ('curso','formar','escuela'):
            with np.load(ROOT/(name+'.npz'),allow_pickle=False) as z:
                groups.append(set(z['family'].tolist()))
                self.assertTrue(np.isfinite(z['z']).all())
        groups.extend({r['seed'] for r in history(name)} for name in ('ajuste','riesgo'))
        groups.extend(set(SETS[k]) for k in TEST)
        groups.extend(set(ids) for _,ids in GROUPS.values())
        self.assertEqual(len(set.union(*groups)),sum(map(len,groups)))
        self.assertEqual(sum(len(x) for x in groups[:3]),814)

    def test_different_fingers(self):
        def sample(t,c,onset=4.):
            return dict(m=dict(tick=t,contact=[c,55.],onset=onset,radius_px=15.,reason=''),net={})
        for other in (sample(13,53.),sample(13,33.,4.2),sample(17,33.)):
            self.assertIsNone(list(series([sample(11,33.),other]))[-1][1])
        self.assertIsNotNone(list(series([sample(11,33.),sample(13,34.)]))[-1][1])

    def test_clocks_and_rest(self):
        cfg = config()
        sample = next(x for x in load('cierres') if x['arm']=='40' and x['value'])
        items = load(f"{sample['bank']}/modelo/{sample['key']}")
        event = sample['value']
        tick = event['at']
        correct = next(x for x in items if x['m']['tick']==tick)
        for d in (None,0.,1.e-6,10.):
            changed = dict(correct,rest=d)
            self.assertEqual(times(correct),times(changed))
            self.assertEqual(clock(correct,cfg['params']),clock(changed,cfg['params']))
        self.assertTrue(veto(dict(correct,rest=10.)))
        steps = [dict(x,rest=10.) if 'net' in x else x for x in items]
        self.assertIsNone(first(steps,policy()))
        self.assertEqual(event,first(items,policy()))

    def test_replay(self):
        for letter,expected in [('',32),('B',16)]:
            pairs = load('pares'+letter)
            self.assertEqual(len(pairs),expected)
            self.assertTrue(all(r['identical'] and r['common']>0 for r in pairs))
            replay = load('relectura'+letter)
            self.assertEqual(len(replay),load('resultado'+letter)['locks']['40'+letter]['issued'])
            self.assertTrue(all(a['shortened'] and a['tail'] and a['matches'] for a in replay))

    def test_files(self):
        for suffix,count,positive in [('',704,160),('B',368,96)]:
            digest = load('resultado'+suffix)
            arm = '40'+suffix
            with (ROOT/('cortes'+suffix+'.csv')).open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len({r['key'] for r in rows}),count)
            self.assertEqual(len({(r['key'],r['label']) for r in rows}),len(rows))
            self.assertEqual(digest['states']['all']['n'],count*17)
            for k in ('control','incompleto','antes'):
                neg = [r for r in rows if r['flag']==k]
                v = digest['negatives'][k][arm]
                self.assertEqual(len(neg),v['cuts'])
                self.assertEqual(sum(bool(r[arm]) for r in neg),v['issued'])
            for ref in ('t90','t99'):
                a = [r for r in rows if r['label'].startswith(ref+'_') and float(r['T'])>10.]
                self.assertEqual(len(a),positive*3)
                a = [r for r in a if r['flag']=='observable']
                firsts = {}
                for r in sorted(a,key=lambda q:float(q['stop'])):
                    if r[arm]:
                        firsts.setdefault(r['key'],r)
                metric = digest[ref]['files'][arm]
                self.assertEqual(metric['n'],len({r['key'] for r in a}))
                self.assertEqual(metric['measured'],len(firsts))
                self.assertEqual(metric['hits'],sum(abs(float(r['T'])-float(r[arm]))<.5 for r in firsts.values()))

    def test_no_suffix(self):
        core,b = policy(),config()
        for name in ('cierres','cierresB'):
            for row in load(name):
                if row['arm'] not in ('40','40B') or not row['value']:
                    continue
                base = ROOT/row['bank']
                seq = load(f"{row['bank']}/modelo/{row['key']}")
                with np.load(base/'vistas'/(row['key']+'.npz')) as z:
                    hist = json.loads(str(z['history']))
                if row['arm']=='40':
                    values = timeline(seq,core)
                else:
                    values = timeline_b(zip(seq,hist,strict=True),b)
                event = row['value']
                for item in values:
                    if item['at']<event['at']:
                        self.assertIsNone(item['event'])
                    else:
                        self.assertEqual(item['event'],event)
                        self.assertEqual(item['state'],DONE)
                        self.assertLess(event['instant'],event['at'])

    def test_history(self):
        from politicaC40 import config as cfg
        cfg()
        rows = load('cierresC')
        self.assertEqual(len(rows),2440)
        self.assertEqual(len({r['key'] for r in rows}),1220)
        fp = {}
        for k in ('39C','40C'):
            fp[k] = {r['key'] for r in rows if r['arm']==k and r['false']}
            measured = [r for r in rows if r['arm']==k and r['value'] and not r['false']]
            g = load('resultadoC')['ambas']['locks'][k]
            self.assertEqual(len(measured),g['stats']['measured'])
            self.assertEqual(len(fp[k]),g['false'])
            self.assertEqual(g['stats']['hits'],sum(abs(r['value']['t90']-r['T'])<.5 for r in measured))
        self.assertEqual(fp['39C'],fp['40C'])
        recorded = load('relecturaC')
        self.assertEqual({v['key'] for v in recorded},
                         {r['key'] for r in rows if r['arm']=='40C' and r['value']})
        self.assertTrue(all(a['shortened'] and a['tail'] and a['matches'] for a in recorded))

    def test_crossing_audit(self):
        for k in ('40','40B'):
            a = load('atribucion')[k]['todos']
            event = load('resultado'+k[2:])['locks'][k]
            self.assertEqual(a['n'],event['eligible'])
            self.assertAlmostEqual(a['measured']['mae'],event['mae'])
            self.assertEqual(a['measured']['hit'],event['hit'])

    def test_no_video(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'corto.mp4'
            for fn in (read,read_b,read_c):
                self.assertNotIn('t90_s',fn(path))
            path.write_bytes(b'')
            for fn in (read,read_b,read_c):
                self.assertNotIn('t90_s',fn(path))


if __name__=='__main__':
    unittest.main()
