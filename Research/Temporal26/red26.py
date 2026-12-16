"""Decodificador convolucional compartido a lo largo del logaritmo del tiempo."""
import numpy as np
import torch
from torch import nn

TIMES = np.geomspace(.20,10.25,72).astype('f')


class Block(nn.Module):
    def __init__(self,width,dilation):
        super().__init__()
        self.layer = nn.Sequential(nn.Conv1d(width,width,5,dilation=dilation,
                                            padding=2*dilation,padding_mode='replicate'),
                                   nn.BatchNorm1d(width),nn.SiLU(),nn.Dropout1d(.10),
                                   nn.Conv1d(width,width,1))

    def forward(self,x):
        return x+self.layer(x)


class Crossing(nn.Module):
    """Dos canales. Déficit y probabilidad suavizada de no haber llegado al T90."""
    def __init__(self,n,width=32):
        super().__init__()
        self.start = nn.Sequential(nn.Conv1d(n,width,1),nn.BatchNorm1d(width),nn.SiLU())
        self.stack = nn.Sequential(*[Block(width,d) for d in (1,2,4,8,4)])
        self.end = nn.Sequential(nn.BatchNorm1d(width),nn.SiLU(),nn.Conv1d(width,2,1))

    def forward(self,x):
        return self.end(self.stack(self.start(x.transpose(1,2)))).transpose(1,2)


def integrate(logits,time):
    y = torch.sigmoid(logits[:,:,0])
    return time[0]*y[:,0]+torch.trapezoid(y,time,dim=1)


def sample(x,time,scale):
    # Interpolación de los descriptores registrados a 16 Hz. Se aplica el mismo
    # cambio de reloj a todos los canales y miembros de cada grupo.
    index = torch.clamp((16*time[None,:])/scale[:,None],0,x.shape[1]-1.001)
    left = index.long()
    frac = (index-left).unsqueeze(2)
    rows = torch.arange(len(x),device=x.device)[:,None]
    return torch.lerp(x[rows,left],x[rows,left+1],frac)


def load(path):
    record = torch.load(path,map_location='cpu',weights_only=True)
    model = Crossing(len(record['rms']))
    model.load_state_dict(record['net'])
    return model.eval(),record['rms']


@torch.inference_mode()
def predict(bundle,data,speed=1.):
    x = torch.as_tensor(data,dtype=torch.float32)
    axis = torch.tensor(TIMES)
    z = sample(x,axis,torch.full((len(x),),speed))
    heads = [net(torch.clamp(z/rms,-5,5)) for net,rms in bundle]
    curves = torch.stack([torch.sigmoid(h) for h in heads])
    times = torch.stack([integrate(h,axis) for h in heads])
    return times.numpy(),curves.mean(0).numpy()
