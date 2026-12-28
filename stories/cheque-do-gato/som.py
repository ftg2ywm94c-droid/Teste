"""Efeitos sintetizados + cama musical + voz -> mix a -14 LUFS. python3 som.py"""
import numpy as np, subprocess, wave, json, os
SR=48000; T=1771/30; N=int(T*SR); R=np.random.default_rng(4)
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
    if n not in CX: x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',next(p for p in (f'audio/efeitos/{n}.mp3',f'../casa-doze-anos/audio/efeitos/{n}.mp3',f'../placa-trocada/audio/efeitos/{n}.mp3') if os.path.exists(p)),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype(float); CX[n]=x
    x=bp(CX[n],lo,hi)[int(a*SR):None if d is None else int((a+d)*SR)].copy(); k=min(len(x)//4,int(.03*SR)); x[-k:]*=np.linspace(1,0,k); x[:96]*=np.linspace(0,1,96); return x/np.abs(x).max()
W=json.load(open('audio/words_corte.json')); 
def Tw(w,n=1,a=0.): return [q['s'] for q in W if q['w']==w and q['s']>=a][n-1]
def F(n,d,t,g,i=.3,o=.4,a=0.,lo=60,hi=12000):   # trecho longo com entrada e saída suaves
    x=E(n,a,d,lo,hi); q=t_(d)[:len(x)]; x=x[:len(q)]; P(t,x*np.minimum(1,np.minimum(q/i,(d-q)/o).clip(0)),g)
# 1 almoço: restaurante, o cheque desliza e o dono pega
F('talheres',4.0,0.,.13,.05,.5); P(Tw('pagou')-.05,E('chequepuxa',.05),.26); P(Tw('não'),E('nota',.12,.4),.14); P(Tw('centavo.')+.1,sino(1900,.6),.06)
# 2 gato: caneta enquanto a mão desenha
F('caneta',3.0,Tw('assinava')-.2,.30,.05,.25); P(Tw('gato.')+.35,sino(2300,.6),.07)
# 3 padaria
P(8.9,E('sininho',.12),.10); P(Tw('piscou:'),tone(1400,.12,.002,30,(1,.3)),.06)
# 4 três molduras penduradas, câmera viaja
P(Tw('emoldurou.')+.05,E('moldurapend'),.30); P(17.9,whoosh(.7),.09); P(Tw('também.'),E('moldurapend'),.28); P(19.6,whoosh(.8),.10); P(Tw('pendurou'),E('moldurapend'),.28)
# 5 luxo
P(Tw('novo.'),E('registradora',0,.8),.10); P(23.3,E('buzina1',0,.55),.13)
# 6 parede: um toque por fileira que aparece, até os 47
P(25.0,whoosh(1.6),.13)
for i in range(10): P(25.6+i*.17,tone(330*2**(i*2/12),.25,.002,12,(1,.4,.2)),.045)
# 7 tempestade
P(28.70,E('trovao',0,3.6,35),.34); F('chuva',10.,28.70,.075,.1,.6); F('chuva',10.,38.1,.065,.6,.6); F('chuva',2.4,47.0,.06,.6,.9,2.)
P(Tw('levou')-.45,E('telhado',0),.36); P(32.43-.62,E('moldurapend'),.16); P(32.43-.02,E('vidro'),.34); F('corrida',2.0,32.8,.17,.05,.5)
# 8 os outros veem e correm; grua; ele chega de carro
P(35.25,E('chequepuxa',.05),.18); F('corrida',1.7,34.95,.14,.05,.5); P(36.95,E('chequepuxa',.05),.18); F('corrida',1.8,36.65,.14,.05,.5)
P(37.6,whoosh(1.6),.12); F('multidao',7.,37.9,.12,.8,.8); F('multidao',4.6,44.0,.10,.6,.6,1.); P(40.2,E('carro',0,2.4,60,7000),.24)
P(Tw('conta.'),batida(70,.4),.24)
# 9 virada
P(43.39,sino(330,1.5),.10); P(45.4,whoosh(1.0),.11); P(Tw('dia.'),sino(247,1.2),.10); P(Tw('dia.'),batida(75,.35),.18)
# 10 queda
P(48.8,E('partida',0),.26)
# 11 padaria: passos, talão
P(50.35,E('sininho',.12),.12)
for i,x in enumerate((.35,.85,1.40)): P(50.45+i*.36,E('passos',x,.25),.15)
P(Tw('puxou')-.05,E('talao'),.30)
# 12 silêncio de verdade: só o relógio... e o fecho
P(Tw('sorriu:'),sino(1900,.7),.06); P(Tw('gato."')+.42,tone(660,.35,.002,9,(1,.4,.2)),.07); P(Tw('gato."')+.50,tone(880,.35,.002,9,(1,.4,.2)),.07)
# cama: baixo + acordes dedilhados, para no "Silêncio"
BPM=112; b=60/BPM; CH=[(45,52,57,60),(41,48,53,57),(43,50,55,59),(40,47,52,56)]; hz=lambda m:440*2**((m-69)/12); i=0; q=0.
while q<54.55:
    c=CH[(i//8)%4]; grave=28.6<q<43.3 or q>48.7
    if i%4==0: put(bed,q,tone(hz(c[0]-12 if c[0]>43 else c[0]),.55,.006,5,(1,.5,.25)),.55)
    if i%2==1: put(bed,q,sum(tone(hz(n+(0 if grave else 12)),.22,.004,16,(1,.3)) for n in c[1:]),.16)
    if i%4==2: put(bed,q,nz(.06,3000,9000)*env(.06,.001,60),.12)
    i+=1; q=i*b/2
bed[int(54.55*SR):int(54.75*SR)]*=np.linspace(1,0,int(54.75*SR)-int(54.55*SR)); bed[int(54.75*SR):]=0
put(bed,58.62,tone(hz(45),.45,.004,6),.5)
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
for t in np.arange(0,59,1.):
    a=slice(int(t*SR),int((t+1)*SR)); v=voz[a]; q=fx[a]*.75
    if np.sqrt((v**2).mean())>.01 and np.sqrt((q**2).mean())>.45*np.sqrt((v**2).mean()): print('efeito alto sob a voz em %d s: %.1f dB'%(t,db(np.sqrt((q**2).mean()/(v**2).mean()))))
