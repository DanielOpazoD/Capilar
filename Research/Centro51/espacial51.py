"""Reloj convolucional sobre gradientes espaciales y series de color, sin acceso al reposo."""
from functools import lru_cache
from hashlib import sha256
import numpy as np
import torch
from torch import nn
from torch.nn import functional as func
from scipy.ndimage import gaussian_filter1d
from banco51 import ROOT,HERE

def material(b,j):
    z = b['u'][:,j]
    stop = (b['at']-b['onset']).astype('f')
    # Canales 7 a 9 son los primeros momentos transversal, longitudinal y radial
    # del contraste en los 49 parches. Los signos se conservan durante la toma.
    phase = np.linspace(0.,1.,31,dtype='f')
    t = .6+phase*(stop[:,None]-.76)
    c = z[:,:,[1,5,6]]
    norm = c/np.maximum(1.,c[:,:2].mean(1,keepdims=True))
    u = np.concatenate([z,norm,t[:,:,None],np.tile(stop[:,None,None],(1,31,1))],axis=2)
    return u.transpose(0,2,1).astype('f')

def direct(b,j):
    # Estimador descriptivo de cruce en la señal visible. No confirma una cifra.
    z = gaussian_filter1d(b['u'][:,j,:,1],.9,axis=1,mode='nearest')
    limit = .1*(.75*z[:,0]+.25*z[:,1])
    low = z<=limit[:,None]
    stable = low[:,:-1]&low[:,1:]
    k = np.where(stable.any(1),stable.argmax(1),30).clip(1,30)
    i = np.arange(len(k))
    v = z[i,k-1]
    f = np.clip((v-limit)/np.maximum(.001,v-z[i,k]),0.,1.)
    return .6+((b['at']-b['onset'])-.76)*(k-1+f)/30.

class Block(nn.Module):
    def __init__(self,d):
        super().__init__()
        self.layers = nn.Sequential(nn.Conv1d(32,32,5,padding=2*d,dilation=d),
            nn.BatchNorm1d(32),nn.SiLU(),nn.Dropout1d(.08),nn.Conv1d(32,32,1))
    def forward(self,x):
        return func.silu(x+self.layers(x))

class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = nn.Sequential(nn.Conv1d(18,32,3,padding=1),Block(1),Block(2),Block(4),
            nn.Conv1d(32,10,1),nn.Flatten(),nn.Linear(310,96),nn.SiLU(),nn.Dropout(.20),
            nn.Linear(96,41))
    def forward(self,x):
        return self.layers(x)

def train(data,y,seed):
    torch.manual_seed(seed)
    model = Net()
    opt = torch.optim.AdamW(model.parameters(),lr=.002,weight_decay=.025)
    epochs = 26
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs)
    times = torch.arange(41)*.25
    label = (-.5*((y[:,None]-times)/.30)**2).softmax(1)
    cdf = label.cumsum(1)
    for _ in range(epochs):
        for ids in torch.randperm(len(y)).split(96):
            x = data[ids]
            # Perturbar amplitud y ruido de los gradientes, nunca el reloj.
            jitter = torch.randn(len(ids),1,1)*.04+1.
            x[:,:13] *= jitter
            x[:,:16] += .012*torch.randn_like(x[:,:16])
            logits = model(x)
            loss = func.cross_entropy(logits,label[ids])
            loss += .52*((logits.softmax(1).cumsum(1)-cdf[ids])**2).sum(1).mean()
            opt.zero_grad()
            loss.backward()
            opt.step()
        schedule.step()
    return model.eval()

def build():
    from datos51 import train_data
    a,b = train_data()
    ok = b['valid']
    short = (a['at']-a['onset'])<9.8-1.e-7
    y = np.r_[b['target'][ok],a['target'][short]]
    print('largos y breves',int(ok.sum()),int(short.sum()),flush=True)
    seals = []
    for j in range(2):
        x = np.concatenate([material(b,j)[ok],material(a,j)[short]])
        mean = x.mean((0,2),keepdims=True)
        scale = x.std((0,2),keepdims=True).clip(.001)
        params = dict(mean=mean,scale=scale)
        data = torch.tensor(((x-mean)/scale).clip(-6.,6.))
        for k in range(3):
            net = train(data,torch.Tensor(y),5131+k)
            params.update({str(k)+key:v.numpy() for key,v in net.state_dict().items()})
            print('red',j,k,flush=True)
        file = ROOT/f'espacial-{j}.npz'
        np.savez_compressed(file,**params)
        seals.append(sha256(file.read_bytes()).hexdigest()+'  '+file.name)
    (HERE/'red.sha256').write_text('\n'.join(seals)+'\n')

@lru_cache(None)
def networks(j):
    h,name = (HERE/'red.sha256').read_text().splitlines()[j].split()
    file = ROOT/name
    if sha256(file.read_bytes()).hexdigest()!=h:
        raise ValueError('Red distinta de la evaluada')
    with np.load(file,allow_pickle=False) as f:
        m = dict(f)
    nets = []
    for k in range(3):
        net = Net()
        net.load_state_dict({name:torch.tensor(m[str(k)+name]) for name in net.state_dict()})
        nets.append(net.eval())
    return m,nets

@torch.no_grad()
def spatial(batch,j):
    m,nets = networks(j)
    x = torch.tensor(((material(batch,j)-m['mean'])/m['scale']).clip(-6.,6.))
    prob = torch.stack([net(x).softmax(1) for net in nets]).mean(0).numpy()
    cdf = prob.cumsum(1)
    k = np.argmax(cdf>=.5,axis=1)
    i = np.arange(len(k))
    f = np.clip((cdf[i,k]-.5)/prob[i,k].clip(.00001),0.,1.)
    return .25*(k+.5-f),.25*((cdf<.90).sum(1)-(cdf<.10).sum(1))

if __name__=='__main__':
    torch.set_num_threads(1)
    build()
