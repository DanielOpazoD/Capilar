"""Tercera partición prospectiva, después del examen y la réplica de 466."""

import banco466
import sys

TAG = "extra"
banco466.GROUPS[TAG] = range(31026001, 31026017)

if __name__ == "__main__":
    if sys.argv[1] == "medir":
        from evaluar442 import worker_init
        import preparar466

        worker_init()
        preparar466.prepare(TAG)
    elif sys.argv[1] == "registro":
        from mapas462 import run

        run("cache", "466", [TAG])
        run("map", "466", [TAG])
    elif sys.argv[1] == "optica":
        import optica466

        optica466.extract(TAG)
    else:
        sys.argv[2:] = [TAG]
        banco466.main()
