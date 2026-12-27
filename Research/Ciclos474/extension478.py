"""Nuevo grupo de confirmación aislado de la evaluación principal."""

import sys
import banco478

TAG = "extra"
banco478.GROUPS[TAG] = range(31035001, 31035025)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "mapa":
        import mapas474, lote474

        for k in ("cache", "map"):
            mapas474.run(k, "478", [TAG])
        lote474.run(478, [TAG])
    elif mode == "preparar":
        from evaluar442 import worker_init
        import preparar478, combinar477

        worker_init()
        preparar478.prepare(TAG)
        combinar477.prepare(TAG)
    elif mode == "optica":
        import optica478

        optica478.extract(TAG)
    else:
        sys.argv[2:] = [TAG]
        banco478.main()
