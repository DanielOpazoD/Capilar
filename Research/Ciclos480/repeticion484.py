"""Nuevo grupo de confirmación aislado de la evaluación principal."""

import sys
from extension484 import banco484

TAG = "repeticion"
banco484.GROUPS[TAG] = range(31040001, 31040033)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "mapa":
        import mapas484, contacto484

        for k in ("cache", "map"):
            mapas484.run(k, "484", [TAG])
        contacto484.run(484, [TAG])
    elif mode == "preparar":
        from evaluar442 import worker_init
        import preparar484, historico484

        worker_init()
        preparar484.prepare(TAG)
        historico484.prepare(TAG)
        historico484.finish(TAG)
    elif mode == "optica":
        import optica484

        optica484.extract(TAG)
    else:
        sys.argv[2:] = [TAG]
        banco484.main()
