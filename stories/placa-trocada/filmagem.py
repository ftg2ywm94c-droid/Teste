"""Quadros da câmera da garagem -> atlas 6x6 com cara de circuito interno (cinza-esverdeado, linhas, relógio 02:00)."""
import sys,glob
import numpy as np
from PIL import Image,ImageDraw,ImageFont
f=sorted(glob.glob(sys.argv[1]+'/*.png'))[:36]; assert len(f)==36,len(f)
A=Image.new('RGB',(480*6,360*6)); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf',26)
for i,p in enumerate(f):
    a=np.asarray(Image.open(p).convert('RGB').resize((480,360),Image.LANCZOS)).astype(float)/255
    y=(a@[.3,.59,.11]); y=np.clip((y-.08)*1.2,0,1)**.95
    y*=np.where((np.arange(360)//2)%2,1,.86)[:,None]; y+=np.random.default_rng(i).normal(0,.02,y.shape)
    yy,xx=np.mgrid[-1:1:360j,-1:1:480j]; y*=1-.35*np.clip(xx**2*.6+yy**2*.6-.25,0,1)
    im=Image.fromarray((np.clip(np.stack([y*.86,y*1.0,y*.88],-1),0,1)*255).astype('uint8')); d=ImageDraw.Draw(im)
    s=i//6; d.text((16,318),f'02:00:{14+s:02d}',font=F,fill='#eafff0',stroke_width=3,stroke_fill='#101a14'); d.text((318,14),'GARAGEM',font=F,fill='#eafff0',stroke_width=3,stroke_fill='#101a14')
    if i%6<4: d.ellipse((18,20,34,36),fill='#ff5040')
    d.text((44,14),'REC',font=F,fill='#eafff0',stroke_width=3,stroke_fill='#101a14')
    A.paste(im,(i%6*480,i//6*360))
A.save(sys.argv[2])
