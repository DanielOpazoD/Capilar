"""Reejecuta 26C con sus pesos congelados y el mismo registro de cada video."""
from pathlib import Path
import shutil
import sys
from evaluar26 import COUNTS
import campo26
import espectral26
import referencia26
from escenas27 import SETS


def prepare(z,w,b,s):
    import torch
    import lector26
    import contraste26
    torch.set_num_threads(3)
    rgb=z/'rgb'
    rgb.mkdir(exist_ok=True)
    for f in [*w.glob('red-*.pt'),*w.glob('*.joblib'),*w.glob('duracion/*.pt')]:
        dest=rgb/f.relative_to(w)
        if not dest.exists():
            dest.parent.mkdir(exist_ok=True)
            shutil.copyfile(f,dest)
        if dest.read_bytes()!=f.read_bytes():
            raise ValueError('Pesos distintos')
    _,groups,k=SETS[s]
    COUNTS[s]=(groups,groups*k)
    (rgb/s).symlink_to((z/s).resolve(),target_is_directory=True)
    campo26.cache(rgb,s,z)
    espectral26.cache(rgb,s)
    referencia26.generate(z/s,b)
    lector26.run(rgb,s)
    contraste26.predictions(rgb,s)


if __name__=='__main__':
    for s in sys.argv[4:]:
        prepare(*map(Path,sys.argv[1:4]),s)
