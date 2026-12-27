"""Generador separado con semillas inéditas para el segundo contraste."""
import json
from pathlib import Path
import sys
import banco30
from banco30 import TEST, SETS

EXTRA={s:(30501+10*i,n,SETS[s][2]) for i,(s,n) in enumerate(zip(TEST,[72,120,60,72,96],strict=True))}


def config():
    SETS.clear()
    SETS.update(EXTRA)
    banco30.register()


def validate(b,primary):
    import identidad30
    report=identidad30.verify(b)
    ids=set()
    seeds=set()
    noise=set()
    hashes=set()
    for src in primary.glob('*/truth.jsonl'):
        with src.open() as f:
            for r in map(json.loads,f):
                ids.add(r['key'])
                seeds.add(r['cfg']['seed'])
                noise.add(r['noiseSeed'])
                hashes.add(r['hash'])
    for s in TEST:
        with (b/s/'truth.jsonl').open() as f:
            for r in map(json.loads,f):
                if r['key'] in ids or r['cfg']['seed'] in seeds or r['noiseSeed'] in noise or r['hash'] in hashes:
                    raise ValueError('Hay solapamiento con el examen inicial')
    (b/'integridad30.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    config()
    b=Path(sys.argv[1])
    task=sys.argv[2]
    if task=='crear':
        banco30.generate(b,sys.argv[3])
    elif task=='observar':
        from observar30 import collect
        collect(b,sys.argv[3],True)
    elif task=='leer':
        s=sys.argv[3]
        from senal30 import extract
        extract(b,s)
        from referencia30 import copy
        from variable29 import measure
        copy(b)
        measure(b,b.parent/'r28',s)
    elif task=='verificar':
        validate(b,Path(sys.argv[3]))
    elif task=='plan':
        from identidad30 import verify
        verify(b,False)
    else:
        raise ValueError('Tarea incorrecta')
