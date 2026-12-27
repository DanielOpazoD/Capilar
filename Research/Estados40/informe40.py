"""Informe portátil con las trayectorias observadas. Solo se incluyen datos simulados."""
from collections import defaultdict
from pathlib import Path
import json
import csv
import shutil
from banco40 import ROOT,frames,curve
from replica40 import scenes

DEST = ROOT.parents[2]/'outputs/Capilar-40'


def data(suffix):
    base = 'gemelos' if suffix else 'pares'
    specs = {r['key']:r for r in (scenes(base) if suffix else frames(base))}
    def load(name):
        return json.loads((ROOT/(name+suffix+'.json')).read_text())
    visits = defaultdict(list)
    with (ROOT/f'estados{suffix}.csv').open() as f:
        for v in csv.DictReader(f):
            if v['bank']==base:
                visits[v['key']].append([int(v['tick']),int(v['truth']),int(v['state']),v['reason']])
    pairs = load('pares')
    replay = load('relectura')
    examples = []
    for j,r in enumerate(pairs,1):
        a,b = r['a'],r['b']
        u,v = specs[a],specs[b]
        lines = [[round(100*(1.-float(curve(i*.1-u['start'],s))),2) for i in range(401)] for s in (u,v)]
        examples.append(dict(index=j,a=a,b=b,at=round(r['end'],3),settle=round(u['pause']+u['start'],3),
              start=u['start'],t90=round(u['T'],3),traces=[visits[a],visits[b]],lines=lines,
              success=int(r['recognized'])+int(r['done'])+int(r['stalled_after'])))
    best = max(range(len(examples)),key=lambda i:examples[i]['success'])
    audit = dict(n=len(pairs),same=sum(r['identical'] for r in pairs),
                 frames=sum(r['common'] for r in pairs),recognized=sum(r['recognized'] for r in pairs),
                 correct_stop=sum(r['stalled_after'] for r in pairs),premature=sum(r['premature'] for r in pairs),
                 replays=len(replay),exact=sum(all(r[k] for k in ('matches','shortened','tail')) for r in replay))
    return dict(base=base,examples=examples,best=best,audit=audit,result=load('resultado'),
                key='40'+suffix,suffix=suffix,files=368 if suffix else 704,hands=144 if suffix else 272)


def render(final=True):
    DEST.mkdir(parents=True,exist_ok=True)
    banks = [data(s) for s in ('','B') if final or not s]
    if not final:
        banks += banks
    raw = Path(__file__).with_name('informe40.html').read_text()
    output = raw.replace('__DATOS__',json.dumps(banks,ensure_ascii=False,allow_nan=False,separators=(',',':')))
    c = json.loads((ROOT/'resultadoC.json').read_text())['ambas']
    output = output.replace('__HISTORICO__',json.dumps(c,ensure_ascii=False,allow_nan=False))
    (DEST/'Capilar40.html').write_text(output)
    shutil.copy2(Path(__file__).with_name('Capilar40C.command'),DEST/'Capilar40C.command')
    shutil.copyfile(ROOT/'cortesC.csv',DEST/'cortesC.csv')
    for suffix in (('','B') if final else ('',)):
        for name in ('estados','cortes'):
            f = ROOT/(name+suffix+'.csv')
            shutil.copyfile(f,DEST/f.name)
        cmd = 'Capilar40'+suffix+'.command'
        shutil.copy2(Path(__file__).with_name(cmd),DEST/cmd)


if __name__=='__main__':
    import sys
    render('--previa' not in sys.argv)
