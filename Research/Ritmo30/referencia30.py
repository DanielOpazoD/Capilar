"""Produce la referencia 29 con las observaciones compartidas y pesos anteriores."""
from pathlib import Path
from hashlib import sha256
import sys
import shutil
from banco30 import register,TEST


def copy(b):
    source=b.parent/'r29'
    manifest=Path(__file__).resolve().parents[1]/'Temporal29'/'congelado29.sha256'
    for line in manifest.read_text().splitlines():
        digest,name=line.split()
        if sha256((source/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('Referencia alterada')
        if not (b/name).exists():
            shutil.copyfile(source/name,b/name)
        if sha256((b/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('Copia alterada')


if __name__=='__main__':
    b=Path(sys.argv[1])
    register()
    copy(b)
    from variable29 import measure
    for s in sys.argv[2:] or TEST:
        measure(b,b.parent/'r28',s)
        print('Referencia lista',s,flush=True)
