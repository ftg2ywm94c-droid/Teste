"""Som do promo: voz na frente, sem música. TODO efeito vem do ElevenLabs. Nível medido: 6 a 10 dB abaixo da voz, 10 dB quando a voz fala. python3 som.py"""
import numpy as np, subprocess, wave, json
SR=48000; T=30.; N=int(T*SR); H=.05
ler=lambda p:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout,'f4').astype(float)
v=ler('audio/voice_corte.wav'); voz=np.zeros(N); voz[:min(N,len(v))]=v[:N]; fx=np.zeros(N); REL=[]
W=json.load(open('audio/words_corte.json')); t_=lambda w,n=1:[q['s'] for q in W if q['w']==w][n-1]
db=lambda x:20*np.log10(max(x,1e-9)); RV=np.sqrt((voz[np.abs(voz)>.01]**2).mean())
jan=lambda x,w=.1:np.sqrt(np.convolve(x**2,np.ones(int(w*SR))/int(w*SR),'same'))   # RMS em janela de 100 ms
env=jan(voz,.12); fala=np.clip(env/(.2*RV),0,1); fala=np.convolve(fala,np.ones(int(.08*SR))/int(.08*SR),'same')   # 1 = voz falando
ALVO=-6.5-3.*fala   # ducking: -6,5 dB na pausa, -9,5 dB sob a voz
def bp(x,lo,hi):
    F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(F/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4),len(x))
def E(nome,t,oque,d=None,lo=90,hi=11000,ataque=False,fim=.08):
    x=bp(ler(f'audio/efeitos/{nome}.mp3'),lo,hi); k=int(np.argmax(np.abs(x)>.35*np.abs(x).max())) if ataque else 0; j=max(0,k-int(H*SR)); x=x[j:]; i=int((t-(k-j)/SR)*SR)
    if i<0: x=x[-i:]; i=0
    if d: x=x[:int(d*SR)].copy()
    x=x[:N-i].copy(); r=min(len(x)//3,int(fim*SR)); x[-r:]*=np.linspace(1,0,r); x[:96]*=np.linspace(0,1,96)
    x/=jan(x).max(); y=x*RV*10**(ALVO[i:i+len(x)]/20); m=db(jan(y).max()/RV); fx[i:i+len(x)]+=y; REL.append((t,nome,oque,m,fala[i+int(np.argmax(jan(y)))]>.5))
def fundo(nome,t0,t1,nivel,lo=150):
    x=bp(ler(f'audio/efeitos/{nome}.mp3'),lo,9000); r=int(.5*SR); f=x.copy(); f[:r]*=np.linspace(0,1,r)**.5; f[-r:]*=np.linspace(1,0,r)**.5; y=np.zeros(int((t1-t0)*SR)); k=0
    while k<len(y): m=min(len(f),len(y)-k); y[k:k+m]+=f[:m]; k+=len(f)-r
    u=np.arange(len(y))/SR; y*=np.clip(np.minimum(u/.08,(t1-t0-u)/.08),0,1); y*=RV*10**(nivel/20)/np.sqrt((y**2).mean()); i=int(t0*SR); fx[i:i+len(y)]+=y; REL.append((t0,nome,f'ar da janela até {t1:.1f} s'.replace('.',','),db(np.sqrt((y**2).mean())/RV),True))
G,DS=t_('gamer,'),t_('desenhar,'); JO,SK,CL=t_('joguei'),t_('skills'),t_('Claude,'); PE,CE,CA,LE=t_('personagem,'),t_('cenário,'),t_('câmera,'),t_('legenda.'); LI=t_('link')
fundo('ruasol',0,17.6,-32,300); fundo('ruasol',21.6,29.95,-32,300)   # v2 (Bruno): sem borbulho de aquário; só o ar da janela, bem baixo
E('surpresa',.12,'cara de surpresa'); E('carimbo',t_('feito')+.1,'"FEITO PELO" na tela',ataque=True); E('carimbo',t_('feito')+.42,'"CELULAR" na tela',ataque=True)
E('pcdesliga',G+.12,'PC apaga',d=.5); E('fumaca',G+.55,'fumaça do PC',ataque=True); E('fumaca',DS+.6,'fumaça da prancheta',ataque=True)
E('digita',9.3,'janela de chat abre',d=.7); E('arremesso',SK+.1,'caixa SKILLS no ar'); E('engole',CL,'janela engole a caixa',ataque=True)
E('voapouso',PE-.25,'personagem sai e pousa'); E('casas',CE+.35,'casas pousam',ataque=True); E('casas',CE+.75,'árvore pousa',ataque=True); E('camera',CA+.3,'câmera de cinema roda',ataque=True,d=.9); E('placa',LE+.35,'placa "legenda" pousa',ataque=True); E('tada',LE+.45,'comemoração',d=17.6-LE-.45)
E('ruanoite',17.6,'rua escura',d=1); E('abelha',18.6,'abelha gigante',d=1); E('baleia',19.6,'baleia salta',d=1); E('armadura',20.6,'armadura vira a cabeça',d=1)
E('carimbo',21.72,'"QUER APRENDER"',ataque=True); E('carimbo',22.07,'"A FAZER VÍDEOS"',ataque=True); E('carimbo',22.52,'"ASSIM?"',ataque=True); E('risco',LI-.1,'seta desenhada'); E('carimbo',LI+.05,'"O LINK TÁ NA BIO"',ataque=True); E('sino',29.02,'fecho no quadro congelado',ataque=True,d=.9,fim=.3)
m=voz+fx; m=m*.7/np.abs(m).max(); w=wave.open('audio/b.wav','wb'); w.setparams((1,2,SR,0,'NONE','')); w.writeframes((m*32767).astype('<i2').tobytes()); w.close()
# ganho único + limitador: a relação voz/efeito medida acima não muda
def lufs(p,af='anull'):
    s=subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af',af+',ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; s=s[s.rindex('Summary'):]; return float(s.split('I:')[1].split()[0]),float(s.split('Peak:')[1].split()[0])
g=-14-lufs('audio/b.wav')[0]
for _ in range(4): L=f'volume={g}dB,alimiter=limit=0.79:attack=3:release=60:level=disabled'; g+=-14-lufs('audio/b.wav',L)[0]
L=f'volume={g}dB,alimiter=limit=0.79:attack=3:release=60:level=disabled'; subprocess.run(['ffmpeg','-v','error','-y','-i','audio/b.wav','-af',L,'-ar',str(SR),'-ac','2','audio/mix_v1.wav'],check=True); i,p=lufs('audio/mix_v1.wav')
import os; os.remove('audio/b.wav')
c=lambda x:('%.2f'%x).replace('.',','); o=['# Relatório de som do promo','',f'Mix: {c(i)} LUFS, pico {c(p)} dBFS. Sem música. Voz em 1,0x. Todos os efeitos do ElevenLabs.','Nível = trecho mais forte do efeito (janela de 100 ms) comparado com a voz. Ducking: cerca de -6,5 dB na pausa, cerca de -9,5 dB sob a voz.','','| Segundo | Efeito | O que é | Nível (dB) | Sob a voz |','|---|---|---|---|---|']
REL.sort(); o+=[f"| {c(a)} | {b} | {q} | {('%.1f'%m).replace('.',',')} | {'sim' if s else 'não'} |" for a,b,q,m,s in REL]; open('relatorio-som.md','w').write('\n'.join(o)+'\n'); print('\n'.join(o))
fora=[r for r in REL if 'fundo' not in r[2] and not -10.05<=r[3]<=-5.95]; print('fora de 6-10 dB:',fora)
