"""Estadísticas apareadas y elección. Cada cambio de falso se verifica por identidad."""
import json,csv,sys
import numpy as np
from banco60 import HERE,OUT,ROOT,save
from examen60 import main,replica,results,sealed,overview,compare,ARMS
from verificar60 import prepare

DATA = HERE/'datos'
def read(bank,h):
    banks = {k:results(bank.ROOT,k,h) for k in bank.EXAMS}
    rows = sum(banks.values(),[])
    for k,seq in banks.items():
        assert len(seq)==bank.SPLIT[k][1]*bank.SPLIT[k][2]
        assert set(r['seed'] for r in seq)==set(bank.BANK[k][1])
    assert len(rows)==len(set(r['key'] for r in rows))
    by_hash = {}
    for r in rows:
        existing = by_hash.setdefault(r['sha256'],r)
        if existing is not r:
            assert existing['bank']==r['bank']=='limite' and r['seed']==existing['seed']
            assert r['T'] is None and existing['T'] is None
            assert existing['predictions']==r['predictions']
    assert len(by_hash)==(3172 if bank==main else 1144)
    assert len(rows)==(3200 if bank==main else 1144)
    return banks

def changes(rows,k,control='59'):
    a = compare(rows,k,control)
    pairs = [(r['predictions'][control],r['predictions'][k]) for r in rows]
    gains = [q for p,q in pairs if q['ok'] and not p['ok']]
    a.update(aciertos_ganados=sum(q['hit'] and not p['hit'] for p,q in pairs),
        aciertos_perdidos=sum(p['hit'] and not q['hit'] for p,q in pairs),
        aciertos_adicionales=sum(q['hit'] for q in gains),
        mae_adicional=float(np.mean([q['error'] for q in gains])) if gains else None)
    return a

def better(p,q,a,key):
    if a['newfp'] or a['lost'] or q['fp']>p['fp'] or q['hits']<=p['hits']:
        return False
    if key!='zonas' and q['ok']<=p['ok']:
        return False
    if key=='extra':
        return q['mae']<=p['mae'] and a['maes'][0]==a['maes'][1]
    return q['mae']<p['mae'] and a['maes'][1]<a['maes'][0]

def choose():
    seal = sealed()
    banks = read(main,seal)
    rows = sum(banks.values(),[])
    summary = overview(rows,ARMS)
    diff = {k:changes(rows,k) for k in ARMS if k!='59'}
    arm = next((k for k in ('60','zonas','extra') if better(summary['59'],summary[k],diff[k],k)),'59')
    packet = dict(sello=seal,eleccion=arm,resumen=summary,diferencias=diff,
                  aporte_local=changes(rows,'zonas','comun'))
    save(DATA/'Examen.json',packet)
    for k,q in summary.items():
        print(k,*(q[v] for v in ('n','yes','ok','hits','mae','early','fp')))
    print('elección',arm)

def summary(rows,arms,arm):
    def report(group):
        return overview(group,arms)
    overall = dict(manos=len(set(r['seed'] for r in rows)),resumen=report(rows),diferencias=changes(rows,arm))
    part = {}
    for k,u in [('guante',lambda r:bool(r['glove'])),('sin_guante',lambda r:not r['glove']),
                 ('tres_dedos',lambda r:r['n']==3),('dos_dedos',lambda r:r['n']==2),
                 ('brillo',lambda r:r['spec']),('sin_brillo',lambda r:not r['spec']),
                 ('pausa',lambda r:r['variant']=='reanuda'),
                 ('sin_cruce',lambda r:not r['T']),('limite_88_90_final',lambda r:r['bank']=='final' and not r['T'] and
                     .10<(r.get('level') or 0.)<=.120001 and r['variant']=='parcial')]:
        part[k] = report([r for r in rows if u(r)])
    overall.update(grupos=part,estratos={str(t):report([r for r in rows if r['T'] and t<=r['T']<u])
                 for t,u in [(0,3),(3,5),(5,8),(8,10.001)]})
    return overall

def export(name,rows,arm):
    with (OUT/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f)
        w.writerow(['serie','mano','video','sha256','tipo','guante','dedos','brillo','T90_simulado_s',
           'T90_59_s','T90_elegido_s','emision_s','error_s','acierto','falso','prematuro','falso_nuevo',
           'ruta','motivo','lectura_local_disponible','experto_mayor_peso','fraccion_apoyo_local',
           'oferta_segundos_interna','permiso_extra_interno','T90_comun_s','T90_zonas_s'])
        for r in rows:
            p,q = (r['predictions'][k] for k in ('59',arm))
            e = q['value']
            d = r['diag']
            pack = r.get('pack')
            view = pack['local'] if pack else {}
            w.writerow([r[k] for k in ('bank','seed','key','sha256','variant','glove','n','spec','T')]+
                [(p['value'] or {}).get('t90'),(e or {}).get('t90'),e['at']-r['start'] if e else None,
                 q['error'],int(q['hit']),int(q['fp']),int(q['early']),int(q['fp'] and not p['fp']),
                 d['route'],d['why'],int(bool(pack)),view.get('expert'),view.get('stability',[None])[0],
                 view.get('age'),view.get('authorized')]+[(r['predictions'].get(k,{}).get('value') or {}).get('t90')
                 for k in ('comun','zonas')])

def report(second):
    from elegido60 import tag,SELECTED
    arm = SELECTED
    bank = replica if second else main
    h = tag() if second else sealed()
    groups = read(bank,h)
    check = []
    for k,seq in groups.items():
        records = json.loads((bank.ROOT/f'prueba-{arm}-{k}.json').read_text())
        assert records['seal']==h
        for p,r in zip(records['rows'],seq,strict=True):
            assert p['key']==r['key'] and p['closed']==bool(r['predictions'][arm]['value'])
        check.extend(records['rows'])
    rows = [prepare(r,arm) for r in sum(groups.values(),[])]
    arms = tuple(dict.fromkeys(('59',arm)))
    overall = summary(rows,arms,arm)
    overall.update(sello=tag(),eleccion=arm,serie={k:overview(seq,arms) for k,seq in groups.items()},
                  verificacion={k:sum(int(r.get(k,0)) for r in check) for k in ('closed','veto','waits','repeat','separate')})
    name = 'Replica' if second else 'Elegido'
    save(DATA/(name+'.json'),overall)
    export(name,rows,arm)
    print(name,overall['verificacion'],overall['diferencias'])
    if second:
        prior = sum(read(main,sealed()).values(),[])
        for k in ('seed','key','sha256'):
            assert set(r[k] for r in prior).isdisjoint(r[k] for r in rows)
        total = summary(prior+rows,arms,arm)
        total.update(sello=tag(),eleccion=arm)
        save(DATA/'Conjunto.json',total)

if __name__=='__main__':
    if 'elegir' in sys.argv:
        choose()
    else:
        report('replica' in sys.argv)
