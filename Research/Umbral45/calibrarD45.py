from sellar45 import read
from doble45 import decide
from fuentes45 import track
from banco45 import ROOT,save
from incertidumbre41 import quantile_by_hand


def calibrate():
    path = ROOT/'doble.json'
    if path.exists():
        raise FileExistsError(path)
    values = []
    for s in read('calibracion'):
        r = s['r']
        if not r['T'] or not s['views']:
            continue
        z = track('calibracion',r)
        e = decide(s['original'],s['views'],z,1.)
        if e and 'raw' in e and e['at']>=r['T']+r['start']:
            values.append((r['seed'],abs(e['t90']-r['T'])/e['spread']))
    band = quantile_by_hand(values)
    print(band)
    save(path,band)


if __name__=='__main__':
    calibrate()
