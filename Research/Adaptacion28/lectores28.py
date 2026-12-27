"""Reproducir admisiones y tiempos de 27 sobre los decodificados de cada banco."""
from pathlib import Path
from shutil import copyfile
import sys
import escenas27
from banco28 import SETS


def setup(h,z):
    for f in [*z.glob('*-27??.pt'),z/'mezcla.json',z/'evidencia.joblib']:
        dest=h/f.name
        if not dest.exists():
            copyfile(f,dest)
        if f.read_bytes()!=dest.read_bytes():
            raise ValueError(f'Pesos de otra versión: {f.name}')


def run(h,z,s):
    import preparar27b
    setup(h,z)
    escenas27.SETS[s]=SETS[s]
    preparar27b.prepare(h,z.parent/'r26',z.parent/'r25',s)


if __name__=='__main__':
    for s in sys.argv[3:]:
        run(Path(sys.argv[1]),Path(sys.argv[2]),s)
