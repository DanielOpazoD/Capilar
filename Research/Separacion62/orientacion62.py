"""Prueba auxiliar de orientación sobre el propio códec, sin acceso a la decisión de T90."""
import json,sys
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from inferir62 import HERE,ROOT,read_bank,save,digest
from trabajo62 import write_model
from contraste62 import FRESH

PATH=ROOT/'orientacion.npz'
SCALE=[.10,.07,.30,.025,.40]
class Probe(nn.Module):
    def __init__(self):
        super().__init__()
        def block(n,k):return nn.Sequential(nn.Conv2d(n,k,3,2,1,bias=False),nn.BatchNorm2d(k),nn.SiLU())
        self.front=nn.Sequential(block(9,16),block(16,24),block(24,40),nn.Flatten(),nn.Linear(240,48))
        self.time=nn.Sequential(nn.Conv1d(48,64,5,padding=2),nn.SiLU(),nn.Dropout(.12),
             nn.Conv1d(64,64,5,padding=4,dilation=2),nn.SiLU(),nn.Conv1d(64,5,3,padding=1))
    def forward(self,x):
        a=(x.float()+8.).log()
        template=a.mean(1,keepdim=True)
        residual=a-template
        delta=torch.diff(a,dim=1,prepend=a[:,:1])
        features=torch.cat((residual*22.,(a-4.9)*2.,delta*25.),-1).clamp(-4.,4.)
        spatial=self.front(features.flatten(0,1).permute(0,3,1,2))
        y=self.time(spatial.reshape(len(x),64,-1).transpose(1,2)).transpose(1,2)
        return torch.cat((y[:,:,:2],F.softplus(y[:,:,2:]-2.)),2)

def get(name):
    rows,z=read_bank(name)
    x=z['x']
    y=z['aux'][:,:,1:]
    moving=np.array([rows[i]['dynamic'] for i in z['index']])
    return x,y,moving

@torch.inference_mode()
def predict(net,x,device):
    net.eval()
    res=[]
    for i in range(0,len(x),32):
        p=net(torch.as_tensor(x[i:i+32],device=device))
        res.append(p.cpu().numpy())
    return np.concatenate(res)*np.array(SCALE)

def train():
    # Solo píxeles de 100 manos de entrenamiento y 80 de desarrollo.
    assert not (HERE/'sonda.sha256').exists()
    torch.manual_seed(625151)
    device='mps' if torch.backends.mps.is_available() else 'cpu'
    net=Probe().to(device)
    x,y,_=get('entrena')
    x=torch.as_tensor(x,device=device)
    y=torch.as_tensor(y,device=device)/torch.tensor(SCALE,device=device)
    opt=torch.optim.AdamW(net.parameters(),lr=.002,weight_decay=.02)
    steps=1300
    sched=torch.optim.lr_scheduler.OneCycleLR(opt,.002,steps,pct_start=.1)
    for j in range(steps):
        idx=torch.randint(len(x),(32,),device=device)
        batch=x[idx].float()
        batch=batch+torch.randn_like(batch)*.65
        batch=batch*(.92+.16*torch.rand(32,1,1,1,3,device=device))
        out=net(batch)
        loss=F.smooth_l1_loss(out,y[idx],beta=.20)+.18*F.mse_loss(out,y[idx])
        opt.zero_grad(set_to_none=True);loss.backward();opt.step();sched.step()
        if j%250==0:print(j,loss.item(),flush=True)
    write_model(PATH,net)
    x,y,_=get('ajuste')
    p=predict(net,x,device)
    scale=np.clip((y*p).sum((0,1))/(p*p).sum((0,1)).clip(1.e-8),0.,1.5)
    save(HERE/'Sonda.json',dict(scale=scale.tolist(),weights=digest(PATH),code=digest(HERE/'orientacion62.py')))
    (HERE/'sonda.sha256').write_text(digest(HERE/'Sonda.json')+'\n')
    print('Escala',scale,'error ajuste',abs(y-scale*p).mean((0,1)),'nulo',abs(y).mean((0,1)))

def stats(a,y):
    return dict(mae=np.mean(abs(a-y),axis=(0,1)).tolist(),
                rmse=np.sqrt(np.mean((a-y)**2,axis=(0,1))).tolist(),
                corr=[float(np.corrcoef(a[:,:,k].ravel(),y[:,:,k].ravel())[0,1]) if a[:,:,k].std()>0 and y[:,:,k].std()>0 else None
                      for k in range(a.shape[2])])

def audit():
    cfg=json.loads((HERE/'Sonda.json').read_text())
    assert (HERE/'sonda.sha256').read_text().strip()==digest(HERE/'Sonda.json')
    assert cfg['weights']==digest(PATH) and cfg['code']==digest(HERE/'orientacion62.py')
    net=Probe()
    with np.load(PATH,allow_pickle=False) as z:net.load_state_dict({k:torch.from_numpy(z[k]) for k in z.files})
    data=[]
    for name in FRESH:
        x,y,moving=get(name)
        p=predict(net,x,'cpu')*np.array(cfg['scale'])
        with np.load(ROOT/f'pred-{name}.npz',allow_pickle=False) as z:r=z['r'][9:12].mean(0)
        data.append((p,r,y,moving))
    p,r,y,moving=(np.concatenate(group) for group in zip(*data))
    result={}
    for label,i in [('total',np.ones(len(y),bool)),('movimiento',moving),('quieto',~moving)]:
        a=p[i];b=r[i];u=y[i]
        result[label]=dict(n=len(a),zero=stats(np.zeros_like(a),u),probe=stats(a,u),
                          original=stats(b,u[:,:,:3]))
        print(label,len(a),'sonda',np.round(abs(a-u).mean((0,1)),5),'nulo',np.round(abs(u).mean((0,1)),5))
    save(HERE/'Orientacion.json',result)
if __name__=='__main__':
    torch.set_num_threads(2)
    if '--entrenar' in sys.argv:train()
    else:audit()
