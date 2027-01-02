"""Distribui a narração nos 30 s: só muda o tamanho das pausas. Texto e velocidade da fala intactos. Gera voice_corte.wav, words_corte.json e timeline.ts"""
import json,subprocess,wave,numpy as np
SR=44100; W=json.load(open('audio/words.json')); N=30*SR
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','audio/voice.mp3','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout,'f4')
# (índice da primeira palavra do trecho, início no vídeo)
i=lambda w,n=1:[k for k,q in enumerate(W) if q['w']==w][n-1]
S=[(0,.25),(i('Ele'),2.05),(i('Sem'),4.6),(i('sem'),5.98),(i('sem',2),7.6),(i('Eu'),9.5),(i('e'),12.15),(i('personagem,'),13.5),(i('cenário,'),14.65),(i('câmera,'),15.6),(i('legenda.'),16.45),(i('É'),17.75),(i('Quer'),21.75),(i('O'),23.75),(i('Baixa,'),25.1),(i('joga'),25.88),(i('e',2),26.9)]
y=np.zeros(N); M=[]
for k,(a,t) in enumerate(S):
    b=S[k+1][0] if k+1<len(S) else len(W); s0=W[a]['s']; ini=max(0,(W[a-1]['e']+s0)/2 if a else 0); fim=(W[b-1]['e']+W[b]['s'])/2 if b<len(W) else len(x)/SR
    g=x[int(ini*SR):int(fim*SR)].copy(); f=int(.012*SR); g[:f]*=np.linspace(0,1,f); g[-f:]*=np.linspace(1,0,f); q=int((t-(s0-ini))*SR); assert q>=0
    y[q:q+len(g)]+=g[:N-q]
    M+=[dict(w=w['w'],s=round(w['s']-s0+t,3),e=round(w['e']-s0+t,3)) for w in W[a:b]]
assert all(n['s']>=p['e']-.001 for p,n in zip(M,M[1:])); json.dump(M,open('audio/words_corte.json','w'),ensure_ascii=False,indent=0)
w=wave.open('audio/voice_corte.wav','wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes());w.close()
R=dict(gancho=0,problema=4.4,solucao=9.3,rua=17.6,abelha=18.6,baleia=19.6,armadura=20.6,cta=21.6)
# legenda: 1 a 2 palavras, sem passar de pontuação
C=[];k=0
while k<len(M):
    dois=k+1<len(M) and M[k]['w'][-1] not in '.,?:' and len(M[k]['w']+M[k+1]['w'])<=14 and not any(abs(M[k+1]['s']-r)<.3 and M[k+1]['s']>=r>M[k]['s'] for r in R.values())
    C.append([k,k+1 if dois else k]); k+=2 if dois else 1
J=json.dumps; ws=J([[q['w'],q['s'],q['e']] for q in M],ensure_ascii=False)
open('../placa-trocada/estudio/src/videos/09_promo/timeline.ts','w').write(f'''// GERADO por stories/promo-skills/tempo.py a partir da voz real. 30 s cravados; o último segundo é congelado.
export const FPS = 30;
export const OLD_TOTAL = 900;
export const WORDS: [string, number, number][] = {ws};
export const CAPS: [number, number][] = {J(C)};
export const SHOT_START: Record<string, number> = {J({a:round(b*30) for a,b in R.items()})};
export const SHOT_REAL: Record<string, number> = {J(R)};
export const WORDS_REAL = WORDS;
export const END_REAL = 30;
export const VOICE_END = 30;
export const WARP: [number, number][] = [[0, 0], [30, 30]];
export const warp = (t: number) => t;
''')
print('voz termina em %.2f s; legendas: '%M[-1]['e']+' | '.join(' '.join(q['w'] for q in M[a:b+1]) for a,b in C))
