"""Escenas emparejadas. En cada bloque solo cambia la apariencia del operador."""
import csv,sys,math,os,subprocess,random
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np,cv2 as cv
cv.setNumThreads(1)
pos=['basal','vecino','tres_dedos','dedo_derecha','doble_campo','pequeno','oscuro','retirada_gradual','textura','cambio_luz']
neg=['sin_palidez','flash_color','una_dorsal','otro_dedo','dos_dedos','vecino_cambia','enfrentados','desincronizado','dos_manchas','luz_puntual','doble_flash','doble_asimetrico']
def render(args, *, duration=None, tail=None, stress=None, rest_time=None, recording=None):
 out,num,k,seed,look,hidden=args
 rng=np.random.default_rng(seed);u=rng.uniform
 hz=int(rng.choice([20,25,30,36]));w,h=162,288
 if getattr(stress,'frame_rate',None) is not None:hz=stress.frame_rate
 r=u(21,39); d=2*r
 tx=w*u(.35,.62); cy=h*u(.24,.41)
 many=k in ['doble_campo','pequeno','doble_flash','doble_asimetrico','dedo_derecha','tres_dedos','otro_dedo','vecino','vecino_azul','dos_pulsos','vecino_cambia','dos_dedos']
 if many: tx=w*.335;r=u(15,21);d=r*2
 tilt=u(-.6,.6) if k=='oblicuo' else u(-.26,.26)
 if k=='dedo_derecha':tx=w*.69
 if k=='pequeno':r=u(12.5,16);d=r*2
 if k=='doble_campo':r=u(19,22.5);d=r*2
 if k=='tres_dedos':tx=w*.265;r=u(13,16);d=r*2
 if many:tilt=u(-.042,.042)
 phi=math.atan(tilt); s,c=math.sin(phi),math.cos(phi)
 # Escalar la geometría antes de muestrear textura, oclusión y color.
 scale=getattr(getattr(stress,'take',None),'native',1)
 assert scale in (1,2,3)
 if scale!=1:
  w*=scale; h*=scale; r*=scale; d*=scale; tx*=scale; cy*=scale
 Y,X=np.mgrid[:h,:w].astype(np.float32)
 x=((X-tx)*c-(Y-cy)*s)/r;y=((Y-cy)*c+(X-tx)*s)/r
 rad=x*x+np.minimum(y,0)**2
 mask=np.clip((1-rad)*15,0,1)[:,:,None]
 tone=u(92,135) if k=='oscuro' else u(143,228)
 skin=tone*np.array([1,u(.57,.79),u(.43,.57)],np.float32)
 shade=1-.19*rad+.035*np.cos(x*4+y*1.2)+.018*np.cos(53*np.sqrt(x*x+1.3*y*y))
 if k not in ['una_dorsal','material']:
  for z in [u(1.21,1.78),u(3.12,3.68)]:
   shade-=u(.058,.144)*np.exp(-((y-z-x*.05-.14*x*x)/u(.038,.09))**2)
 face=skin*shade[:,:,None]+rng.normal(0,1.2,(h,w,1)).astype('f')
 if k in ['una_dorsal','solo_unas']:
  nail=(x/.78)**2+((y-.09)/1.02)**4
  face+=np.clip((1-nail)*9,0,1)[:,:,None]*np.array([10,20,32],np.float32)-22*np.exp(-((nail-1.09)*7)**2)[:,:,None]
 bg=rng.uniform(12,min(tone*.48,74),(1,1,3)).astype('f')+rng.normal(0,2,(h,w,1)).astype('f')
 base=bg*(1-mask)+face*mask
 sx=u(-.16,.16);sy=u(.04,.29)
 patch=np.exp(-1.45*(((x-sx)/.89)**2+((y-sy)/1.02)**2)**1.45)*mask[:,:,0]
 if k=='palma':patch*=0
 if k=='desfase':patch=np.exp(-2*(x*x+(y-1.94)**2))*mask[:,:,0]
 a=u(.085,.204)*tone
 gain=patch[:,:,None]*np.array([a*u(-.04,.42),a,a*u(.39,.9)],np.float32)
 if k in ['balance','brillo']:gain[:,:,:]=1
 if k in ['brillo','destello']:gain=(patch[:,:,None] if k=='destello' else np.ones((h,w,1),'f'))*np.array([a*1.06,a,a*.95],'f')
 if k=='balance':gain*=np.array([0,a,a*.43],'f')
 if k in ['luz_local','artefacto_azul']:
  gain=patch[:,:,None]*np.array([a*u(.58,1.2),a,a*u(.94,1.5)],'f')
 if k in ('flash_color','doble_flash'):gain=patch[:,:,None]*np.array([a*u(.2,1.1),a,a*u(.8,1.48)],'f')
 if k=='sombra':gain=-(patch[:,:,None])*np.array([a,a*.25,a*.3],'f')
 if k in ['sin_palidez','solo_operador','pulso']:gain*=0
 if k=='pulso':gain=patch[:,:,None]*np.array([0,3,1.4],'f')
 if k in ['vecino_cambia','guante_sin_palidez','camara','operador_claro','otro_dedo','guante_estatico']:gain*=0
 other=np.zeros_like(base)
 if many:
  dx2=round((-.37 if k=='dedo_derecha' else .27 if k=='tres_dedos' else .371)*w);dy2=int(u(-.03,.05)*h)
  move=np.float32([[1,0,dx2],[0,1,dy2]])
  othermask=cv.warpAffine(mask,move,(w,h))[:,:,None]
  base=base*(1-othermask)+cv.warpAffine(face,move,(w,h))*othermask
  if k=='tres_dedos':
   third=np.float32([[1,0,dx2*2],[0,1,-dy2]])
   m3=cv.warpAffine(mask,third,(w,h))[:,:,None]
   base=base*(1-m3)+cv.warpAffine(face,third,(w,h))*m3
  other=cv.warpAffine(patch,move,(w,h))[:,:,None]*np.array([0,.21*tone,.12*tone],'f')
 start=0 if hidden else u(.65,1.55)
 if rest_time is not None:start=rest_time
 hold=u(.22,.58) if k=='breve' else u(.68,2.85)
 release=round((start+hold)*hz)/hz
 T=u(.44,.72) if k=='rapido' else u(2.5,4.3) if k=='lento' else u(.62,2.26)
 post=T+u(.70,2.2)
 # Experimento pareado de duración. Conservar ambos sorteos anteriores para
 # que la misma semilla mantenga el aspecto y el movimiento de la escena.
 if duration is not None:
  assert k in pos and duration>0 and tail is not None and tail>=0
  T=duration
  post=T+tail
 if recording is not None:post=recording
 if k=='incompleto':post=T*.45
 if k=='doble':post+=3.8
 if k=='muy_breve':release=round((start+.19)*hz)/hz
 if k=='recorte':post=min(T,.6)
 release=max(release,math.ceil((2.4-post)*hz)/hz)
 if stress is not None:
  release+=stress.phase/hz
 length=math.ceil((release+post)*hz)
 direction=int(rng.choice([-1,1]))
 if many:direction=1 if k=='dedo_derecha' else -1
 lag=u(.025,.15)
 if k=='retirada_gradual':lag=u(.12,.21)
 if k=='parcial':lag=1.1
 rr=r*u(.85,1.27)
 speed=u(-.24,.24)*r if k!='deriva' else u(.33,.59)*r
 speedY=u(-.19,.19)*r
 ang=u(-.32,.32)
 finger_color=skin*u(.83,1.23)
 gloves={'gris':[145,156,159],'guante_estatico':[56,110,157],'operador_claro':[234,232,225],'mano_oscura':[18,22,28],'azul':[42,111,179],'blanco':[230,232,221],'negro':[30,31,37],'vecino_azul':[26,91,152],'guante_sin_palidez':[60,130,194],'guante_lateral':[246,241,233]}
 if look in gloves:finger_color=np.array(gloves[look],np.float32)
 # Porciones disjuntas en la cara palmar, sin usar la región estimada por el motor.
 a1=(x>.035)[:,:,None].astype('f')
 a2=(y>.14)[:,:,None].astype('f')
 opa=1 if seed%2 else -1
 if k=='textura':gain*=1+0.25*np.sin(10*x+3*y)[:,:,None]
 if k=='tono':gain*=(.70+.47*a1)
 if k=='gradiente':gain*=np.clip(1.+.45*opa*x+.24*y,.5,1.5)[:,:,None]
 # Controles sin perfusión simulada. Luces programadas en parches independientes.
 if k=='lateral':gain*=a1
 if k=='isla':gain*=a1*a2
 if k=='dos_manchas':gain*=np.clip(a1*a2+(1-a1)*(1-a2),0,1)
 if k=='luz_puntual':gain=patch[:,:,None]*np.array([22,26,25],dtype='f')*(.6+.4*a1)

 # El laboratorio de duración puede especificar oclusión y distribución
 # del contraste. Los demás protocolos conservan sus sorteos y escenas.
 if hasattr(stress,'prepare'):
  lag,gain=stress.prepare(lag,gain,x,y,k in pos)
 shape=u(.85,1.7)
 fn=Path('build')/out/f'{num:04d}.mp4';fn.parent.mkdir(exist_ok=True,parents=True)
 quality=['-crf',str(int(u(17,29)))]
 if hasattr(stress,'encoding'):
  quality=stress.encoding(hz,quality)
 outputs=[(fn,quality)]
 if hasattr(stress,'extra_encodings'):outputs.extend(stress.extra_encodings(hz))
 command=['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(hz),'-i','-']
 for filename,settings in outputs:
  command+=['-c:v','libx264','-threads','1',*settings,'-preset','veryfast','-pix_fmt','yuv420p','-y',str(filename)]
 with subprocess.Popen(command,stdin=subprocess.PIPE) as p:
  for j in range(length):
   t=j/hz;q=t-release
   if k=='doble' and q>1.35:q-=3.2
   mac=1-math.exp(-max(0,q)*1.5)
   dx=mac*speed;dy=mac*speedY
   if k=='camara':dx+=5*math.sin(11*t)
   if k=='desplazamiento' and q>=0:dx+=1.27*r
   if k=='dedo_distinto' and q>=0:dx+=.92*r
   g=math.exp(-math.log(10)*(max(q,0)/T)**shape) if t>=start else 0
   if stress is not None and t>=start and k in pos:
    g=stress.recovery(max(q,0)/T)
   if k=='pulso':g=math.sin(7*t)
   if k=='incompleto':g=1-max(0,q)/T
   im=base+gain*g
   # Iluminación local sobre la piel, antes del movimiento y de la oclusión.
   if hasattr(stress,'illuminate'):stress.illuminate(im,t,q)
   if k=='cambio_luz':im*=1+.018*math.sin(4.3*t)
   if k=='enfrentados':im=base+gain*g*(1.-1.55*a2)
   if k in ('desincronizado','doble_asimetrico'):
    g2=math.exp(-math.log(10)*(max(0,q)/(.26*T))**shape) if t>=start else 0
    im=base+gain*((1-a1)*g+a1*g2)

   if k in ['otro_dedo','vecino_cambia','dos_pulsos','dos_dedos']:im+=other*g
   if getattr(stress,'neighbor_pulse',False):im+=other*g
   if k=='varios':im+=gain*math.exp(-25*(q-.87)**2)
   im=cv.warpAffine(im,np.float32([[1,0,dx],[0,1,dy]]),(w,h),borderMode=cv.BORDER_REPLICATE)
   offset=max(0,(start-t)/.13,q/lag)
   if k in ['tapado','guante_estatico','mano_oscura']:offset=0
   if k=='sin_retirada':offset=10
   if k in ['lado','guante_lateral']:offset+=1.42
   if k=='parcial' and q>0:offset=min(.9,offset)
   if offset<1+w/rr and not getattr(stress,'no_operator',False):
    U=direction*(X-tx-dx)/rr; V=(Y-cy-dy)/rr
    along=U*math.cos(ang)+V*math.sin(ang)-offset
    across=V*math.cos(ang)-U*math.sin(ang)
    op=np.minimum(along,0)**2+across**2
    al=np.clip((1-op)*15,0,1)[:,:,None]
    nail=np.clip((1-(along/.72)**4-(across/.66)**2)*6,0,1)
    operator=(1-.21*op)[:,:,None]*finger_color
    if k!='sin_una' and look not in gloves:operator+=nail[:,:,None]*np.array([9,17,23],'f')
    if k=='solo_operador':operator+=nail[:,:,None]*np.array([0,28,14],'f')*math.exp(-2*abs(q+.8))
    im=im*(1-al)+al*operator
    if k in ['dos_pulsos','dos_dedos']:
     second=np.minimum((X-tx-dx-dx2)/rr-offset,0)**2+((Y-cy-dy-dy2)/rr)**2
     b=np.clip((1-second)*12,0,1)[:,:,None]
     im=im*(1-b)+b*np.array([63,95,173],'f')
   if stress is not None:im=stress.capture(im,t)
   pixels=im.clip(0,255).astype('uint8').tobytes()
   if hasattr(stress,'digital'):pixels=stress.digital(pixels,t,q)
   if hasattr(stress,'observe_pixels'):stress.observe_pixels(pixels)
   p.stdin.write(pixels)
  p.stdin.close(); assert p.wait()==0
 return dict(id=fn.stem,operator=look,seed=seed,scene=k,expected=int(k in pos),fps=hz,release=release,t90=T if k in pos else '',power=shape,
  x=tx,y=cy,r=r,tilt=tilt,speed=speed,speedY=speedY,dir=direction,rr=rr,ang=ang,lag=lag,rest=start)
def main(group,seed,count):
 scenarios=(pos+neg)*count
 random.Random(seed).shuffle(scenarios)
 with ProcessPoolExecutor(int(os.getenv('THREADS',5)))as pool:
  looks=['sin_guante','azul','gris','blanco','negro']
  # En cada escena 1/4 de las tomas comienza con el operador ya en contacto.
  # Separar la condición de reposo de las etiquetas y de la orientación.
  assert count%4==0
  hidden=[(scenarios[:i].count(k)%4+(scenarios[:i].count(k)//4)+(pos+neg).index(k))%4==0 for i,k in enumerate(scenarios)]
  rows=list(pool.map(render,[(group,5*i+j,k,seed+5179*i,look,hidden[i]) for i,k in enumerate(scenarios) for j,look in enumerate(looks)]))
 for k in pos+neg:
  # Igual giro en las cinco versiones de cada escena.
  subset=[r for r in rows if r['scene']==k]
  for i,r in enumerate(subset):r['ccw']=((i//5)%4)*90
 for r in rows:
  if not r['ccw']:continue
  f=Path('build')/group/(r['id']+'.mp4');tmp=f.with_suffix('.tmp.mp4')
  subprocess.run(['ffmpeg','-nostdin','-v','error','-display_rotation',str(r['ccw']),'-i',str(f),'-map','0:v:0','-c','copy','-y',str(tmp)],check=True)
  tmp.replace(f)
 with (Path('build')/(group+'.csv')).open('w',newline='') as o:
  w=csv.DictWriter(o,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
 print(group,len(rows))
if __name__=='__main__':
 if (Path('build')/sys.argv[1]).exists():raise SystemExit('El directorio ya existe')
 main(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
