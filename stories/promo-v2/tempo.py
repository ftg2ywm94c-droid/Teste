"""Distribui a narração em 40,5 s: só muda o tamanho das pausas. Texto e velocidade da fala intactos. Gera voice_corte.wav, words_corte.json e timeline.ts"""
import json,subprocess,wave,numpy as np
SR=44100; DUR=40.5; W=json.load(open('audio/words.json')); N=int(DUR*SR)
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','audio/voice.mp3','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout,'f4')
i=lambda w,n=1:[k for k,q in enumerate(W) if q['w']==w][n-1]
# (primeira palavra do trecho, início no vídeo)
S=[(0,.2),(i('Foi'),1.55),(i('Quer'),3.0),(i('Pausa!'),4.0),(i('Aqui,'),5.15),(i('Abre'),7.1),(i('Fecha'),8.65),(i('Vermelho?'),9.95),(i('Não...'),10.95),(i('Nada'),12.75),(i('É'),14.1),(i('Sem'),16.6),(i('sem'),17.85),(i('sem',2),19.2),(i('Eu'),20.5),(i('Quer',2),23.0),(i('Outra'),24.45),(i('Outra',2),25.45),(i('Outra',3),26.65),(i('E'),28.0),(i('Mesmo'),30.0),(i('Quer',3),32.3),(i('O'),34.3),(i('Baixa,'),35.7),(i('joga'),36.45),(i('e...'),37.5),(i('ah,'),38.4),(i('play!'),39.0)]
y=np.zeros(N); M=[]
for k,(a,t) in enumerate(S):
    b=S[k+1][0] if k+1<len(S) else len(W); s0=W[a]['s']; ini=max(0,(W[a-1]['e']+s0)/2 if a else 0); fim=(W[b-1]['e']+W[b]['s'])/2 if b<len(W) else len(x)/SR
    g=x[int(ini*SR):int(fim*SR)].copy(); f=int(.012*SR); g[:f]*=np.linspace(0,1,f); g[-f:]*=np.linspace(1,0,f); q=int((t-(s0-ini))*SR); assert q>=0
    g=g[:N-q]; y[q:q+len(g)]+=g
    M+=[dict(w=w['w'],s=round(w['s']-s0+t,3),e=round(w['e']-s0+t,3)) for w in W[a:b]]
for p,n in zip(M,M[1:]): assert n['s']>=p['e']-.001,(p,n)
json.dump(M,open('audio/words_corte.json','w'),ensure_ascii=False,indent=0)
w=wave.open('audio/voice_corte.wav','wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes());w.close()
R=dict(tempestade=0,pausa=3.9,carro=6.8,codigo=12.6,chat=20.3,troca=22.9,sol=27.9,cta=32.2,play=38.9)
C=[[k,k] for k in range(len(M))]   # legenda: uma palavra por vez
J=json.dumps; ws=J([[q['w'],q['s'],q['e']] for q in M],ensure_ascii=False); F=round(DUR*30)
import os; os.makedirs('../placa-trocada/estudio/src/videos/10_promo2',exist_ok=True)
open('../placa-trocada/estudio/src/videos/10_promo2/timeline.ts','w').write(f'''// GERADO por stories/promo-v2/tempo.py a partir da voz real. {DUR} s; o último quadro emenda no primeiro.
export const FPS = 30;
export const OLD_TOTAL = {F};
export const WORDS: [string, number, number][] = {ws};
export const CAPS: [number, number][] = {J(C)};
export const SHOT_START: Record<string, number> = {J({a:round(b*30) for a,b in R.items()})};
export const SHOT_REAL: Record<string, number> = {J(R)};
export const WORDS_REAL = WORDS;
export const END_REAL = {DUR};
export const VOICE_END = {DUR};
export const WARP: [number, number][] = [[0, 0], [{DUR}, {DUR}]];
export const warp = (t: number) => t;
''')
print('voz termina em %.2f s de %.1f'%(M[-1]['e'],DUR)); print(' '.join('%s %.2f'%(q['w'],q['s']) for q in M))
