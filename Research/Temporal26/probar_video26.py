"""Comparar salidas individuales con el lote desde el MP4, incluidas abstenciones."""
from pathlib import Path
import csv
import math
import sys
import torch
from analizar26 import analyze


def verify(w,output):
    torch.set_num_threads(4)
    with (output/'Auditoria.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    tests=[]
    for predicate in [lambda r:r['T26E_s'] and r['T26B_s'],lambda r:r['T26A_s'] and not r['T26E_s'],
                      lambda r:r['T26C_s'] and not r['T26B_s'],lambda r:r['T26E_s'] and not r['T25_s'],
                      lambda r:r['control']=='1',lambda r:r['variante']=='nuloRebote',
                      lambda r:r['variante']=='nuloFijo']:
        sample=[r for r in rows if predicate(r)][:2]
        if not sample:
            raise ValueError('Sin ejemplo para una rama')
        tests.extend(sample)
    for r in tests:
        result=analyze(w/'auditoria/clips'/(r['id']+'.mp4'),w.parent,w)
        for method in ['25','26A','26B','26C','26E']:
            seen=result.get('tiempo'+method+'_s')
            expected=r['T'+method+'_s']
            if (not expected and seen is not None) or (expected and (seen is None or
                    not math.isclose(float(expected),seen,abs_tol=1.e-4))):
                raise ValueError((r['id'],method,expected,seen))
    print('Rutas individuales',len(tests),'con cinco lecturas o abstenciones coincidentes')


if __name__=='__main__':
    verify(*map(Path,sys.argv[1:3]))
