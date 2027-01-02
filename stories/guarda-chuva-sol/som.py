"""TODO efeito sonoro vem do ElevenLabs (regra do Bruno, 02/01/2027): audio/efeitos + cama musical + voz -> mix a -14 LUFS. python3 som.py"""
import numpy as np, subprocess, wave, json, os
SR=48000; T=1697/30; N=int(T*SR); R=np.random.default_rng(4)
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
P=lambda t,x,g:put(fx,t,x,g)
# efeitos gravados do ElevenLabs (audio/efeitos), pico = 1; at = instante do ataque dentro do arquivo
CX={}
def E(n,a=0.,d=None,lo=60,hi=12000):
    if n not in CX: x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',next(p for p in (f'audio/efeitos/{n}.mp3',f'../quinze-anos/audio/efeitos/{n}.mp3',f'../estacionamento-vinte-anos/audio/efeitos/{n}.mp3',f'../cheque-do-gato/audio/efeitos/{n}.mp3',f'../casa-doze-anos/audio/efeitos/{n}.mp3',f'../placa-trocada/audio/efeitos/{n}.mp3') if os.path.exists(p)),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype(float); CX[n]=x
    x=bp(CX[n],lo,hi)[int(a*SR):None if d is None else int((a+d)*SR)].copy(); k=min(len(x)//4,int(.03*SR)); x[-k:]*=np.linspace(1,0,k); x[:96]*=np.linspace(0,1,96); return x/np.abs(x).max()
W=json.load(open('audio/words_corte.json')); 
def Tw(w,n=1,a=0.): return [q['s'] for q in W if q['w']==w and q['s']>=a][n-1]
def F(n,d,t,g,i=.3,o=.4,a=0.,lo=60,hi=12000):   # trecho longo com entrada e saída suaves
    x=E(n,a,d,lo,hi); q=t_(d)[:len(x)]; x=x[:len(q)]; P(t,x*np.minimum(1,np.minimum(q/i,(d-q)/o).clip(0)),g)
def A(n,t,g,lo=60,hi=12000,d=None):   # o ataque do efeito cai exatamente em t
    x=E(n,0,d,lo,hi); k=int(np.argmax(np.abs(x)>.35)); j=max(0,k-int(.05*SR)); P(t-(k-j)/SR,x[j:],g)
def laco(n,t0,t1,g,i=.4,o=.5,lo=60,hi=12000):   # fundo contínuo: emenda cruzada de 0,5 s
    L=len(E(n))/SR; q=t0; y=np.zeros(int((t1-t0)*SR)+SR); x=E(n,0,None,lo,hi); r=int(.5*SR); f=x.copy(); f[:r]*=np.linspace(0,1,r)**.5; f[-r:]*=np.linspace(1,0,r)**.5; k=0
    while k<len(y): m=min(len(f),len(y)-k); y[k:k+m]+=f[:m]; k+=len(f)-r
    y=y[:int((t1-t0)*SR)]; u=np.arange(len(y))/SR; P(t0,y*np.clip(np.minimum(u/i,(t1-t0-u)/o),0,1),g)
# fundos: sol e chuva acompanham a imagem, sem buraco
laco('ruasol',0,2.95,.16,.05,.5,300); laco('chuvaforte',2.5,4.95,.10,.4,.15); laco('ruasol',4.8,13.3,.16,.15,.7,300); laco('chuvaforte',12.5,31.95,.10,.8,.15); laco('chuvamar',31.8,34.6,.13,.15,.15); laco('chuvaforte',34.45,43.7,.09,.15,.15); laco('ruasol',43.55,47.5,.16,.15,.3,300); laco('goteja',47.2,49.7,.02,.3,.3); laco('chuvaforte',49.55,56.56,.09,.15,.2)
# 1 chuva chega, fecha
A('trovoada',Tw('Começava')+.25,.16); A('guardafecha',Tw('chover,')+.1,.20); A('portadesce',Tw('fechava')+.05,.26)
# 2 risada, moeda, papel
A('risadas',Tw('cidade')-.1,.17); A('moedamao',Tw('moeda,')+.05,.24); A('papelmao',Tw('papelzinho')+.05,.24)
# 3 vai para o outro lado
A('varrida',11.15,.12); A('portasobe',Tw('abria')+.1,.20); A('guardaabre',Tw('chuva,')-.05,.20); A('moedas',Tw('dez.')-.05,.22)
# 4 terno, carro, dentes
A('troca',Tw('terno,')-.05,.16); A('carrochega',Tw('carro')-.2,.22); A('brilho',Tw('dentes.')+.15,.17)
# 5 provoca
A('varrida',Tw('Guarda-chuva')+.0,.11); A('jornal',Tw('vende')+.1,.18)
# 6 um dia, uma semana, um mês
for w in ('dia.','semana.','mês.'): A('agua',Tw(w)-.1,.12,d=1.1)
A('remo',28.9,.14,d=1.3)
# 7 acabou, parou
A('vazio',Tw('acabou.')+.2,.28); A('fabricapara',32.0,.18); A('golpe',Tw('parou.')+.3,.20)
# 8 abre, entrega
A('portasobe',Tw('abriu.')-.1,.22); A('golpe',Tw('nenhum.')+.3,.14); A('guardaabre',Tw('entregou.')+.12,.26)
# 9 papel aberto e a cidade toda
A('papelabre',39.15,.20); A('alegria',Tw('faltar."')+.3,.12)
# 10 carroça e porão
F('carroca',2.5,44.9,.15,.3,.4); A('porao',Tw('porão.')-.05,.20)
# 11 atravessa, pede, resposta
F('passosagua',2.2,49.75,.16,.15,.3); A('fecho',Tw('sol."')+.35,.16)
# cama: para no estoque vazio e na fábrica parada, e na resposta final
BPM=104; b=60/BPM; CH=[(48,52,55,60),(45,52,57,60),(41,48,53,57),(43,50,55,59)]; hz=lambda m:440*2**((m-69)/12); i=0; q=0.
mudo=lambda q:25.4<q<26.9 or 31.0<q<35.3 or 50.9<q<54.0
while q<55.9:
    c=CH[(i//8)%4]; fim=q>=54.2
    if not mudo(q):
        if i%4==0: put(bed,q,tone(hz(c[0]-12 if c[0]>43 else c[0]),.55,.006,5,(1,.5,.25)),.55)
        if i%2==1: put(bed,q,sum(tone(hz(n+12),.22,.004,16,(1,.3)) for n in c[1:]),.16)
        if i%4==2 and not fim: put(bed,q,nz(.06,3000,9000)*env(.06,.001,60),.12)
    i+=1; q=i*b/2
put(bed,56.05,tone(hz(48),.4,.004,6),.5)
rms=lambda x:np.sqrt((x[np.abs(x)>1e-4]**2).mean()+1e-12); db=lambda x:20*np.log10(x)
bed*=rms(voz)/rms(bed)*10**(-17/20)
# efeito abaixa 6,5 dB só enquanto há voz (subida e descida de ~60 ms)
fv=np.convolve(voz**2,np.ones(int(.12*SR))/int(.12*SR),'same')**.5; g=1-.53*np.clip(fv/(.25*rms(voz)),0,1); fx*=np.convolve(g,np.ones(int(.06*SR))/int(.06*SR),'same')
mix=voz+fx*.75+bed; f=np.linspace(1,0,int(.12*SR)); mix[-len(f):]*=f
wav=lambda p,x:(lambda w:(w.setnchannels(1),w.setsampwidth(2),w.setframerate(SR),w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes()),w.close()))(wave.open(p,'wb'))
wav('audio/mix_bruto.wav',mix*.7/np.abs(mix).max()*1.2)
A='loudnorm=I=-14:TP=-1.5:LRA=11'; j=subprocess.run(['ffmpeg','-hide_banner','-i','audio/mix_bruto.wav','-af',A+':print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(j[j.rindex('{'):])
subprocess.run(['ffmpeg','-v','error','-y','-i','audio/mix_bruto.wav','-af',f"{A}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}",'-ar',str(SR),'-ac','2','audio/mix_v1.wav'],check=True)
subprocess.run('ffmpeg -v error -y -i audio/mix_v1.wav -af volume=1.1dB audio/m2.wav && mv audio/m2.wav audio/mix_v1.wav && rm audio/mix_bruto.wav',shell=True,check=True)
print('cama vs voz %.1f dB | efeitos vs voz %.1f dB'%(db(rms(bed)/rms(voz)),db(rms(fx*.75)/rms(voz))))
for t in np.arange(0,56,1.):
    a=slice(int(t*SR),int((t+1)*SR)); v=voz[a]; q=fx[a]*.75
    if np.sqrt((v**2).mean())>.01 and np.sqrt((q**2).mean())>.45*np.sqrt((v**2).mean()): print('efeito alto sob a voz em %d s: %.1f dB'%(t,db(np.sqrt((q**2).mean()/(v**2).mean()))))
