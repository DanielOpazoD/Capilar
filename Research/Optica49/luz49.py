"""Corrector temporal de contraste. Solo mira parches posteriores a la retirada."""
import numpy as np
import torch
from torch import nn

def join(h,k):
    # Vecindario dentro del prefijo cerrado. No se añaden cuadros del archivo.
    left = torch.cat([h[:,:1].expand(-1,k,-1),h[:,:-k]],1)
    right = torch.cat([h[:,k:],h[:,-1:].expand(-1,k,-1)],1)
    return torch.cat([h,left-h,right-h],2)

class Light(nn.Module):
    def __init__(self,n):
        super().__init__()
        self.head = nn.Linear(n,24)
        self.local = nn.ModuleList(nn.Linear(3*24,24) for _ in range(3))
        self.end = nn.Linear(24,1)

    def forward(self,x):
        h = torch.nn.functional.silu(self.head(x))
        for k,m in zip((1,2,4),self.local,strict=True):
            h = h+torch.nn.functional.silu(m(join(h,k)))
        return self.end(h).squeeze(2)

def export(net,mu,scale):
    return dict(mu=mu,scale=scale,**{k:v.detach().cpu().numpy() for k,v in net.state_dict().items()})

def network(param):
    model = Light(len(param['mu']))
    model.load_state_dict({k:torch.as_tensor(v) for k,v in param.items() if k not in ('mu','scale')})
    return model.eval()

def transform(x,mu,scale):
    return torch.from_numpy(np.ascontiguousarray(np.clip((x-mu)/scale,-6.,6.),dtype='f'))

@torch.no_grad()
def restore(x,net,param):
    a = transform(x,param['mu'],param['scale'])
    correction = torch.cat([net(part) for part in a.split(128)]).numpy()*5.
    # Quitar solo la contribución estimada del brillo, manteniendo un origen comparable.
    clean = x[:,:,0]-correction
    return clean-np.median(clean[:,-4:],axis=1,keepdims=True)
