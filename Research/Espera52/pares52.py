"""Dos ejemplos entre los 275 pares con un prefijo común suficientemente largo."""
from base64 import b64encode
import numpy as np
import json
from banco52 import HERE,ROOT,BANK,OUT
from camara49 import profile
from resumen52 import read

def fmt(x):
    return f'{x:.2f} s'.replace('.',',')

def pair(name,hand):
    pairs = json.loads((ROOT/'pares'/f'{hand}.json').read_text())['pairs']
    q, = [p for p in pairs if p['checked'] and (p['decision']['wait'] or p['event'])]
    rows = {r['key']:r for r in read(name)}
    a,b = rows[q['stop']],rows[q['resume']]
    at = q['decision']['start']-a['start']
    assert at<=q['relative']+1.e-7
    end = q['relative']+1./a['fps']
    data = dict(at=at,until=end,frames=q['count'],level=100*(1.-a['level']),fps=a['fps'],trueT=b['T'],clips=[])
    if q['event']:
        assert a['predictions']['52']['fp'] and b['predictions']['52']['early']
        data.update(title='Capilar 52 informó '+fmt(q['event']['t90'])+' en ambos videos',
            note='A los '+fmt(at)+' ya había comunicado dos cifras falsas. Todavía no había evidencia visual para separar los desenlaces. La espera habría evitado anticipar el resultado.')
    else:
        p = b['predictions']['52']
        assert not a['predictions']['52']['value'] and p['ok'] and a['predictions']['51']['fp'] and b['predictions']['51']['fp']
        data.update(title='Capilar 52 aplazó la respuesta en ambos videos',
            note='A los '+fmt(at)+' Capilar 51 ya había dado dos cifras falsas. Capilar 52 esperó. Al final se abstuvo en A y dio '+fmt(p['value']['t90'])+' en B. El error de '+fmt(p['error'])+' en B muestra que reconocer el desenlace y medir bien el tiempo son problemas diferentes.')
    for r in [a,b]:
        movie = (BANK[name][0]/'clips'/(r['key']+'.mp4')).read_bytes()
        x = np.arange(10*r['fps']+1)/r['fps']
        data['clips'].append(dict(start=r['start'],truth=(100.-100.*profile(x,r)).round(5).tolist(),
                        src='data:video/mp4;base64,'+b64encode(movie).decode()))
    print(name,hand,at,end,data['title'],data['note'])
    return data

if __name__=='__main__':
    data = [pair('transferencia',1532051),pair('examen',1531102)]
    page = (HERE/'Pares.html').read_text().replace('/*PARES*/',json.dumps(data,separators=(',',':')))
    (OUT/'Pares.html').write_text(page)
