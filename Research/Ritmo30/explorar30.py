"""Desarrollo exclusivamente en el banco de selección."""
from pathlib import Path
import sys
import numpy as np
import torch
from sklearn.metrics import roc_auc_score
from red30 import predict
from datos30 import records
from evaluar26 import read


def run(b,names):
    r,x=records(b,'elige30')
    y=np.array([a['cfg']['t90'] if not a['control'] else 0 for a in r])
    p=y>0
    prev=read(b/'elige30/pred29.jsonl',1056)
    old=np.array([prev[a['key']].get('time29',np.nan) for a in r])
    keep=p&np.isfinite(old)
    def stats(t,mask):
        d=t[mask]-y[mask]
        return [len(d),round(float(abs(d).mean()),4),int((abs(d)<.5).sum())]
    print('29',stats(old,keep),int((np.isfinite(old)&~p).sum()))
    vals=[]
    for kind in names:
        a=predict(b/(kind+'.pt'),x)
        vals.append(a)
        print(kind,stats(a[:,0],p),stats(a[:,0],keep),stats(a[:,2],keep),stats(a[:,1],keep),flush=True)
    for name,a in zip([*names,'promedio'],[*vals,np.mean(vals,axis=0)],strict=True):
        s=a[:,5]
        print(name,'AUC',round(roc_auc_score(p,s),4),np.percentile(s[~p],[95,99,100]).round(2),
              [stats(a[:,0],p&(s>cut)) for cut in [0.,*np.percentile(s[~p],[95,99,100])]],flush=True)


if __name__=='__main__':
    torch.set_num_threads(2)
    run(Path(sys.argv[1]),sys.argv[2:])
