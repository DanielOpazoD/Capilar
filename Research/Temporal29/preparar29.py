"""Reproduce 27 y 28D como referencias fijas con huellas anteriores a la ronda."""
from pathlib import Path
from hashlib import sha256
from shutil import copyfile
import sys

from banco29 import SETS,register


def copy_models(g,h):
    parent=Path(__file__).resolve().parent.parent/'Adaptacion28'
    for suffix in ('','B','C'):
        for line in (parent/f'congelado{suffix}.sha256').read_text().splitlines():
            expected,name=line.split()
            path=g/name
            if sha256((h/name).read_bytes()).hexdigest()!=expected:
                raise ValueError('El lector de referencia ha cambiado')
            if not path.exists():
                copyfile(h/name,path)
            if sha256(path.read_bytes()).hexdigest()!=expected:
                raise ValueError('No se reprodujo el lector 28D')


def run(g,h,s):
    register()
    _,n,m=SETS[s]
    if len(list((g/s/'cache').glob('*.npz')))!=n*m:
        raise ValueError('Faltan observaciones')
    if s=='ritmos':
        from extraer27 import extract
        extract(g,g,s)
        from campo26 import cache
        (g/'rgb').mkdir(exist_ok=True)
        cache(g/'rgb',s,g)
    else:
        from replica28 import prepare
        from limpiar28 import predict
        z=h.parent/'r27'
        copy_models(g,h)
        prepare(g,z,s)
        predict(g,z,s)
    print('Listo',s,flush=True)


if __name__=='__main__':
    for s in sys.argv[3:]:
        run(Path(sys.argv[1]),Path(sys.argv[2]),s)
