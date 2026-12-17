"""Fijar la selección del desarrollo y cerrar el acceso a la función de ajuste."""
import json
from elegido60 import tag
from resolver61 import HERE,ROOT,MODELS,seal,weights,save,digest

def main():
    dest=HERE/'candado.sha256'
    if dest.exists():raise FileExistsError('El estudio ya quedó cerrado')
    r=json.loads((ROOT/'desarrollo.json').read_text())
    assert r['videos']==960 and r['hands']==80 and r['external']['hands']==320
    assert all(q['total']['newfp']==0 for q in r['families']) and len(r['families'])==5
    assert len(MODELS)==18
    assert not any((HERE/(n+'.json')).exists() for n in ['examen','estres','replica'])
    r['base60']=tag()
    r['pesos']={f.name:digest(f) for f in weights()}
    save(HERE/'Politica.json',r)
    dest.write_text(seal()+'\n')
    print(r['selected'],seal(),flush=True)

if __name__=='__main__':main()
