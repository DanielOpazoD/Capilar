"""Relectura descriptiva de los restantes exámenes con la versión final congelada."""
import sys
from pathlib import Path
from banco28 import TEST
from replica28 import FRESH
from recuperacion28 import register,NAME
from limpiar28 import predict

EXAMS=(*TEST,*FRESH,'repuntes',NAME)

if __name__=='__main__':
    register()
    h,z=map(Path,sys.argv[1:3])
    for s in EXAMS[:-1]:
        predict(h,z,s)
        print('Releído',s,flush=True)
