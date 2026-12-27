"""Comprobar los cierres de la réplica en videos recortados sin modificar el lector."""
from auditar47 import run,BANKS
from replica47 import REPLICA,IDS

if __name__=='__main__':
    BANKS['replica'] = (REPLICA,IDS)
    run('replica')
