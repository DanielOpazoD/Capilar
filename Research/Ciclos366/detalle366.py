import json
from concurrent.futures import ProcessPoolExecutor

import observabilidad360 as o

from banco366 import SETS, B

if __name__ == "__main__":
    import banco360

    banco360.SETS = SETS
    o.B = B
    with ProcessPoolExecutor(2, initializer=o.init) as pool:
        for k in SETS:
            result = dict(pool.map(o.extract, o.jobs(k)))
            tmp = B / ("calidad_" + k + ".tmp")
            tmp.write_text(json.dumps(result, allow_nan=False))
            tmp.replace(tmp.with_suffix(".json"))
            print(k, len(result), flush=True)
