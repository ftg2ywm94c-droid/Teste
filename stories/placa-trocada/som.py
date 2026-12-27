"""Efeitos sintetizados + cama musical + voz -> mix a -14 LUFS. python3 som.py"""
import numpy as np, subprocess, wave, json
SR=48000; T=1940/30; N=int(T*SR); R=np.random.default_rng(4)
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
# 1 noite: grilos, passos, placa encaixando
g=t_(4.3); P(0,np.sin(2*np.pi*4300*g)*(np.sin(2*np.pi*18*g)>0)*(np.sin(2*np.pi*.9*g)>.2)*.5,.03)
for i in range(5): P(1.35+i*.21,batida(110,.09),.10)
P(2.95,batida(900,.2),.16); P(2.95,sino(1500,.5),.10); P(3.05,batida(700,.12),.10)
# 2 risada geral, 3 plim da piscada
for i,f in enumerate([170,230,280,200,330]): P(5.35+i*.09,risada(f,1.5 if i else 1.9),.055)
P(9.95,whoosh(.35),.10); P(13.2,sino(1900,.7),.09)
# 4 motor + radares
P(13.8,whoosh(.55),.22); d=6.35; t=t_(d); fr=78+16*np.sin(2*np.pi*.35*t)+10*t/d; ph=2*np.pi*np.cumsum(fr)/SR; m=bp(sum(np.sin(ph*k)/k for k in range(1,14)),60,1400)*(1+.25*np.sin(ph/2)); P(14.0,m/np.abs(m).max()*np.minimum(1,np.minimum(t/.3,(d-t)/.3)),.09)
for r in (-14.,.9,15.4):
    q=14.045+(r+45.6)/11; P(q,nz(.09,2500,9000)*env(.09,.001,50),.24); P(q+.03,tone(2600,.35,.002,9,(1,.2)),.05); P(q-.12,whoosh(.4),.12)
# 5 caixas de correio
P(20.2,whoosh(.5),.2); P(20.75,batida(520,.15),.13)
for i in range(11): P(23.45+i*.17+.35,papel(),.13)
# 6 batida na porta, porta, pilha
for i in range(3): P(26.70+i*.23,batida(125,.2),.36)
rg=t_(.55); P(27.4,bp(np.sign(np.sin(2*np.pi*np.cumsum(np.linspace(90,150,len(rg)))/SR)),300,1500)*np.sin(np.pi*rg/.55),.035)
P(28.05,papel(.2),.16)
# 7 portão de enrolar, 8 virada
for i in range(14): P(32.8+i*.066,batida(260+i*8,.09),.09)
P(36.3,whoosh(.6),.16); P(36.94,sino(330,1.4),.13); P(36.94,batida(70,.35),.30); P(38.9,whoosh(.8),.2); P(39.7,sino(247,1.2),.10)
# 9 televisor
P(40.46,nz(.25,900,5000)*env(.25,.004,14),.10); h=t_(6.2); P(40.5,np.sin(2*np.pi*120*h)+.4*np.sin(2*np.pi*240*h),.012)
for x in (44.10,): P(x,sino(2200,.4),.08)
P(46.04,sino(1175,.8),.08)
# 10 assinatura
for i in range(9): P(50.76+i*.125,nz(.12,1800,6000)*np.sin(np.pi*t_(.12)/.12),.075)
P(51.9,batida(85,.35),.30)
# 11 chuva de multas
for i in range(47): P(52.47+i/46*1.84+.33,papel(.1+.05*R.random()),.05+.05*R.random())
P(54.9,batida(80,.3),.22)
# 12 balcão: nota a nota, caixa registradora, silêncio
for p in (58.0,58.45,59.02,59.51,60.02): P(p+.22,papel(.14),.17); P(p+.45,sino(1320,.4),.05)
P(62.05,sino(660,1.0),.05)
# cama: baixo + acordes dedilhados, para no "Silêncio"
BPM=112; b=60/BPM; CH=[(45,52,57,60),(41,48,53,57),(43,50,55,59),(40,47,52,56)]; hz=lambda m:440*2**((m-69)/12); i=0; q=0.
while q<60.55:
    c=CH[(i//8)%4]; grave=26.<q<40.4 or q>46.7
    if i%4==0: put(bed,q,tone(hz(c[0]-12 if c[0]>43 else c[0]),.55,.006,5,(1,.5,.25)),.55)
    if i%2==1: put(bed,q,sum(tone(hz(n+(0 if grave else 12)),.22,.004,16,(1,.3)) for n in c[1:]),.16)
    if i%4==2: put(bed,q,nz(.06,3000,9000)*env(.06,.001,60),.12)
    i+=1; q=i*b/2
bed[int(60.55*SR):int(60.75*SR)]*=np.linspace(1,0,int(60.75*SR)-int(60.55*SR)); bed[int(60.75*SR):]=0
put(bed,64.2,tone(hz(45),.45,.004,6),.5)
rms=lambda x:np.sqrt((x[np.abs(x)>1e-4]**2).mean()+1e-12); db=lambda x:20*np.log10(x)
bed*=rms(voz)/rms(bed)*10**(-17/20)
amb=nz(T,80,500)*.004                                      # chão de sala contínuo: nunca zero digital
mix=voz+fx*.75+bed+amb; f=np.linspace(1,0,int(.12*SR)); mix[-len(f):]*=f
wav=lambda p,x:(lambda w:(w.setnchannels(1),w.setsampwidth(2),w.setframerate(SR),w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes()),w.close()))(wave.open(p,'wb'))
wav('audio/mix_bruto.wav',mix*.7/np.abs(mix).max()*1.2)
A='loudnorm=I=-14:TP=-1.5:LRA=11'; j=subprocess.run(['ffmpeg','-hide_banner','-i','audio/mix_bruto.wav','-af',A+':print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(j[j.rindex('{'):])
subprocess.run(['ffmpeg','-v','error','-y','-i','audio/mix_bruto.wav','-af',f"{A}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}",'-ar',str(SR),'-ac','2','audio/mix_v1.wav'],check=True)
subprocess.run('ffmpeg -v error -y -i audio/mix_v1.wav -af volume=1.1dB audio/m2.wav && mv audio/m2.wav audio/mix_v1.wav && rm audio/mix_bruto.wav',shell=True,check=True)
print('cama vs voz %.1f dB | efeitos vs voz %.1f dB'%(db(rms(bed)/rms(voz)),db(rms(fx*.75)/rms(voz))))
