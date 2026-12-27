"""44C. Ejecutar el lector con referencia cromática congelada en un proceso local."""
import argparse
from functools import lru_cache
import json
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import torch
import analizar44
import red44
from fija44 import BASE,packet,hashes,load
from politica44 import config as main


@lru_cache(None)
def config():
    raw = (BASE/'politica.json').read_bytes()
    cfg = json.loads(raw)
    seal = Path(__file__).with_name('congeladoC44.sha256').read_text().split()[0]
    if sha256(raw).hexdigest()!=seal or cfg['weights']!=hashes() or cfg['prior']!=main()['prior']:
        raise ValueError('El modelo 44C difiere del evaluado')
    return cfg


def inspect(t,im,precise,rest):
    with patch.object(analizar44,'packet',packet),patch.object(red44,'model',load):
        return analizar44.inspect(t,im,precise,rest,config())


def read(path):
    with patch.object(analizar44,'packet',packet),patch.object(red44,'model',load),patch.object(analizar44,'config',config):
        return dict(analizar44.read(path),modo='44C')


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('archivo',type=Path)
    torch.set_num_threads(1)
    print(json.dumps(read(cli.parse_args().archivo),allow_nan=False,indent=2,ensure_ascii=False))
