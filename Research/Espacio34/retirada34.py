"""Segunda confirmación de retirada para admisiones adicionales. Nunca cambia el origen del reloj."""
from leer import sample
from retirada32 import relative_motion
from seguir32 import load,BUILD


def confirm(path,start):
    frames=sample(path)
    t,_,seed,_=frames
    movement=relative_motion(frames,load(BUILD/'r32'/'partes32.pt'))
    burst=float(t[seed]-start)
    other=movement['start']
    difference=None if other is None else float(other-start)
    # Una ráfaga que ocurre mucho después del origen no prueba que haya habido retirada al inicio.
    ok=abs(burst)<=.20 and difference is not None and abs(difference)<=.10+1.e-6
    return dict(ok=bool(ok),burst=burst,relative=difference)
