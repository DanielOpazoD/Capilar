"""Control adicional del archivo del usuario. Los pesos y la política evaluada permanecen iguales."""
import cv2 as cv
import numpy as np

def changed(path,start,end):
    """Exigir algún fotograma diferente tras aplazar, sin leer evidencia posterior al corte."""
    if not np.isfinite([start,end]).all() or start>=end:
        return False
    cap = cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    reference = None
    try:
        while True:
            ok,frame = cap.read()
            if not ok:
                return False
            stamp = cap.get(cv.CAP_PROP_POS_MSEC)/1000.
            if not np.isfinite(stamp) or stamp>end+1.e-7:
                return False
            if stamp<=start+1.e-7:
                reference = frame
            elif reference is not None and not np.array_equal(frame,reference):
                return True
    finally:
        cap.release()
