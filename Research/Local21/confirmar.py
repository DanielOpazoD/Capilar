"""Dos lotes originales de igual tamaño. Directorio nuevo, ejecución independiente."""
from generar import *
SEEDS21=(4031000041,4041000041)
if __name__=='__main__':
    seed=int(sys.argv[1])
    if seed not in SEEDS21:raise ValueError('Semilla fuera del plan')
    generate('original',list(scenes(seed)))
