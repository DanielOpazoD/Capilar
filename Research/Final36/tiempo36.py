"""Latencia local exploratoria sobre cortes de desarrollo. La creación del MP4 queda fuera."""
from pathlib import Path
import tempfile
import time
import numpy as np
import torch
from analizar36 import read
from analizar35 import read as previous
from banco36 import gather
from escenarios36 import ROOT
from referencia36 import cut
from datos33 import save


def run():
    sample=[r for r in gather('elige') if not r['reason'] and r['T'] and r['label']=='t99_3.0'][:11]
    dt={'35':[],'36':[]}
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp)/'clip.mp4'
        for i,r in enumerate(sample):
            cut(ROOT/'elige/clips'/(r['key']+'.mp4'),f,r['count'])
            for v in (['35','36'] if i%2 else ['36','35']):
                t=time.perf_counter()
                (read if v=='36' else previous)(f)
                elapsed=time.perf_counter()-t
                if i:
                    dt[v].append(elapsed)
    result={k:dict(values=v,median=float(np.median(v))) for k,v in dt.items()}
    print({k:v['median'] for k,v in result.items()})
    save(ROOT/'tiempo.json',result)


if __name__=='__main__':
    torch.set_num_threads(2)
    run()
