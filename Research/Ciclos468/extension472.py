"""Tercera partición prospectiva, para contrastar la misma política sellada."""

import banco472
import sys

TAG = "extra"
banco472.GROUPS[TAG] = range(31030001, 31030017)

if __name__ == "__main__":
    if sys.argv[1] == "medir":
        from evaluar442 import worker_init
        import preparar472

        worker_init()
        preparar472.prepare(TAG)
    elif sys.argv[1] == "registro":
        from mapas468 import run

        run("cache", "472", [TAG])
        run("map", "472", [TAG])
    elif sys.argv[1] == "optica":
        import optica472

        optica472.extract(TAG)
    else:
        sys.argv[2:] = [TAG]
        banco472.main()
