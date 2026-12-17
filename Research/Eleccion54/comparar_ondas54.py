"""Solo tres estimaciones fijadas. La mano agrupa cada par con y sin brillo."""
from secuencia54 import collect,DIR,HANDS,DIR2,SECOND,HERE,OUT
import csv,json
import numpy as np

ARMS = ['original','color_vecinos','corregido_vecinos']

def result(a):
    hands,ix = np.unique([r['hand'] for r in a],return_inverse=True)
    n = len(hands)
    w = np.random.default_rng(545801).multinomial(n,np.full(n,1./n),size=5000)[:,ix]
    w = w/w.sum(1,keepdims=True)
    x = np.array([[r[k][0] for k in ARMS] for r in a])
    ok = (x>0.).astype(int)
    def report(v):
        return dict(wins=int(v.sum()),fraction=float(v.mean()),ci=np.percentile(w@v,[2.5,97.5]).tolist())
    return dict(n=len(a),hands=n,methods={k:report(ok[:,j]) for j,k in enumerate(ARMS)},
          equal=(x==0.).sum(0).tolist(),paired=report(ok[:,2]-ok[:,0]),red=report(ok[:,2]-ok[:,1]),
          gained=int((ok[:,2]>ok[:,0]).sum()),lost=int((ok[:,2]<ok[:,0]).sum()))

def main():
    data = {}
    with (OUT/'Secuencias.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f)
        w.writerow(['fase','mano','reflejo','desfase_max_s',*ARMS])
        for k,folder,hands in [('desarrollo',DIR,HANDS),('prueba',DIR2,SECOND)]:
            a = collect(folder,hands)
            for r in a:
                w.writerow([k,r['hand'],r['spec'],r['delay'],*[r[j][0] for j in ARMS]])
            data[k] = dict(total=result(a))
            for field in ('spec','delay'):
                data[k][field] = {str(q):result([r for r in a if r[field]==q]) for q in sorted({r[field] for r in a})}
            print(k,data[k]['total'])
    (HERE/'datos'/'Secuencias.json').write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n')

if __name__=='__main__':
    main()
