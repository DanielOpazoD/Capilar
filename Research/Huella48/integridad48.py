"""Auditoría conjunta sin tratar la elección de reglas como evidencia independiente."""
from hashlib import sha256
import csv,json
from banco48 import ROOT,OUT,HERE,LEARN,DEV,records
from apoyo48 import TRAIN
from frentes48 import BANK
from examenC48 import sealed

SERIES = [('Mediciones48.csv','Resultados48.json',3720,1032),
          ('Replica48B.csv','Replica48B.json',2160,840),
          ('Final48C.csv','Final48C.json',2160,840)]

def run():
    sealed()
    used = list(records(LEARN+DEV+(TRAIN,BANK['curso'])))
    keys = {r['key'] for _,r in used}
    seeds = {r['seed'] for _,r in used}
    files = {r['sha256'] for _,r in used}
    check = dict(desarrollo=dict(manos=len(seeds),videos=len(used)))
    n = m = 0
    for path,source,number,hands in SERIES:
        with (OUT/path).open(encoding='utf-8-sig') as f:
            z = list(csv.DictReader(f))
        report = json.loads((HERE/'datos'/source).read_text())['total']
        k = {r['video'] for r in z}
        s = {int(r['mano']) for r in z}
        h = {r['sha256'] for r in z}
        assert len(z)==len(k)==len(h)==number and len(s)==hands
        assert not (k&keys or s&seeds or files&h)
        keys |= k
        seeds |= s
        files |= h
        n += number
        m += hands
        for arm in ('47','48') if path==SERIES[0][0] else report['summary']:
            q = report['summary'][arm]
            issued = sum(bool(r['T90_'+arm+'_s' if path==SERIES[0][0] else 'T90_s_'+arm]) for r in z)
            assert issued==q['ok']+q['fp']
            assert sum(int(r['FP_'+arm]) for r in z)==q['fp']
            assert sum(bool(r['T90_simulado_s']) for r in z)==q['yes']
        check[path] = dict(archivos=len(k),manos=len(s),sha256=sha256((OUT/path).read_bytes()).hexdigest())
    check.update(archivos_examen=n,manos_examen=m,duplicados_entre_series=0)
    (HERE/'datos'/'Integridad48.json').write_text(json.dumps(check,indent=2)+'\n')
    print(n,m,check['desarrollo'])

if __name__=='__main__':
    run()
