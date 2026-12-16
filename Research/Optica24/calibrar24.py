"""Cuantiles de residuos absolutos por ángulo con una toma por escena."""
import json
from pathlib import Path
import sys
import numpy as np


def calibrate(folder):
    errors = []
    for line in (folder/'truth.jsonl').read_text().splitlines():
        row = json.loads(line)
        with np.load(folder/'cache'/(row['key']+'.npz')) as f:
            if str(f['digest'])!=row['hash']:
                raise ValueError(row['key'])
            if 'pose' not in f:
                continue
            expected = [row['cfg'][k] for k in ('yaw','pitch','roll')]
            errors.append(abs(f['pose'][:3]-expected))
    index = int(np.ceil(.9*(len(errors)+1)))-1
    if index>=len(errors):
        raise ValueError('Muestra insuficiente')
    return dict(n=len(errors),radius=np.sort(errors,axis=0)[index].tolist(),
                mae=np.mean(errors,axis=0).tolist())


if __name__=='__main__':
    dest = Path(sys.argv[1])
    result = calibrate(dest/'calibracion')
    print(result)
    (dest/'angular.json').write_text(json.dumps(result,indent=2)+'\n')
