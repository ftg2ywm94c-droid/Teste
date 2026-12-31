"""TEXTO ESPELHADO (2/2, imagem). python3 espelhado.py cantos.json video.mp4 fonte.woff2 [quadro_ini quadro_fim]
Recorta cada placa do filme pronto, desentorta e compara com o texto certo e com o texto invertido. Só conta placa com o texto inteiro no quadro,
>= 40 px de largura e leitura com força >= 0,2 (placa coberta por alguém não dá leitura). Sai com erro se o invertido vencer."""
import sys,json,io,subprocess,collections,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
J,V,F=sys.argv[1:4]; a,b=(int(x) for x in sys.argv[4:6]) if len(sys.argv)>5 else (0,10**9); INV='--inverter' in sys.argv; ESCURO={'recibo','prefeitura'}   # letra escura em fundo claro
t=TTFont(F); t.flavor=None; q=io.BytesIO(); t.save(q); fb=q.getvalue(); L=384; R={}
def ref(T,r):
    k=('|'.join(T),round(r,1))
    if k not in R:
        h=max(24,round(L/r)); im=Image.new('L',(L*4,h*4),0); d=ImageDraw.Draw(im); P=[1] if len(T)==1 else [.42,.58]; y=h*4*.09
        for s,p in zip(T,P):
            uh=h*4*.82*p; z=int(uh*.88)
            while ImageFont.truetype(io.BytesIO(fb),z).getlength(s)>L*4*.8: z-=2
            d.text((L*2,y+uh*.54),s,font=ImageFont.truetype(io.BytesIO(fb),z),fill=255,anchor='mm'); y+=uh
        R[k]=np.asarray(im.resize((L,h),1)).astype('f4')
    return R[k]
def lado(x,m):
    """parte do texto que muda ao inverter: +1 = lê certo, -1 = invertido (borda e fundo se cancelam). Aceita pequeno deslocamento."""
    H=x.shape[0]; bx=slice(int(H*.1),int(H*.9)); y=x-cv2.GaussianBlur(x,(0,0),L*.05); best=0.
    for dx in range(-6,7,2):
        for dy in (-3,0,3):
            z=np.roll(np.roll(y,dx,1),dy,0); u=(z-z[:,::-1])[bx,14:-14]; v=(m-m[:,::-1])[bx,14:-14]; c=float((u*v).sum()/np.sqrt((u*u).sum()*(v*v).sum()+1e-6))
            if abs(c)>abs(best): best=c
    return best
w,h=[int(x) for x in subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',V],capture_output=True,text=True).stdout.strip().split(',')[:2]]
Q=collections.defaultdict(list)
for f,n,T,c in json.load(open(J)): Q[f].append((n,T,np.array(c,'f4')*[w,h]))
p=subprocess.Popen(['ffmpeg','-v','error','-i',V,'-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE); C=collections.defaultdict(lambda:[0,0,0,9.]); ruim=[]; f=0
while (z:=p.stdout.read(w*h)) and f<=b:
    if f>=a and f in Q:
        g=np.frombuffer(z,'u1').reshape(h,w)
        for n,T,c in Q[f]:
            c=c.astype('f4'); lw=np.linalg.norm(c[1]-c[0]); lh=np.linalg.norm(c[3]-c[0])
            if lw<40 or lh<6 or (c<0).any() or (c[:,0]>=w).any() or (c[:,1]>=h).any(): continue
            m=ref(T,lw/lh); H=m.shape[0]; x=cv2.warpPerspective(g,cv2.getPerspectiveTransform(c,np.array([[0,0],[L,0],[L,H],[0,H]],'f4')),(L,H),flags=cv2.INTER_AREA).astype('f4')
            if INV: x=x[:,::-1].copy()
            s=lado(x,m)*(-1 if n in ESCURO else 1); k=C[n]
            if abs(s)<.2: k[2]+=1; continue
            k[0]+=1; k[3]=min(k[3],s)
            if s<0: k[1]+=1; ruim.append((f,n,round(s,2)))
    f+=1
p.kill(); print('texto espelhado (imagem): %d leituras, %d invertidas'%(sum(k[0] for k in C.values()),len(ruim)))
for n,k in sorted(C.items()): print('  %-34s lidas %4d  invertidas %d  sem leitura %d  pior leitura %.2f'%(n,k[0],k[1],k[2],k[3]))
for r in ruim[:12]: print('  f%d (%.2f s) %s leitura %.2f'%(r[0],r[0]/30,*r[1:]))
sys.exit(bool(ruim))
