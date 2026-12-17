from hashlib import sha256
import json
from examen60 import HERE,sealed

PATH = HERE/'datos/Examen.json'
SELECTED = json.loads(PATH.read_text())['eleccion']

def tag():
    h = sealed()
    d = json.loads(PATH.read_text())
    assert d['sello']==h and d['eleccion']==SELECTED
    return sha256(h.encode()+PATH.read_bytes()).hexdigest()
