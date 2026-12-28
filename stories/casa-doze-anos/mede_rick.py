"""Medição quadro a quadro: python3 mede_rick.py <pastaA> <pastaB> [pastaC]. Tudo em 360x640, faixa da legenda (64-76 % da altura) fora da conta."""
import sys,glob,numpy as np
from PIL import Image
from scipy import ndimage as nd
def linha(a,Y):
    """contorno do rosto: largura do traço escuro logo abaixo da maior mancha clara e neutra, em px e em % da largura do rosto"""
    mx=a.max(2); s=(mx-a.min(2))/np.maximum(mx,1e-6); L,n=nd.label(nd.binary_opening((Y>.70)&(s<.20),iterations=1)); best=None
    for k,sl in enumerate(nd.find_objects(L)):
        m=L[sl]==k+1; h,w=m.shape; A=m.sum()
        if not(25<w<230 and .6<h/w<1.6 and A/(h*w)>.45): continue
        cy,cx=(sl[0].start+sl[0].stop)/2,(sl[1].start+sl[1].stop)/2; T=[]
        for g in np.radians(np.r_[-10:40:4,140:190:4]):
            p=lambda r:(cy+r*np.sin(g),cx+r*np.cos(g)); r=np.arange(w*.32,w*.95,.25); yy,xx=p(r); ok=(yy>=0)&(yy<639)&(xx>=0)&(xx<359)
            v=nd.map_coordinates(Y,[yy[ok],xx[ok]],order=1); d=v<.38
            if not d.any(): continue
            i=int(d.argmax()); e=np.argmin(d[i:]) if not d[i:].all() else 0; t=e*.25
            if .5<=t<=14: T.append(t)
        if len(T)>=8 and (best is None or A>best[0]): best=(A,np.median(T),100*np.median(T)/w,np.median(a[sl][m]@[.2126,.7152,.0722]))
    return best[1:] if best else (np.nan,)*3
def med(p):
    a=np.asarray(Image.open(p).convert('RGB').resize((360,640),Image.LANCZOS)).astype(float)/255; Y=a@[.2126,.7152,.0722]; l=linha(a,Y)
    k=np.r_[0:410,486:640]; b=a[k].reshape(-1,3); y=Y[k].ravel(); mx=b.max(1); c=mx-b.min(1)+1e-9; s=c/np.maximum(mx,1e-6); r,g,u=b.T
    h=np.where(mx==r,((g-u)/c)%6,np.where(mx==g,(u-r)/c+2,(r-g)/c+4))*60; m=s>.2; q=np.percentile(y,[5,95])
    return dict(zip(NOMES,[y.mean(),100*(y<.25).mean(),100*(y<.10).mean(),s.mean(),100*(m&(h<65)).mean(),100*(m&(h>=170)&(h<260)).mean(),y.std(),q[1]-q[0],100*(y>.85).mean(),*l]))
NOMES=['brilho médio (0-1)','área de sombra (% luma<0,25)','preto profundo (% luma<0,10)','saturação média','cor quente (% do quadro)','cor azul/ciano (% do quadro)','contraste (desvio da luma)','contraste (P95-P5)','quase branco (% luma>0,85)','linha do rosto (px em 360)','linha do rosto (% do rosto)','branco do rosto (luma)']
D=[[med(p) for p in sorted(glob.glob(d+'/*.*g'))] for d in sys.argv[1:]]; M=[{n:np.array([q[n] for q in d]) for n in NOMES} for d in D]
print('%-32s'%'medida'+''.join('%16s'%x.rstrip('/').split('/')[-1][:14] for x in sys.argv[1:])+'   distância em desvios / n rostos')
for n in NOMES:
    A=M[0][n]; o='%-32s'%n+''.join('%9.3f ±%5.2f'%(np.nanmean(x[n]),np.nanstd(x[n])) for x in M)
    print(o+'  '+' | '.join('%.2f'%(abs(np.nanmean(x[n])-np.nanmean(A))/np.sqrt((np.nanvar(A)+np.nanvar(x[n]))/2)) for x in M[1:])+('  n='+'/'.join(str(int(np.isfinite(x[n]).sum())) for x in M) if 'rosto' in n else ''))
