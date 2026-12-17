"""Resumir recuentos y diferencias emparejadas. Todo se lee localmente."""
from banco60 import HERE,OUT
import json

def report():
    def read(name):
        return json.loads((HERE/f'datos/{name}.json').read_text())
    q = read('Auditoria')
    obj = [read('Conjunto'),read('Elegido'),read('Replica'),q['unicos']]
    clocks = read('Relojes')
    assert q['sello']==clocks['sello']==obj[0]['sello']
    result = dict(motor=q['eleccion'],groups=obj,clocks=clocks['grupos'])
    t = (HERE/'Tabla60.html').read_text()
    (OUT/'Resultados.html').write_text(t.replace('/*DATOS*/{}',json.dumps(result,allow_nan=False,separators=(',',':'))))

if __name__=='__main__':
    report()
