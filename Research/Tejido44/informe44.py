"""Visualización autocontenida. Las métricas se derivan de los cierres auditados."""
from collections import defaultdict
import json
import shutil
from resumen44 import OUT,HERE,ROOT,get,groups,all_rows


def block(rows,summary):
    membership = defaultdict(list)
    for k,subset in groups(rows).items():
        for r in subset:
            membership[r['key']].append(k)
    values = []
    for r in rows:
        for m,p in r['predictions'].items():
            if p['ok'] and m in summary['metrics']['total']:
                e = p['value']
                values.append([membership[r['key']],m,r['T'],e['t90'],p['late'],e['branch']=='rápido',r['seed']])
    return dict(metrics=summary['metrics'],values=values)


def render(page,data):
    html = (HERE/'panel44.html').read_text()
    page.write_text(html.replace('__CAPILAR__',json.dumps(data,allow_nan=False,separators=(',',':'))))


def build():
    a,b,c = all_rows()
    stats = get('Resultados44')
    sets = dict(main=a+b,first=a,second=b,third=c,fourth=get('seguridad'),brief=[r for r in a+b+c if r['bank'].startswith('breves')])
    sets.update(all=a+b+c+sets['fourth'],rapid=sets['brief']+sets['fourth'])
    render(OUT/'Capilar44.html',{k:block(v,stats[k]) for k,v in sets.items()})
    shutil.copyfile(ROOT/'Resultados44.json',OUT/'Resultados44.json')
    shutil.copyfile(HERE/'README.md',OUT/'Informe44.md')
    shutil.copyfile(HERE/'Metodo44.md',OUT/'Metodo44.md')
    shutil.copy2(HERE/'leer.sh',OUT/'Leer-Capilar44.command')


if __name__=='__main__':
    build()
