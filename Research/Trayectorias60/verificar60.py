"""Reproducir los pasos de cada espera y cada emisión con un recorte físico independiente."""
import json,os,sys,time,tempfile
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from banco60 import save
from candidato60 import run as read,decide
from preparar51 import files,pool_init
from referencia36 import cut
from verificar59 import equivalent as same,trace

def equivalent(a,b):
    return same(a,b) and (not a or (a.get('via60'),a.get('experto60'))==(b.get('via60'),b.get('experto60')))

def check(job):
    root,k,r,seal,arm = job
    def run(path):
        return read(path,arm)
    folder = root/k
    key = r['key']
    path = files(folder,r)[0]
    dest = root/('pruebas-'+arm)/(key+'.json')
    if dest.exists() and seal!='piloto':
        packet = json.loads(dest.read_text())
        assert packet['seal']==seal
        return packet['proof']
    m,e,d = r['reader'],r['predictions'][arm]['value'],r['diag']
    proof = dict(key=key,closed=False,waits=0,separate=0)
    extra = []
    assert r["sha256"]==__import__("hashlib").sha256(path.read_bytes()).hexdigest()
    for j,p in enumerate(m['calls']):
        if d['route']=='51' and e and p['at']<e['at']-1.e-7:
            extra.append(p['at'])
            continue
        clip = dict(m,**{name:m[name][:j+1] for name in ('trust','calls','ix','selection','estimaciones')})
        # La rama heredada no puede adelantarse. El reloj nuevo solo se evalúa
        # en la visita aprobada, jamás con la observación de una visita posterior.
        when = r.get('obs56')
        if when and when['at']>p['at']+1.e-7:
            when = None
        light = r.get('obs57')
        if light and light['at']>p['at']+1.e-7:
            light = None
        visit = r.get('x')
        if visit and visit['at']>p['at']+1.e-7:
            visit = None
        w = r.get('w')
        if w and w['at']>p['at']+1.e-7:
            w = None
        pack = r.get('pack') if w else None
        v,a = decide(clip,when,light,visit,w,pack,arm)
        assert a['wait']==d['wait'] and trace(a)==trace(d)[:j+1],(key,j,trace(a),trace(d))
        assert equivalent(v,e if e and e['at']<=p['at']+1.e-7 else None),(key,j,v,e)
    if not e and not d['wait'] and 'veto_at' not in d:
        return proof
    with tempfile.TemporaryDirectory() as tmp:
        def replay(at,slot):
            q = Path(tmp)/f'prefijo-{slot}.mp4'
            cut(path,q,int(np.floor(at*r['fps']+1.e-6))+1)
            return run(q)
        for j,at in enumerate(extra):
            q,_ = replay(at,'anterior'+str(j))
            assert not q,(key,q,e)
            proof['separate'] += 1
        for j,s in enumerate(d['trail']):
            if s['action']=='esperar':
                q,a = replay(s['at'],j)
                assert not q and a['wait']==d['wait'] and trace(a)==trace(d)[:j+1],(key,j,q,trace(a),trace(d))
                proof['waits'] += 1
        if 'veto_at' in d:
            q,a = replay(d['veto_at'],'veto')
            assert not q and a['route']==d['route'],(key,q,a)
            proof['veto'] = True
        if e:
            assert e['instant']<=e['at']+1.e-7 and e['t90']>0. and e['at']-e['onset']<=10.+1.e-7,key
            assert e['at']<=r['start']+10.+1.e-7,key
            q,a = replay(e['at'],'cierre')
            assert equivalent(e,q) and trace(a)==trace(d) and a['route']==d['route'],(key,e,q,trace(a),trace(d))
            proof['closed'] = True
        # Repetir también la trayectoria completa en toda ampliación y en una muestra prefijada.
        proof['repeat'] = bool(d['route'] in ('adicional 56','adicional 57','veto 57','adicional 58B','veto 58','adicional 59','adicional 60') or int(key[:4],16)%12==0)
        if proof['repeat']:
            q,a = run(path)
            assert equivalent(e,q) and trace(a)==trace(d) and a['route']==d['route'],(key,e,q,trace(a),trace(d))
    save(dest,dict(proof=proof,seal=seal))
    return proof

def prepare(r,arm):
    e,d = decide(r['reader'],r.get('obs56'),r.get('obs57'),r.get('x'),r.get('w'),r.get('pack'),arm)
    assert equivalent(e,r['predictions'][arm]['value'])
    return dict(r,diag=d)

def prove(pilot,repeat,arm):
    from examen60 import main,replica,results,sealed
    if repeat:
        from elegido60 import tag
        h = tag()
    else:
        h = 'piloto' if pilot else sealed()
    b = replica if repeat else main
    (b.ROOT/('pruebas-'+arm)).mkdir(exist_ok=True)
    start = time.monotonic()
    pool_init()
    with ProcessPoolExecutor(int(os.getenv('NCPU','8')),initializer=pool_init) as pool:
        for k in (('piloto','ensayo') if pilot else b.EXAMS):
            while not (b.ROOT/f'resultados-{k}.json').exists():
                time.sleep(1.)
            items = results(b.ROOT,k,h)
            tasks = [(b.ROOT,k,prepare(r,arm),h,arm) for r in items]
            out = list(pool.map(check,tasks))
            save(b.ROOT/f'prueba-{arm}-{k}.json',dict(seal=h,rows=out))
            print(k,len(out),round(time.monotonic()-start,1),flush=True)

if __name__=='__main__':
    prove('piloto' in sys.argv,'replica' in sys.argv,sys.argv[1])
