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
# efeitos gravados do ElevenLabs (audio/efeitos), pico = 1; at = instante do ataque dentro do arquivo
CX={}
def E(n,a=0.,d=None,lo=60,hi=12000):
    if n not in CX: x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/efeitos/{n}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype(float); CX[n]=x
    x=bp(CX[n],lo,hi)[int(a*SR):None if d is None else int((a+d)*SR)].copy(); k=min(len(x)//4,int(.03*SR)); x[-k:]*=np.linspace(1,0,k); x[:96]*=np.linspace(0,1,96); return x/np.abs(x).max()
# 1 noite: grilos, passos, placa encaixando
gr=E('grilos',0,4.3,1500); P(0,gr*np.minimum(1,(4.3-t_(4.3))/.4)[:len(gr)],.035)
for i in range(5): P(1.35+i*.21-.02,E('passos',(.08,.69,1.30)[i%3],.28),.13)
P(2.95-.04,E('placa',.10),.34)
# 2 risada geral, 3 plim da piscada
# risadas do ElevenLabs (audio/risadas): grupo na frente, vozes soltas por cima; abaixam quando a padeira fala (6,58 s)
def arq(n,ini=0.):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/risadas/{n}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4')[int(ini*SR):].astype(float); a=np.abs(x)>.05*np.abs(x).max(); x=bp(x,110,9000); x[:240]*=np.linspace(0,1,240); x[-2400:]*=np.linspace(1,0,2400); return x/np.sqrt((x[a]**2).mean())
ris=np.zeros(N); Rv=rms_v=np.sqrt((voz[np.abs(voz)>1e-3]**2).mean())
for n,ini,q,g in (('grupo_a',.2,5.30,.62),('grupo_b',.0,5.55,.34),('menino',.0,5.72,.26),('senhora',.1,6.02,.34),('homem',.1,6.14,.30)): put(ris,q,arq(n,ini),g*Rv)
tt=np.arange(N)/SR; ris*=np.interp(tt,[0,6.22,6.30,6.50,6.62,7.9,8.6],[.34,.34,1.15,1.15,.34,.22,0])
ris=np.tanh(ris/.5)*.5
P(9.95,whoosh(.35),.10); P(13.2,sino(1900,.7),.09)
# 4 motor + radares
P(13.8,whoosh(.55),.18); d=6.35; t=t_(d); m=E('motor',.1,d,55,3200)[:len(t)]; P(14.0,m*np.minimum(1,np.minimum(t/.3,(d-t)/.3))[:len(m)],.15)
for q in (16.92,18.27,19.59):
    P(q-.03,E('flash',.01),.36); P(q+.03,tone(2600,.35,.002,9,(1,.2)),.03); P(q-.12,whoosh(.4),.09)
# 5 caixas de correio
P(20.2,whoosh(.5),.16); P(20.75-.34,E('caixa',.15),.26)
for i in range(11): P(23.45+i*.17+.35-.02,E('envelopes',(.36,.48,.71)[i%3],.2),.21+.08*R.random())
# 6 batida na porta, porta, pilha
for i in range(3): P(26.643+.115+i*.23-.01,E('batida',(.96,1.21,1.46)[i],.21,60,7000),(.52,.46,.50)[i])
P(27.36-.02,E('porta',.02,1.0),.22)
P(28.05-.03,E('maco',.22,.45),.2)
# 7 portão de enrolar, 8 virada
P(33.06,E('portao',.2,1.25),.26)
P(36.3,whoosh(.6),.16); P(36.94,sino(330,1.4),.13); P(36.94,batida(70,.35),.30); P(38.9,whoosh(.8),.2); P(39.7,sino(247,1.2),.10)
# 9 televisor
P(40.46-.03,E('tv',.02,1.4),.40); h=t_(6.2); P(40.5,np.sin(2*np.pi*120*h)+.4*np.sin(2*np.pi*240*h),.012)
for x in (44.10,): P(x,sino(2200,.4),.08)
P(46.04,sino(1175,.8),.08)
# 10 assinatura
P(50.76,E('caneta',.05,1.15,700),.22)
P(51.9,batida(85,.35),.22); P(51.9-.03,E('maco',.22,.45),.16)
# 11 chuva de multas
P(52.80,E('papeis',1.05,.95),.50); P(53.55,E('papeis',1.05,.95),.46)
for i in range(47): P(52.47+i/46*1.84+.33,E('envelopes',(.36,.48,.71)[i%3],.18),.03+.05*R.random())
P(54.9-.03,E('maco',.22,.5),.28); P(54.9,batida(80,.3),.12)
# 12 balcão: nota a nota, caixa registradora, silêncio
for p in (58.0,58.45,59.02,59.51,60.02): P(p+.22-.03,E('nota',.12,.3),.24); P(p+.45,E('registradora',0,.7 if p<60 else 1.1),.11 if p<60 else .15)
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
mix=voz+fx*.75+ris+bed+amb; f=np.linspace(1,0,int(.12*SR)); mix[-len(f):]*=f
wav=lambda p,x:(lambda w:(w.setnchannels(1),w.setsampwidth(2),w.setframerate(SR),w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes()),w.close()))(wave.open(p,'wb'))
wav('audio/mix_bruto.wav',mix*.7/np.abs(mix).max()*1.2)
A='loudnorm=I=-14:TP=-1.5:LRA=11'; j=subprocess.run(['ffmpeg','-hide_banner','-i','audio/mix_bruto.wav','-af',A+':print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(j[j.rindex('{'):])
subprocess.run(['ffmpeg','-v','error','-y','-i','audio/mix_bruto.wav','-af',f"{A}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}",'-ar',str(SR),'-ac','2','audio/mix_v3.wav'],check=True)
subprocess.run('ffmpeg -v error -y -i audio/mix_v3.wav -af volume=1.1dB audio/m2.wav && mv audio/m2.wav audio/mix_v3.wav && rm audio/mix_bruto.wav',shell=True,check=True)
print('cama vs voz %.1f dB | efeitos vs voz %.1f dB'%(db(rms(bed)/rms(voz)),db(rms(fx*.75)/rms(voz))))
j=lambda x,a,b:db(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean()))
print('risadas vs voz: sob a fala %.1f dB | no respiro (6,30-6,55) %.1f dB da voz média | sob a padeira %.1f dB'%(j(ris,5.62,6.22)-j(voz,5.62,6.22),j(ris,6.3,6.55)-db(Rv),j(ris,6.7,8.0)-j(voz,6.7,8.0)))
