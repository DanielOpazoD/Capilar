"""Extrae hasta 4800 entradas completas (ZIP64), comprueba CRC y separa por persona.
Solo se conservan las caras palmares. El registro de identidad y los originales se quedan localmente."""
from pathlib import Path
import struct,zlib,io,json,hashlib,csv,random,collections,sys
import cv2 as cv,numpy as np
cv.setNumThreads(1)
def records(file):
 with open(file,'rb')as f:
  while True:
   h=f.read(30)
   if len(h)<30:break
   q=struct.unpack('<4s5H3I2H',h)
   if q[0]!=b'PK\x03\x04':break
   fn=f.read(q[-2]).decode();ex=f.read(q[-1])
   l=int.from_bytes(ex[12:20],'little')if q[-4]==2**32-1 else q[-4]
   data=f.read(l)
   if len(data)!=l:break
   content=zlib.decompress(data,-15) if q[3]==8 else data
   assert zlib.crc32(content)==q[-5]
   yield Path(fn).name,content
def main(file):
 target=Path('build/inputs')
 target.mkdir(parents=True,exist_ok=True)
 m={};n=0;items=[]
 for name,content in records(file):
  if name=='HandInfo.csv':
   assert hashlib.sha256(content).hexdigest()=='5f14f117603428c468896c41f85f8fa3dbe6ccfd61021ad3711ce78b71eb9848'
   m={r['imageName']:r for r in csv.DictReader(io.StringIO(content.decode()))}
  if name not in m:continue
  n+=1
  label=m[name]
  if label['aspectOfHand'].startswith('palmar') and int(label['age'])>=18:
   im=cv.imdecode(np.frombuffer(content,np.uint8),cv.IMREAD_REDUCED_COLOR_2)
   assert im is not None
   fn=target/(str(n).zfill(5)+'.png')
   h=hashlib.sha256(content).hexdigest()
   assert cv.imwrite(str(fn),cv.rotate(im,cv.ROTATE_180),[cv.IMWRITE_PNG_COMPRESSION,1])
   items.append(dict(file=fn.name,person=label['id'],sha256=h))
  if n==4800:break
 assert n==4800 and len(set(r['sha256'] for r in items))==len(items)
 persons=sorted(set(r['person']for r in items));random.Random(63748).shuffle(persons)
 for r in items:
  n=persons.index(r['person']);r['group']=n
  r['set']='test'if n<15 else 'val'if n<25 else 'train'
  del r['person']
 Path('build/real.json').write_text(json.dumps(items))
 print('Imágenes',len(items),'personas',len(persons),collections.Counter(x['set'] for x in items))
if __name__=='__main__':main(sys.argv[1])
