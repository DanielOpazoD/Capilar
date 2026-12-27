from escenas import START, AXIS, D, scenario, TYPES
from reciente import Recent
import sys
import numpy as np


def assess(seed, name):
    result = []
    for i, (image, pos, missing) in enumerate(scenario(seed, name)):
        if not i:
            model = Recent(image, START, AXIS)
        a, b = model.locate(image, i / 12)

        def err(v):
            return np.nan if v is None else np.linalg.norm(v - pos) / D

        result.append([missing, err(a), err(b)])
    return result


if __name__ == "__main__":
    rows = []
    for seed in range(267301, 267325):
        rows.append([assess(seed, name) for name in TYPES])
        np.save(sys.argv[1], rows)
        print(seed, flush=True)
