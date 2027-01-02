"""Encurta pausas longas. Só remove silêncio: não muda texto nem a velocidade da fala."""
import json,re,subprocess,numpy as np,wave
SR=44100; W=json.load(open('audio/words.json'))
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','audio/voice.mp3','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32)
log=subprocess.run(['ffmpeg','-hide_banner','-i','audio/voice.mp3','-af','silencedetect=n=-38dB:d=0.2','-f','null','-'],capture_output=True,text=True).stderr
ini=[float(v) for v in re.findall(r'silence_start: ([\d.]+)',log)]; fim=[float(v) for v in re.findall(r'silence_end: ([\d.]+)',log)]; S=list(zip(ini,fim))
perto=lambda t:min(S,key=lambda s:abs((s[0]+s[1])/2-t))
P,DR=.38,.55                                   # pausa comum e pausa dramática (antes de "Ele entregou", de "Sabe" e de "Volta")
DRAM=[i for i,w in enumerate(W) if w['w'] in ('Sabe,','Volta') or (w['w']=='Ele' and W[i+1]['w'].startswith('entregou'))]
dram=[perto(W[k]['s']-.1) for k in DRAM]
cut=[]
for s in S:
    m=DR if s in dram else P
    if s[1]>=len(x)/SR-.1: cut.append((s[0]+.3,len(x)/SR)); continue
    if s[1]-s[0]>m: cut.append((s[0]+m/2,s[1]-m/2))
cut.sort(); out=[];p=0;f=int(.006*SR);r=np.linspace(0,1,f)
for c,d in cut+[(len(x)/SR,None)]:
    g=x[int(p*SR):int(c*SR)].copy()
    if len(g)>2*f: g[:f]*=r; g[-f:]*=r[::-1]
    out.append(g); p=d
y=np.concatenate(out); mv=lambda t:t-sum(max(0,min(t,d)-c) for c,d in cut)
N=[dict(w=w['w'],s=round(mv(w['s']),3),e=round(mv(w['e']),3)) for w in W]
json.dump(N,open('audio/words_corte.json','w'),ensure_ascii=False,indent=0)
w=wave.open('audio/voice_corte.wav','wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes());w.close()
print('%.2f s, %d palavras'%(len(y)/SR,len(N)),'ordem ok',all(q['e']>=q['s'] and n['s']>=q['s'] for q,n in zip(N,N[1:])))
