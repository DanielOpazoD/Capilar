"""El lector local verifica también el orden físico de los cierres tardíos."""
import probar54
from orden54 import run,tag

if __name__=='__main__':
    probar54.run = run
    probar54.sealed = tag
    raise SystemExit(probar54.main())
