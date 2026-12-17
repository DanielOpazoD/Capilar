"""Cohortes separadas por mano y acceso a las mediciones históricas."""
from pathlib import Path
from banco48 import LEARN,DEV,EXAM,records,save
from frentes48 import BANK
from apoyo48 import TRAIN
from contraste48 import CHALLENGE
from suave48 import STRESS
from replica48 import REPLICA,PAIRS

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]/'build/r49'
OUT = HERE.parents[2]/'outputs/Capilar-49'
FIT = LEARN+DEV+EXAM+(BANK['curso'],BANK['espacio'],TRAIN,CHALLENGE,STRESS)
VALID = REPLICA+(PAIRS,)
SHORT = ((ROOT/'factor',range(1501001,1501097)),(ROOT/'pausa',range(1502001,1502145)))
LIMIT = (ROOT/'limite',range(1503001,1503601))
SENSOR = (ROOT/'sensor',range(1504001,1504193))
PILOT = (ROOT/'piloto',range(1505001,1505097))
TEST = {'corta':SHORT,'limite':(LIMIT,),'sensor':(SENSOR,)}

def verify_groups():
    groups = FIT+VALID+(PILOT,)+sum(TEST.values(),())
    ids = [seed for _,seeds in groups for seed in seeds]
    assert len(ids)==len(set(ids))
    assert all(not 1491001<=s<=1493600 for s in ids)
    return len(ids)
