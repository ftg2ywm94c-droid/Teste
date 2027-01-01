"""Efeitos sintetizados + cama musical + voz -> mix a -14 LUFS. python3 som.py"""
import numpy as np, subprocess, wave, json, os
SR=48000; T=1909/30; N=int(T*SR); R=np.random.default_rng(4)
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
    if n not in CX: x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',next(p for p in (f'audio/efeitos/{n}.mp3',f'../estacionamento-vinte-anos/audio/efeitos/{n}.mp3',f'../cheque-do-gato/audio/efeitos/{n}.mp3',f'../casa-doze-anos/audio/efeitos/{n}.mp3',f'../placa-trocada/audio/efeitos/{n}.mp3') if os.path.exists(p)),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype(float); CX[n]=x
    x=bp(CX[n],lo,hi)[int(a*SR):None if d is None else int((a+d)*SR)].copy(); k=min(len(x)//4,int(.03*SR)); x[-k:]*=np.linspace(1,0,k); x[:96]*=np.linspace(0,1,96); return x/np.abs(x).max()
W=json.load(open('audio/words_corte.json')); 
def Tw(w,n=1,a=0.): return [q['s'] for q in W if q['w']==w and q['s']>=a][n-1]
def F(n,d,t,g,i=.3,o=.4,a=0.,lo=60,hi=12000):   # trecho longo com entrada e saída suaves
    x=E(n,a,d,lo,hi); q=t_(d)[:len(x)]; x=x[:len(q)]; P(t,x*np.minimum(1,np.minimum(q/i,(d-q)/o).clip(0)),g)
# ambientes
F('escritorio',3.5,0,.05,.3,.5); F('chuvadentro',9.,3.6,.10,.3,.5); F('chuvadentro',1.6,12.1,.08,.4,.6)
for q0,d in ((13.3,9.),(21.7,9.),(30.1,2.3)): F('escritorio',d,q0,.05,.6,.6)
# 1 carimbo na mesa
for q0 in (.55,1.75,2.85): P(q0,E('carimbo'),.20)
# 2 entra, pasta, senta
P(Tw('entrou')-.15,E('porta'),.20); P(Tw('pasta')+.35,E('pasta'),.34); P(Tw('atrasado!"')+.55,tone(82,.45,.01,6),.13); P(Tw('sentou.')-.35,E('cadeiramadeira'),.18)
# 3 mesa, crachá, bolo
P(Tw('mesa.')-.38,whoosh(.35),.07); P(Tw('mesa.'),E('mesacai',.40),.36); P(Tw('crachá.')-.28,whoosh(.25),.06); P(Tw('crachá.')+.05,E('cracha',.32),.24); P(Tw('aniversário.')+.15,E('velas'),.15)
# 4 carrinho do café
F('carrinho',2.4,20.5,.13,.25,.6); P(Tw('fazer."')+.1,sino(1900,.6),.06)
# 5 montagem: conserta, acha, acalma
P(Tw('Consertava')-.05,E('conserta'),.18); P(Tw('achava')+.12,E('papel',.18),.26); P(Tw('perdido,')+.1,sino(1700,.5),.06); P(Tw('acalmava')-.1,E('resmunga'),.14); P(Tw('furioso.')+.25,sino(1900,.6),.06)
# 6 arquivo: a gaveta abre no "gaveta", todas no "arquivo"; silêncio no "Nada"
F('relogio',3.5,32.1,.06,.3,.6); P(Tw('gaveta.')-.25,E('gaveta'),.30); P(Tw('Nada.')+.25,tone(78,.5,.01,6),.14); P(Tw('arquivo')-.1,E('gavetas',.25),.26); P(Tw('Nada.',2)+.25,tone(70,.7,.01,5),.18)
F('relogio',3.,41.9,.08,.3,.5)
# 7 chave e virada
P(Tw('tirou')+.3,E('chavevelha',.27),.26); P(Tw('aluguel."')+.35,sino(247,1.2),.10); P(Tw('dele.')+.05,batida(75,.35),.20); P(Tw('dele.')+.05,sino(330,1.4),.08)
F('chuvafora',4.5,47.3,.14,.3,.6)
# 8 casa vazia: só o relógio
F('relogio',2.9,51.75,.16,.2,.4)
# 9 ali, e o rapaz
F('escritorio',3.,54.5,.06,.4,.5); P(Tw('disse')+.1,E('carimbo'),.16)
F('chuvadentro',6.3,57.3,.11,.3,.3); P(Tw('entrou',2)-.2,E('porta'),.20); P(Tw('pasta',2)+.3,E('pasta'),.34)
# cama: para no "Nada", na pergunta, na casa vazia
BPM=104; b=60/BPM; CH=[(48,52,55,60),(45,52,57,60),(41,48,53,57),(43,50,55,59)]; hz=lambda m:440*2**((m-69)/12); i=0; q=0.
mudo=lambda q:10.5<q<13.3 or 38.4<q<39.2 or 40.8<q<47.9 or 51.6<q<54.4
while q<63.0:
    c=CH[(i//8)%4]; fim=q>=54.4
    if not mudo(q):
        if i%4==0: put(bed,q,tone(hz(c[0]-12 if c[0]>43 else c[0]),.55,.006,5,(1,.5,.25)),.55)
        if i%2==1: put(bed,q,sum(tone(hz(n+12),.22,.004,16,(1,.3)) for n in c[1:]),.16)
        if i%4==2 and not fim: put(bed,q,nz(.06,3000,9000)*env(.06,.001,60),.12)
    i+=1; q=i*b/2
put(bed,63.2,tone(hz(48),.4,.004,6),.5)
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
for t in np.arange(0,63,1.):
    a=slice(int(t*SR),int((t+1)*SR)); v=voz[a]; q=fx[a]*.75
    if np.sqrt((v**2).mean())>.01 and np.sqrt((q**2).mean())>.45*np.sqrt((v**2).mean()): print('efeito alto sob a voz em %d s: %.1f dB'%(t,db(np.sqrt((q**2).mean()/(v**2).mean()))))
