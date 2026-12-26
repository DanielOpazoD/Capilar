"""Segunda evaluación con 21 zonas y otras familias, incluidos los pares de cámara."""

import banco629
import decision628
from evaluar627 import WORLDS, groups, run, stage
from referencia625 import FOLLOWUP

WORLDS629 = {
    k: tuple(s.replace("627", "629") for s in group) for k, group in WORLDS.items()
}

if __name__ == "__main__":
    if set(FOLLOWUP) != set(banco629.PLAN):
        raise ValueError("Faltan series de confirmación")
    stage(FOLLOWUP, decision628)
    cases = groups(FOLLOWUP, decision628, banco629.PLAN, WORLDS629)
    run(cases, 629, FOLLOWUP)
