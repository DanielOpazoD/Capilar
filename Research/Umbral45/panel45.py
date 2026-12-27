"""Panel autónomo con curvas de referencia y cuatro pares de clips sintéticos locales."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import json
import shutil
import sys
import numpy as np
from banco45 import ROOT,curve
from resumen45 import HERE,OUT,get,dataset


def sec(x):
    return f'{x:.2f} s'.replace('.',',')


def examples():
    groups = defaultdict(dict)
    for bank in ('umbral','final'):
        for r in dataset(bank):
            groups[r['seed']][r['group']] = r
    dest = OUT/'ejemplos'
    dest.mkdir(parents=True,exist_ok=True)
    silent = next(k for k,g in groups.items() if not any(v['predictions']['45D']['value'] for v in g.values()))
    for seed,label in [(1455181,'89 / 90 · Acierto'),(1455078,'89 / 90 · Cifra en ambos'),
              (1455003,'89 / 90 · Decisión inversa'),(1455100,'88 / 90 · Con guante'),
              (1453014,'89 / 90 · Acierto'),(1453075,'89 / 90 · Falso positivo'),
              (1453019,'88 / 91 · Con guante'),(silent,'Sin cifra en ambos')]:
        pair = [groups[seed][k] for k in ('parcial','frontera')]
        a,b = pair
        model = '45E' if a['bank']=='final' else '45D'
        t = np.linspace(0.,40.-a['start']-1./a['fps'],521)
        levels = [round(100*(1.-r['level'])) for r in pair]
        curves = [np.round(100.*(1.-curve(t,r)),3).tolist() for r in pair]
        files = []
        for r,stop in zip(pair,levels):
            src = ROOT/r['bank']/'clips'/(r['key']+'.mp4')
            target = dest/f'{seed}-{stop}.mp4'
            shutil.copyfile(src,target)
            assert sha256(target.read_bytes()).hexdigest()==r['sha256']
            files.append('ejemplos/'+target.name)
        vals = [r['predictions'][model] for r in pair]
        times = [p['value']['t90'] if p['value'] else None for p in vals]
        truth = 'El segundo video alcanzó el 90 % a los '+sec(b['T'])+' desde la retirada. '
        if vals[0]['fp']:
            text = (model+' emitió una cifra en la primera toma, que nunca cruzó. Es un falso positivo. '+
                    ('En la segunda el error fue de '+sec(vals[1]['error'])+'.' if vals[1]['ok'] else
                     'Se abstuvo en la toma que sí llegó al umbral.'))
        elif vals[1]['ok']:
            text = model+' se abstuvo en la primera toma. En la segunda midió '+sec(times[1])+' con un error de '+sec(vals[1]['error'])+'.'
        else:
            text = model+' se abstuvo en ambas tomas. Evitó un falso positivo y perdió un cruce real.'
        if vals[1]['ok']:
            text += ' Necesitó '+sec(vals[1]['late'])+' adicionales para confirmar el cruce.'
        yield dict(files=files,curves=curves,levels=levels,start=a['start'],end=float(t[-1]),
                  shape='freno gradual' if a['ramp'] else 'freno brusco',label=model+' · '+label,real=b['T'],
                  seed=seed,fingers=a['n'],glove=a['glove'],times=times,result=truth+text)


def render(preview=False):
    z = get('parcial' if preview else 'Resultados45')
    values = {}
    for k in ('total','brusca','gradual','frontera','umbral','replica','final'):
        if k in z:
            values[k] = {name:z[k][name] for name in ('metrics','pairs','windows','direct')}
    def dump(obj):
        return json.dumps(obj,ensure_ascii=False,allow_nan=False,separators=(',',':'))
    text = (HERE/'panel45.html').read_text()
    text = text.replace('__DATA__',dump(values)).replace('__EXAMPLES__',dump(list(examples())))
    (OUT/'Capilar45.html').write_text(text)
    for source,label in [('leer','Leer'),('comparar','Comparar')]:
        launcher = OUT/(label+'-Capilar45.command')
        shutil.copyfile(HERE/(source+'.sh'),launcher)
        launcher.chmod(0o755)


if __name__=='__main__':
    render('--previa' in sys.argv)
