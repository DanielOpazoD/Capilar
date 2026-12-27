"""Lanzador local con el control cronológico posterior a la evaluación inicial."""
import probar53
from corregir53 import tag
from orden53 import run

if __name__=='__main__':
    probar53.run = run
    probar53.sealed = tag
    raise SystemExit(probar53.main())
