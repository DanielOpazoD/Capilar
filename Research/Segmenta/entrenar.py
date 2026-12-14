"""Segmentación local condicionada a un eje, no clasificador de diagnóstico ni de cara de la mano."""
from pathlib import Path
import torch,cv2 as cv,numpy as np,json,sys
from torch import nn
from torch.nn import functional as F
cv.setNumThreads(1);torch.set_num_threads(4)
torch.manual_seed(6151)
Y,X=(np.mgrid[:32,:32].astype('f')-15.5)/14.55
R=Path('Research/Segmenta/final');R.mkdir(exist_ok=True)
def block(a,b):
 return nn.Sequential(nn.Conv2d(a,b,3,padding=1),nn.ReLU(),nn.Conv2d(b,b,3,padding=1),nn.ReLU())
class Pad(nn.Module):
 def __init__(self):
  super().__init__()
  self.a=block(3,8);self.b=block(8,16);self.c=block(16,24)
  self.d=block(40,16);self.e=block(24,8);self.out=nn.Conv2d(8,1,1)
 def forward(self,image):
  a=self.a((image-.5)*2);b=self.b(F.max_pool2d(a,2));c=self.c(F.max_pool2d(b,2))
  d=self.d(torch.cat((F.interpolate(c,scale_factor=2.),b),1))
  return self.out(self.e(torch.cat((F.interpolate(d,scale_factor=2.),a),1)))
def dataset(part):
 with np.load('build/patches.npz')as z:
  ix=z['split']==part
  return tuple(z[k][ix] for k in ('rgb','target','skin'))
def patch(data,i,r,mode):
 rgb,mask,tissue=data
 a=rgb[i].astype('f'); y=mask[i].copy();z=np.zeros_like(y)
 if mode=='limpio':return a,y,z
 U=r.uniform
 def tone(a):
  return a*U(.40,1.13)*U(.90,1.10,(1,1,3))+U(-9,12)
 # Fondo y dedos vecinos. La máscara solo identifica la punta solicitada.
 a=tone(a)
 bg=U(8,242)+U(-25,25,3)
 a=np.where(tissue[i,:,:,None]>0,a,bg)
 if r.random()<.55:
  k=r.integers(len(rgb));dx=r.choice([-1,1])*r.integers(14,19)
  part=np.roll(tone(rgb[k]),dx,axis=1)
  valid=np.roll(tissue[k],dx,axis=1)&(1-tissue[i])
  valid[:, :12 if dx>0 else 0]=0
  if dx<0:valid[:,20:]=0
  a=np.where(valid[:,:,None]>0,part,a)
 m=cv.getRotationMatrix2D((15.5,15.5),U(-15,15),U(.79,1.2));m[:,2]+=U(-2.7,2.7,2)
 a=cv.warpAffine(a,m,(32,32),borderMode=cv.BORDER_REPLICATE)
 y=cv.warpAffine(y,m,(32,32),flags=cv.INTER_NEAREST)
 if mode=='train':
  q=U(0,1)
  mode='vacio' if q<.06 else r.choice(['piel','piel','azul','marfil','negro','gris']) if q<.64 else 'libre'
 if mode=='vacio':
  a[:]=bg if r.random()<.5 else a[15,16];y[:]=0
 elif mode!='libre':
  # Superficie con borde redondeado, lateral y de inclinación variable.
  ang=U(-.75,.75);u=X*r.choice([-1.,1.]);v=Y
  h=u*np.cos(ang)+v*np.sin(ang)-U(-.48,1.04);w=u*np.sin(ang)-v*np.cos(ang)-U(-.26,.26)
  radius=U(.39,.72)
  dist=np.hypot(np.minimum(h,0),w)/radius
  z=(dist<1).astype('uint8')
  base=dict(azul=[46,132,210],marfil=[229,225,211],negro=[37,40,45],gris=[148,153,159],piel=[197,142,116])[mode]
  color=np.array(base)*U(.72,1.1)+U(-19,19,3)
  op=(1-U(.08,.36)*dist**2)[:,:,None]*color+U(-10,10)*w[:,:,None]
  a=np.where(z[:,:,None]>0,op,a);y[z>0]=0
 a=cv.GaussianBlur(a,(3,3),U(.1,1.2))+r.normal(0,U(.2,4),a.shape)
 return np.clip(a,0,255),y,z
def batch(data,idx,r,mode):
 a,y,z=map(np.array,zip(*(patch(data,i,r,mode)for i in idx)))
 x=torch.from_numpy(a.transpose(0,3,1,2)).float()/255.
 return x,torch.from_numpy(y[:,None]).float(),z
def scores(y,p,z):
 y=y.astype(bool);p=p>.5;z=z.astype(bool)
 i=(p&y).sum();total=(p|y).sum()
 return dict(n=len(y),iou=float(i/total),dice=float(2*i/(total+i)),recall=float(i/y.sum()),precision=float(i/p.sum()),operador=float((z&p).sum()/max(1,z.sum())))
def evalset(d,mode):
 return batch(d,range(len(d[0])),np.random.default_rng(149),mode)
def train():
 tr=dataset('train');va=dataset('val')
 ev=[evalset(va,x) for x in ['limpio','libre','piel','azul','marfil','negro','gris']]
 r=np.random.default_rng(87315);model=Pad().to(memory_format=torch.channels_last)
 optim=torch.optim.AdamW(model.parameters(),lr=.0025)
 best=-1;hist=[]
 for epoch in range(18):
  if epoch in (10,15):optim.param_groups[0]['lr']*=.4
  model.train();idx=r.permutation(np.tile(np.arange(len(tr[0])),3))
  for j in range(0,len(idx),64):
   x,y,_=batch(tr,idx[j:j+64],r,'train')
   o=model(x);p=o.sigmoid()
   loss=F.binary_cross_entropy_with_logits(o,y)+(1-(2*(p*y).sum()+1)/(p.sum()+y.sum()+1))
   optim.zero_grad();loss.backward();optim.step()
  model.eval()
  with torch.no_grad():
   m=[scores(y.numpy()[:,0],model(x).sigmoid().numpy()[:,0],z) for x,y,z in ev]
  score=float(np.mean([v['iou']-.5*v['operador'] for v in m]))
  hist.append(dict(epoch=epoch+1,score=score,metrics=m))
  if score>best:
   torch.save(model.state_dict(),'build/pad.pt');best=score
  print(epoch+1,round(score,4),*[round(v['iou'],3)for v in m],flush=True)
  (R/'ajuste.json').write_text(json.dumps(hist,indent=1))
def export():
 import coremltools as ct
 model=Pad()
 model.load_state_dict(torch.load('build/pad.pt',weights_only=True))
 model=nn.Sequential(model.eval(),nn.Sigmoid()).eval()
 test=torch.rand(1,3,32,32)
 ml=ct.convert(torch.jit.trace(model,test),convert_to='neuralnetwork',inputs=[ct.TensorType(name='image',shape=test.shape)],outputs=[ct.TensorType(name='pad')],minimum_deployment_target=ct.target.iOS14,compute_units=ct.ComputeUnit.CPU_ONLY)
 ml.author='Capilar 2.1.5'
 ml.short_description='Región distal visible en un recorte alineado de 2,2 diámetros. Etiquetas débiles y oclusiones simuladas. Investigación.'
 ml.save('Resources/Pad.mlmodel')
 va=dataset('val');x,y,z=evalset(va,'piel')
 def native(x):
  return np.stack([ml.predict({'image':u[None]})['pad'].reshape(32,32)for u in x.numpy()])
 err=float(np.abs(native(x)-model(x).detach().numpy()[:,0]).max());print('Diferencia',err);assert err<.003
 result={'diferencia_max_coreml':err}
 for name in ['limpio','libre','piel','azul','marfil','negro','gris']:
  x,y,z=evalset(dataset('test'),name)
  result[name]=scores(y.numpy()[:,0],native(x),z)
 print(result)
 (R/'prueba.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':
 if '--export' not in sys.argv:train()
 export()
