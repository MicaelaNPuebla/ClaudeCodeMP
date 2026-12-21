"""Recorta el personaje de un fondo magenta #FF00FF.
Uso: python3 recortar-magenta.py entrada.jpg salida.png"""
import numpy as np,sys
from PIL import Image, ImageFilter
im=Image.open(sys.argv[1]).convert('RGB')
c=np.asarray(im).astype(np.float32)
R,G,B=c[...,0],c[...,1],c[...,2]
m=np.minimum(R,B)-G
a=1-np.clip((m-55)/(175-55),0,1)
# clean speckles: alpha blur small then threshold tiny values
A=Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))
a=np.asarray(A).astype(np.float32)/255
a[a<0.04]=0
a=np.asarray(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))).astype(np.float32)/255*0.6+a*0.4
key=np.array([255,0,255],np.float32)
aa=np.maximum(a,1e-3)[...,None]
fg=(c-(1-aa)*key)/aa
fg=np.clip(fg,0,255)
# residual spill suppression on semi-transparent edge pixels
edge=(a<0.98)
mm=np.minimum(fg[...,0],fg[...,2])-fg[...,1]
sp=np.clip(mm,0,None)*edge
fg[...,0]-=sp; fg[...,2]-=sp
out=np.dstack([np.clip(fg,0,255),a*255]).astype(np.uint8)
o=Image.fromarray(out,'RGBA'); bb=o.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox()
pad=16; bb=(max(bb[0]-pad,0),max(bb[1]-pad,0),min(bb[2]+pad,o.width),min(bb[3]+pad,o.height))
o.crop(bb).save(sys.argv[2],optimize=True)
