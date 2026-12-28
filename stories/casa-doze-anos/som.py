"""Efeitos sintetizados + cama musical + voz -> mix a -14 LUFS. python3 som.py"""
import numpy as np, subprocess, wave, json, os
SR=48000; T=1950/30; N=int(T*SR); R=np.random.default_rng(4)
raw=subprocess.run(['ffmpeg','-v','error','-i','audio/voice_corte.wav','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout
voz=np.zeros(N); v=np.frombuffer(raw,'f4'); voz[:min(N,len(v))]=v[:N]
fx=np.zeros(N); bed=np.zeros(N)
def put(b,t,x,g=1.):
    i=int(t*SR); n=min(len(x),N-i)
    if i>=0 and n>0: b[i:i+n]+=x[:n]*g
t_=lambda d:np.arange(int(d*SR))/SR
def bp(x,lo,hi):
    F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); F*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4); return np.fft.irfft(F,len(x))
nz=lambda d,lo,hi:(lambda x:x/np.abs(x).max())(bp(R.normal(size=int(d*SR)),lo,hi))
def env(d,a,k): t=t_(d); return np.minimum(t/a,1)*np.exp(-t*k)
def tone(f,d,a=.004,k=8,h=(1,.4,.2)): t=t_(d); return sum(c*np.sin(2*np.pi*f*(i+1)*t) for i,c in enumerate(h))*env(d,a,k)
def sino(f,d=1.2): t=t_(d); return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6)+.3*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*12))*env(d,.002,4)
def batida(f=140,d=.16): return tone(f,d,.001,35,(1,.5,.3))+.5*nz(d,300,2500)*env(d,.001,60)
def whoosh(d=.5): t=t_(d); return nz(d,400,3500)*np.sin(np.pi*t/d)**2
def papel(d=.12): return nz(d,1500,7000)*env(d,.004,35)
def risada(f,d=1.6):
    o=np.zeros(int(d*SR))
    for i in range(int(d/.17)):
        t=t_(.11); p=2*np.pi*f*(1+.12*np.exp(-t*20))*(1-.015*i)*t; s=sum(np.sin(p*k)/k for k in range(1,9)); x=bp(s,500,1800)*np.sin(np.pi*t/.11); put(o,i*.17+R.uniform(0,.02),x) if 0 else o.__setitem__(slice(int(i*.17*SR),int(i*.17*SR)+len(x)),x[:max(0,len(o)-int(i*.17*SR))][:len(x)]) if int(i*.17*SR)+len(x)<=len(o) else None
    return o/np.abs(o).max()*np.linspace(1,.5,len(o))
P=lambda t,x,g:put(fx,t,x,g)
# efeitos gravados do ElevenLabs (audio/efeitos), pico = 1; at = instante do ataque dentro do arquivo
CX={}
def E(n,a=0.,d=None,lo=60,hi=12000):
    if n not in CX: x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',(f'audio/efeitos/{n}.mp3' if os.path.exists(f'audio/efeitos/{n}.mp3') else f'../placa-trocada/audio/efeitos/{n}.mp3'),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype(float); CX[n]=x
    x=bp(CX[n],lo,hi)[int(a*SR):None if d is None else int((a+d)*SR)].copy(); k=min(len(x)//4,int(.03*SR)); x[-k:]*=np.linspace(1,0,k); x[:96]*=np.linspace(0,1,96); return x/np.abs(x).max()
W=json.load(open('audio/words_corte.json')); 
def Tw(w,n=1,a=0.): return [q['s'] for q in W if q['w']==w and q['s']>=a][n-1]
def F(n,d,t,g,i=.3,o=.4,a=0.,lo=60,hi=12000):   # trecho longo com entrada e saída suaves
    x=E(n,a,d,lo,hi); q=t_(d)[:len(x)]; P(t,x*np.minimum(1,np.minimum(q/i,(d-q)/o).clip(0)),g)
# 1 venda: chave troca de mão, depois uma venda a cada 0,2 s
P(.95-.26,E('chave',0),.26); P(1.2-.03,E('nota',.12,.3),.2)
for i in range(11):
    P(1.95+i*.2-.03,E('nota',.12,.2),.20)
    if i%3==2: P(1.95+i*.2,E('registradora',0,.5),.07)
P(4.3,E('registradora',0,1.0),.15)
# 2 mercearia
P(5.35,E('sininho',.12),.10); P(Tw('boca')-.12,E('espanto',.05),.20); P(Tw('ombros:'),whoosh(.35),.09); P(Tw('ficar'),sino(1900,.7),.08)
# 4 ponte e rio
P(14.05,whoosh(.55),.16); F('rio',8.,14.31,.10); 
for q in (15.0,16.0): P(q,E('martelo',0,.75,150),.13)
for i in range(12): P(Tw('ganhavam')+.1+((i*5)%12)*.075-.05,tone(1500+90*i,.12,.002,30,(1,.3)),.025)
P(Tw('ganhavam')+.35-.21,E('chaves',0),.22)
# 6 carro e barco
P(21.8,E('carro',.0,2.4,60,7000),.26); P(25.01-.1,whoosh(.35),.13); F('lancha',1.95,24.95,.24,.15,.4,0.,60,6000)
# 7 porta, buzinas, caminhões
P(26.9,E('porta',.02,.9),.18); P(28.69,E('buzina1',0),.24); P(29.45,E('buzina2',.04,1.6),.20)
F('caminhoes',4.4,29.2,.22,.8,.5,0.,45,6000); P(30.9,E('buzina1',0,.7),.13); P(32.2,E('buzina2',.04,1.0),.13)
# 8 famílias, chaves, fechadura
P(33.34,whoosh(.35),.10); P(Tw('chaves.')-.21-.1,E('chaves',0),.30); P(35.43,E('fecha',.0),.30); P(36.35-.15,E('cadeado',.0),.34)
F('grito',2.3,37.0,.17,.15,.5); P(37.0,batida(75,.35),.16)
for i,a in enumerate((.35,.85,1.40)): P(39.35+i*.4,E('passos',a,.25),.15)
# 9 livro, linhas, tábuas virando ouro
P(41.0-.56,E('livro',0),.26)
for i in range(12): P(42.09+(i+1)/12-.02,E('nota',.12,.12,900),.10)
F('rio',5.,44.6,.07,.6,.5,1.)
for i in range(12): P(45.5+(i+.5)/12*1.17,tone(330*2**(i/12),.30,.002,12,(1,.4,.2)),.05); P(45.5+(i+.5)/12*1.17,batida(190+8*i,.09),.08)
# 10 virada
P(47.07,batida(70,.4),.28); P(47.07,sino(330,1.5),.12); P(48.3,whoosh(.9),.16); P(50.3,sino(247,1.3),.11)
# 11 queda
for i in range(12): P(51.5+i*.13-.03,E('nota',.12,.13),.17)
P(53.62-.05,E('fecha',.0),.34); P(54.15-.30,E('lacre',0),.24); P(55.0-.03,E('maco',.22,.45),.24); P(55.0,batida(80,.35),.2)
# 12 mercearia: passos, mala, silêncio
P(56.35,E('sininho',.12),.14)
for i,a in enumerate((.35,.85,1.40,1.95)): P(56.6+i*.48,E('passos',a,.25),.16)
P(58.72-.02,E('mala',0),.24)
# cama: baixo + acordes dedilhados, para no "Silêncio"
BPM=112; b=60/BPM; CH=[(45,52,57,60),(41,48,53,57),(43,50,55,59),(40,47,52,56)]; hz=lambda m:440*2**((m-69)/12); i=0; q=0.
while q<60.25:
    c=CH[(i//8)%4]; grave=26.8<q<41 or q>50.9
    if i%4==0: put(bed,q,tone(hz(c[0]-12 if c[0]>43 else c[0]),.55,.006,5,(1,.5,.25)),.55)
    if i%2==1: put(bed,q,sum(tone(hz(n+(0 if grave else 12)),.22,.004,16,(1,.3)) for n in c[1:]),.16)
    if i%4==2: put(bed,q,nz(.06,3000,9000)*env(.06,.001,60),.12)
    i+=1; q=i*b/2
bed[int(60.25*SR):int(60.45*SR)]*=np.linspace(1,0,int(60.45*SR)-int(60.25*SR)); bed[int(60.45*SR):]=0
put(bed,64.6,tone(hz(45),.45,.004,6),.5)
rms=lambda x:np.sqrt((x[np.abs(x)>1e-4]**2).mean()+1e-12); db=lambda x:20*np.log10(x)
bed*=rms(voz)/rms(bed)*10**(-17/20)
amb=nz(T,80,500)*.004                                      # chão de sala contínuo: nunca zero digital
# efeito abaixa 6,5 dB só enquanto há voz (subida e descida de ~60 ms)
fv=np.convolve(voz**2,np.ones(int(.12*SR))/int(.12*SR),'same')**.5; g=1-.53*np.clip(fv/(.25*rms(voz)),0,1); fx*=np.convolve(g,np.ones(int(.06*SR))/int(.06*SR),'same')
mix=voz+fx*.75+bed+amb; f=np.linspace(1,0,int(.12*SR)); mix[-len(f):]*=f
wav=lambda p,x:(lambda w:(w.setnchannels(1),w.setsampwidth(2),w.setframerate(SR),w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes()),w.close()))(wave.open(p,'wb'))
wav('audio/mix_bruto.wav',mix*.7/np.abs(mix).max()*1.2)
A='loudnorm=I=-14:TP=-1.5:LRA=11'; j=subprocess.run(['ffmpeg','-hide_banner','-i','audio/mix_bruto.wav','-af',A+':print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(j[j.rindex('{'):])
subprocess.run(['ffmpeg','-v','error','-y','-i','audio/mix_bruto.wav','-af',f"{A}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}",'-ar',str(SR),'-ac','2','audio/mix_v1.wav'],check=True)
subprocess.run('ffmpeg -v error -y -i audio/mix_v1.wav -af volume=1.1dB audio/m2.wav && mv audio/m2.wav audio/mix_v1.wav && rm audio/mix_bruto.wav',shell=True,check=True)
print('cama vs voz %.1f dB | efeitos vs voz %.1f dB'%(db(rms(bed)/rms(voz)),db(rms(fx*.75)/rms(voz))))
for t in np.arange(0,65,1.):
    a=slice(int(t*SR),int((t+1)*SR)); v=voz[a]; q=fx[a]*.75
    if np.sqrt((v**2).mean())>.01 and np.sqrt((q**2).mean())>.45*np.sqrt((v**2).mean()): print('efeito alto sob a voz em %d s: %.1f dB'%(t,db(np.sqrt((q**2).mean()/(v**2).mean()))))
