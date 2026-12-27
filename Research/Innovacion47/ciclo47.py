"""Predicción, comprobación al vencimiento y reconstrucción temporal causal."""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from senal47 import TICKS,LAGS
from banco47 import ROOT

MEMBERS = 4

def past(x,n):
    return torch.cat((torch.zeros_like(x[:,:n]),x[:,:-n]),dim=1)

class History(nn.Module):
    """Convoluciones causales dilatadas. No normalizar sobre el tiempo ni sobre el lote."""
    def __init__(self,inputs,width,lags):
        super().__init__()
        self.proj = nn.Linear(inputs,width)
        self.layers = nn.ModuleList(nn.Linear(width*2,width) for _ in lags)
        self.lags = lags

    def forward(self,x):
        h = F.silu(self.proj(x))
        for lag,f in zip(self.lags,self.layers,strict=True):
            r = torch.cat((h,past(h,lag)),dim=2)
            h = h+F.dropout(F.silu(f(r)),.09,self.training)
        return h

def verify(y,issued,delta,scale):
    # Solo comparar un pronóstico guardado si ya venció. Al entrar en el
    # seguimiento no se crean pronósticos retrospectivos con la nueva ancla.
    values,details = [],[]
    for j,n in enumerate(LAGS):
        ok = issued&past(issued,n)
        promised = past(delta[:,:,j],n)
        sigma = past(scale[:,:,j],n)
        actual = y-past(y,n)
        err = (actual-promised)/(sigma+.10)
        new = torch.cat([promised/4.,actual/4.,err,abs(err)],dim=-1).clamp(-5.,5.)
        values.extend([new*ok[...,None],ok[...,None]])
        details.append(torch.stack([promised,actual,sigma,err],dim=-1)*ok[...,None,None])
    return torch.cat(values,dim=2),torch.stack(details,dim=2)

class Cycle(nn.Module):
    def __init__(self,n=53):
        super().__init__()
        self.forecast = History(n,32,(1,2,4,8,16))
        self.next = nn.Linear(32,24)
        self.track = History(n+51,48,(1,2,4,8,16,32))
        self.estimate = nn.Sequential(nn.Linear(48,36),nn.SiLU(),nn.Linear(36,8))
        self.check = History(48+24,28,(1,2,4))
        self.veto = nn.Linear(28,2)

    def forward(self,x,y,issued,guard,blind=False):
        h = self.forecast(x)
        raw = self.next(h).reshape(*h.shape[:2],len(LAGS),4,2)
        pred = raw[...,0]
        scale = torch.exp(raw[...,1].clamp(-2.8,3.2))
        # El único objetivo de la primera red es anticipar el color observado.
        feedback,detail = verify(y,issued,pred.detach(),scale.detach())
        if blind:
            feedback = torch.zeros_like(feedback)
        elif self.training:
            # Reservar algunos contextos sin evidencia para la ablación.
            feedback = feedback*(torch.rand(len(x),1,1,device=x.device)>.12)
        hist = self.track(torch.cat([x,feedback],dim=2))
        rt = self.estimate(hist)
        # Un veto por reposo no debe desplazar el tiempo inferido.
        gate = self.veto(self.check(torch.cat([hist.detach(),guard],dim=2)))
        return pred,scale,detail,rt,gate

def objective(out,y,issued,labels):
    pred,scale,_,rt,gate = out
    losses = []
    for j,n in enumerate(LAGS):
        good = (issued[:,n:]&issued[:,:-n]).float()
        e = y[:,n:]-y[:,:-n]-pred[:,:-n,j]
        b = scale[:,:-n,j]
        loss = ((e.square()+.003).sqrt()/b+b.log()+.055*abs(e)).mean(-1)
        losses.append((loss*good).sum()/good.sum().clamp(min=1))
    d,active,passed,valid,control,delay,elapsed,resume,ref = labels.unbind(-1)
    flag = issued.float()
    def avg(v,mask=1.):
        weight = flag*mask
        return (v*weight).sum()/weight.sum().clamp(min=1.)
    def ce(z,t):
        return F.binary_cross_entropy_with_logits(z,t,reduction='none')
    # Cerca del 90 % importa el déficit absoluto y la dirección de su cambio.
    level = F.smooth_l1_loss(rt[...,0],((d-.1)*16.).clamp(-1.6,4.),reduction='none')
    state = ce(rt[...,1],active)+ce(rt[...,2],passed)+.4*ce(rt[...,3],control)+.65*ce(rt[...,4],resume)
    # Predecir la fecha desde la edad actual. No inferir un cruce en los negativos.
    error = (rt[...,5]*6.-delay.clamp(-7.,32.))
    spread = rt[...,6].clamp(-.8,1.8)
    time = (error.square()+.09).sqrt()
    dating = time*(.22+.7*torch.exp(-spread))+.7*spread
    short = ce(rt[...,7],passed*(delay<5.).float())
    aux = ce(gate[...,0],passed)+F.smooth_l1_loss(gate[...,1],((d-.1)*30.).clamp(-2.5,3.),reduction='none')
    return sum(losses)/len(losses)+avg(level+state+.35*short)+avg(dating,valid*(.3+.7*passed))+avg(aux,ref)

def restore(filename):
    m = Cycle()
    with np.load(filename,allow_pickle=False) as d:
        m.load_state_dict({k:torch.from_numpy(d[k]) for k in d.files})
    return m.eval()

@lru_cache(None)
def models():
    lines = Path(__file__).with_name('pesos.sha256').read_text().splitlines()
    assert len(lines)==MEMBERS
    result = []
    for line in lines:
        digest,k = line.split()
        p = ROOT/k
        if sha256(p.read_bytes()).hexdigest()!=digest:
            raise ValueError('Los pesos no coinciden con el protocolo')
        result.append(restore(p))
    return result

@torch.inference_mode()
def batch(inputs,arms,blind=False):
    x,y,issued,guard = [torch.as_tensor(inputs[k]) for k in ('x','y','issued','guard')]
    group = [m(x,y,issued,guard,blind) for m in arms]
    delta,scale,detail,rt,gate = [torch.stack(a) for a in zip(*group,strict=True)]
    # Son estimaciones de error y probabilidades empíricas, no intervalos clínicos.
    outputs = torch.stack([.1+rt[...,0]/16.,rt[...,1].sigmoid(),rt[...,2].sigmoid(),
              rt[...,3].sigmoid(),rt[...,4].sigmoid(),rt[...,5]*6.,
              torch.exp(rt[...,6].clamp(-.8,1.8)),rt[...,7].sigmoid(),
              gate[...,0].sigmoid(),.1+gate[...,1]/30.],dim=-1)
    return dict(mean=outputs.mean(0).numpy(),sd=outputs.std(0,unbiased=False).numpy(),
                delta=delta.mean(0).numpy(),scale=scale.mean(0).numpy(),detail=detail.mean(0).numpy())

def predict(s,blind=False):
    if not s:
        return None
    inputs = {k:s[k][None] for k in ('x','y','issued','guard')}
    return {k:v[0] for k,v in batch(inputs,models(),blind).items()}
