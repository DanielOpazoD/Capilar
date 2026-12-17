"""Red temporal con objetivos de estado, instante del cruce y pausa por muestra."""
from functools import lru_cache
from hashlib import sha256
import numpy as np
import torch
from torch import nn
from torch.nn import functional as loss
from scipy.ndimage import gaussian_filter1d
from datos52 import retrieve
from banco52 import ROOT,HERE
from entrenar52 import labels

def sequence(b):
    # Ningún campo del veto o del reloj anterior forma parte de esta entrada.
    a = gaussian_filter1d(b['dense'],1.,axis=1,mode='nearest')[:,::3]
    tau = (b['at']-b['onset']).astype('f')
    t = .60+(tau[:,None]-.74)*np.linspace(0.,1.,31,dtype='f')
    col = a[:,:,[0,2,3,7,8]]
    ratio = col/np.maximum(.8,col[:,:2].mean(1,keepdims=True))
    rate = -np.gradient(ratio,axis=1)
    other = np.stack([t,np.broadcast_to(tau[:,None],t.shape),a[:,:,0]-a[:,:,4]],axis=2)
    return np.concatenate([a,ratio,rate,other],axis=2).transpose(0,2,1).astype('f')

class Trunk(nn.Module):
    def __init__(self):
        super().__init__()
        self.input = nn.Conv1d(29,24,3,padding=1)
        self.blocks = nn.ModuleList([nn.Sequential(nn.Conv1d(24,24,3,padding=i,dilation=i),
            nn.BatchNorm1d(24),nn.SiLU(),nn.Dropout1d(.075),nn.Conv1d(24,24,1)) for i in (1,2,4)])
        self.trace = nn.Conv1d(24,2,1)
        self.output = nn.Sequential(nn.Conv1d(24,10,1),nn.Flatten(),nn.Linear(310,96),nn.SiLU(),
                  nn.Dropout(.15),nn.Linear(96,46))
    def forward(self,x):
        x = self.input(x)
        for block in self.blocks:
            x = loss.silu(x+block(x))
        y = self.output(x)
        return y[:,:5],y[:,5:],self.trace(x)

def supervision(rows,b):
    state,valid,t = labels(rows,b)
    k = [r for r in rows for _ in r['reader']['ix']]
    elapsed = b['onset'][:,None]-np.array([r['start'] for r in k])[:,None]
    stamp = .60+(b['at']-b['onset']-.74)[:,None]*np.linspace(0.,1.,31)+elapsed
    after = (t[:,None]>0.)&(stamp>=t[:,None])
    flat = np.zeros(stamp.shape,bool)
    for i,r in enumerate(k):
        if r['group']=='retoma':
            flat[i] = (stamp[i]>=r['stop'])&(stamp[i]<r['resume'])
        elif r['group']=='parcial' and r.get('variant')!='activo' and not r.get('smooth'):
            flat[i] = stamp[i]>=r.get('stop',np.inf)
    y = torch.Tensor(t)
    target = (-.5*((y[:,None]-torch.arange(41)*.25)/.28)**2).softmax(1)
    return torch.LongTensor(state),torch.Tensor(valid),target,torch.Tensor(np.stack([after,flat],1))

def fit(x,out,seed):
    torch.manual_seed(seed)
    net = Trunk()
    opt = torch.optim.AdamW(net.parameters(),lr=.0023,weight_decay=.025)
    epochs = 22
    decay = torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs)
    st,valid,target,phase = out
    cdf = target.cumsum(1)
    for j in range(epochs):
        for ids in torch.randperm(len(st)).split(160):
            inp = x[ids]+.018*torch.randn_like(x[ids])
            mode,p,q = net(inp)
            ce = loss.cross_entropy(p,target[ids],reduction='none')
            ordinal = ((p.softmax(1).cumsum(1)-cdf[ids])**2).sum(1)
            value = ((ce+.48*ordinal)*valid[ids]).sum()/valid[ids].sum().clamp(min=1.)
            value += 1.35*loss.cross_entropy(mode,st[ids])
            value += .65*loss.binary_cross_entropy_with_logits(q,phase[ids])
            opt.zero_grad()
            value.backward()
            opt.step()
        decay.step()
        if j%5==0:
            print(seed,j,flush=True)
    return net.eval()

def train():
    torch.set_num_threads(1)
    rows,b = retrieve('curso')
    seq = sequence(b)
    y = supervision(rows,b)
    mean = seq.mean((0,2),keepdims=True)
    scale = seq.std((0,2),keepdims=True).clip(.001)
    data = torch.tensor(((seq-mean)/scale).clip(-6.,6.))
    params = dict(mean=mean,scale=scale)
    for k in range(2):
        net = fit(data,y,5257+k)
        params.update({str(k)+key:v.numpy() for key,v in net.state_dict().items()})
    file = ROOT/'temporal.npz'
    np.savez_compressed(file,**params)
    (HERE/'red.sha256').write_text(sha256(file.read_bytes()).hexdigest()+'  '+file.name+'\n')

@lru_cache(None)
def load():
    h,name = (HERE/'red.sha256').read_text().split()
    path = ROOT/name
    if sha256(path.read_bytes()).hexdigest()!=h:
        raise ValueError('Verificar los pesos de secuencia')
    with np.load(path,allow_pickle=False) as src:
        p = dict(src)
    nets = []
    for k in range(2):
        net = Trunk()
        net.load_state_dict({key:torch.tensor(p[str(k)+key]) for key in net.state_dict()})
        nets.append(net.eval())
    return p,nets

@torch.no_grad()
def neural(batch):
    m,nets = load()
    x = torch.tensor(((sequence(batch)-m['mean'])/m['scale']).clip(-6.,6.))
    tmp = [net(x) for net in nets]
    state,prob,phase = [torch.stack([y[j].softmax(1) if j<2 else y[j].sigmoid() for y in tmp]).mean(0).numpy()
                  for j in range(3)]
    cdf = prob.cumsum(1)
    k = (cdf<.5).sum(1)
    i = np.arange(len(k))
    fraction = np.clip((cdf[i,k]-.5)/prob[i,k].clip(.00001),0.,1.)
    age = .25*(k+.5-fraction)
    width = .25*((cdf<.9).sum(1)-(cdf<.1).sum(1))
    return [dict(seq=a.tolist(),age=float(t),width=float(w),peak=float(b[1].max()),
          last=float(b[1,-1]),cross=float(b[0,-1])) for a,t,w,b in zip(state,age,width,phase,strict=True)]

if __name__=='__main__':
    train()
