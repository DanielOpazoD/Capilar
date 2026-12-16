"""Repetir el comparador integral exploratorio de Neon sobre los 1.780 históricos."""
from entradas43 import ROOT,HISTORY,load,save
from politica41 import aligned


def candidate(prev,x):
    if not (aligned(prev,x) and prev.get('phys') and x.get('phys')):
        return False
    f,g = x['phys'],prev['phys']
    h,u = f['amp'],x['rest']
    return (x['light']['exc']>.045 and f['drop']>.04 and f['raw']>=.65*f['drop'] and
            abs(f['shaft'])<=.25*f['drop'] and x['light']['end']-f['t']>=.8 and
            f['resid']<.06 and abs(f['t']-g['t'])<=.4 and f['sd']<=.45 and
            abs(f['limit']-g['limit'])<=.03*h and u is not None and
            abs(u-f['rem'])<.10*h and u-f['rem']+1.5*f['sig']<=.07*h)


def audit():
    n = fp = 0
    errors = []
    for name in HISTORY:
        for r,seq in load(name):
            prev = None
            n += 1
            for x in seq:
                if 'net' not in x:
                    continue
                if candidate(prev,x):
                    if not r['T'] or x['m']['tick']-r['start']<r['T']-1.e-7:
                        fp += 1
                    else:
                        errors.append(abs(x['phys']['t']-r['T']))
                    break
                prev = x
    out = dict(historical=n,valid=len(errors),hits=sum(e<.5 for e in errors),
               false=fp,mae=sum(errors)/len(errors))
    save(ROOT/'Exploracion43.json',out)
    print(out)


if __name__=='__main__':
    audit()
