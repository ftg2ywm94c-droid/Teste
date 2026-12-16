"""Som do vídeo 35 (Ela caiu três mil metros presa na cadeira, 64,77 s), pelas cenas de teste_xavier/src/videos/juliane/f35.ts (SHOTS35)
e pelos tempos das palavras (narracao/35_vozes/N1_palavras.json). Efeitos: assets/sfx_ia (gerar_35.py e anteriores) e assets/sfx_cc0.
Música: tensa na tempestade e na queda (lá menor, grave); esparsa e solitária na mata; esperançosa no riacho (dó maior);
silêncio na pausa de 1 s da virada; emocional depois (fá maior). Nível ~20 dB abaixo da voz. Saída: v2/ep35/out/ (ou OUT_DIR)."""
import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 48000; END = 1943 / 30; N = int(END * SR)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
S = os.path.join(ROOT, 'assets', 'sfx_cc0'); IA = os.path.join(ROOT, 'assets', 'sfx_ia'); OUT = os.environ.get('OUT_DIR', os.path.join(HERE, 'out')); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(35)
def load(path, t0=0.0, d=None):
    c = ['ffmpeg', '-v', 'error', '-ss', str(t0), '-i', path] + (['-t', str(d)] if d else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
cc0 = lambda n, *a: load(os.path.join(S, n), *a); ia = lambda n, *a: load(os.path.join(IA, n), *a)
def loop(x, d): reps = int(np.ceil(d * SR / len(x))) + 1; return np.tile(x, (reps, 1))[:int(d * SR)]
def fade(x, a=0.05, b=0.3):
    x = x.copy(); na, nb = min(len(x), int(a * SR)), min(len(x), int(b * SR)); x[:na] *= np.linspace(0, 1, na)[:, None]; x[len(x) - nb:] *= np.linspace(1, 0, nb)[:, None]; return x
sos = lambda k, f, o=2: butter(o, f, k, fs=SR, output='sos')
lp = lambda x, f: sosfilt(sos('lowpass', f), x, axis=0)
norm = lambda x, pk=1.0: x * (pk / max(np.abs(x).max(), 1e-9))
sfx = np.zeros((N, 2)); mus = np.zeros((N, 2)); EV = []
def put(x, at, g=1.0, bus=None, tag=''):
    b = sfx if bus is None else bus; i = int(at * SR)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), N - i)
    if n > 0: b[i:i + n] += x[:n] * g
    if tag: EV.append((round(at, 2), tag))
tg = np.arange(N) / SR
win = lambda a, b, fa=0.12, fb=0.12: np.clip((tg - a) / fa, 0, 1) * np.clip(1 - (tg - b) / fb, 0, 1)
def bed(x, w): global sfx; sfx += loop(norm(x), END) * w[:, None]

# ---- ambientes por lugar ----
chuva = cc0('chuva_loop.flac'); vento = ia('vento_queda.mp3')
bed(chuva, 0.20 * (win(0, 2.27, 0.02, 0.2) + win(12.6, 13.4, 0.05, 0.05) + win(17.2, 23.17, 0.1, 1.5)))
bed(vento, 0.42 * win(2.27, 5.02, 0.1, 0.08) + 0.5 * win(15.55, 23.17, 0.4, 0.6) + 0.22 * win(23.17, 28.0, 0.3, 0.2) + 0.1 * win(0, 2.27, 0.05, 0.2))
EV.append((0.0, 'ambiente: chuva + vento da tempestade; vento rugindo na queda (2,27–5,02 e 15,55–28 s), diminuindo no "Você vê"'))
bed(ia('cabine_calma.mp3'), 0.16 * win(5.82, 10.67, 0.08, 0.3))
bed(ia('cabine_turbulencia.mp3'), 0.24 * (win(10.67, 12.6, 0.3, 0.05) + win(13.4, 15.55, 0.05, 0.3)))
EV.append((5.82, 'cabine: zumbido calmo dos motores; turbulência e bagageiros chacoalhando a partir de 10,67 s'))
mata = ia('mata_dia.mp3')
bed(mata, 0.05 * win(5.02, 5.82, 0.05, 0.05) + 0.16 * win(30.6, 41.2, 0.5, 0.3) + 0.1 * win(49.25, 52.2, 0.3, 0.6) + 0.1 * win(53.42, 55.69, 0.4, 0.3))
EV.append((31.0, 'mata: insetos, pássaros longe, gotas (o silêncio de quem está sozinha)'))
bed(ia('riacho.mp3'), 0.07 * win(43.16, 49.25, 0.4, 0.2) + 0.17 * win(49.25, 55.69, 0.2, 0.25) + 0.1 * win(55.69, 61.75, 0.4, 0.4))
bed(cc0('grilos_loop.flac'), 0.2 * win(51.6, 53.6, 0.6, 0.4))
bed(ia('noite_mato.mp3'), 0.12 * win(51.8, 53.5, 0.5, 0.3))
EV.append((52.2, 'a noite: grilos e mato noturno'))
bed(ia('passaros_amanhecer.mp3'), 0.13 * win(56.71, END + 1, 0.8, 0.1))
EV.append((56.71, 'depois da pausa: pássaros do amanhecer'))
# ---- pontos ----
raio = norm(ia('raio_perto.mp3')); trov = norm(cc0('chuva_trovao.flac'))
put(raio, 0.12, 0.95, tag='RAIO na asa (0,16 s)'); put(raio[int(0.3 * SR):], 0.48, 0.45)
put(norm(ia('metal_rasga.mp3')), 1.76, 0.85, tag='o avião parte no meio (1,82 s)')
put(raio, 11.0, 0.5, tag='raio na janela (tempestade)'); put(raio[int(0.4 * SR):], 11.9, 0.35); put(raio[int(0.4 * SR):], 12.3, 0.4)
put(trov, 12.6, 0.35, tag='trovão sobre a floresta')
put(norm(ia('metal_rasga.mp3')), 14.33, 1.0, tag='a fuselagem rasga (14,37 s)')
put(norm(ia('papel_folhear.mp3')), 14.5, 0.3, tag='papéis voando')
put(norm(cc0('whoosh_ar.flac')), 15.5, 0.6, tag='a fileira é sugada para fora (15,55 s)')
put(raio, 17.15, 0.5); put(raio[int(0.3 * SR):], 19.25, 0.35)
gal = norm(ia('galhos_queda.mp3'))
put(gal, 28.15, 0.8, tag='atravessa as copas, galhos quebrando (28–30,4 s)'); put(gal[int(0.6 * SR):], 29.35, 0.6)
put(norm(ia('baque_mata.mp3')), 30.42, 0.9, tag='o baque no chão da mata (30,46 s)')
put(fade(norm(ia('aviao_longe.mp3')), 0.4, 0.8), 38.6, 0.4, tag='os aviões de busca passando por cima')
put(fade(norm(ia('aviao_longe.mp3')), 0.3, 0.6), 41.2, 0.32)
put(norm(ia('folha_agua.mp3')), 46.6, 0.45, tag='a folha cai na água (lembrança)')
pa = norm(ia('passos_agua.mp3'))
put(fade(loop(pa, 2.9), 0.1, 0.3), 49.3, 0.38, tag='passos dentro do riacho'); put(fade(loop(pa, 2.2), 0.2, 0.3), 53.5, 0.38)
put(fade(norm(ia('barco_motor.mp3')), 0.6, 1.2), 56.0, 0.32, tag='o barco dos lenhadores chegando')
# ---- a narração da memória (lembrança): sem efeito extra; a sépia é só na imagem

# ---- música ----
def pad(freqs, d, gg=0.06, cut=1400):
    t = np.arange(int(d * SR)) / SR; m = np.zeros_like(t)
    for f in freqs:
        for det in (-0.6, 0.6): m += np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6))
    m = lp(m, cut) * gg / len(freqs); a = np.minimum(1, t / 0.8) * np.minimum(1, (d - t) / 0.8)
    return np.stack([m * a, np.roll(m, 240) * a], 1)
def bell(f, d=2.2):
    t = np.arange(int(d * SR)) / SR; x = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2.01 * f * t) + 0.12 * np.sin(2 * np.pi * 3.0 * f * t)) * np.exp(-t * 2.2)
    x *= np.minimum(1, t / 0.005); return np.stack([x, np.roll(x, 120)], 1)
A1, C2, E2, A2 = 55.0, 65.4, 82.4, 110.0
put(pad((A1, E2, A2, 130.8), 28.4, 0.07, 900), 0.0, 1.0, bus=mus)
EV.append((0.0, 'música 1: pad grave e tenso em lá menor (tempestade e queda) até 28 s'))
for k, tt in enumerate(np.arange(30.9, 43.0, 2.4)):                 # a mata: notas soltas e solitárias
    put(bell([220.0, 261.6, 196.0, 220.0, 164.8][k % 5], 2.4), tt, 0.035, bus=mus)
put(pad((A1, A2), 12.5, 0.03, 600), 30.8, 1.0, bus=mus)
EV.append((30.9, 'música 2: esparsa (notas soltas) na mata'))
arp = [261.6, 329.6, 392.0, 523.3, 392.0, 329.6]
for k, tt in enumerate(np.arange(43.2, 55.5, 0.42)):                 # o riacho: arpejo esperançoso em dó maior
    put(bell(arp[k % 6] * (1 if (k // 12) % 2 == 0 else 0.89), 1.2), tt, 0.022, bus=mus)
put(pad((C2, 98.0, 130.8, 164.8), 12.6, 0.045), 43.1, 1.0, bus=mus)
EV.append((43.16, 'música 3: arpejo esperançoso em dó maior (o pai, o riacho) até 55,6 s'))
EV.append((55.69, 'PAUSA de 1 s antes da virada: música e efeitos quase em silêncio, só o riacho baixo'))
put(pad((87.3, 130.8, 174.6, 220.0, 261.6), END - 56.6 + 0.6, 0.06), 56.6, 1.0, bus=mus)
for k, (tt, f) in enumerate([(56.75, 349.2), (58.0, 440.0), (59.4, 523.3), (60.6, 392.0), (61.9, 440.0), (63.2, 349.2)]):
    put(bell(f, 3.0), tt, 0.04, bus=mus)
EV.append((56.71, 'música 4: emocional em fá maior depois da pausa (pad + sinos), até o fim; nada depois da última frase'))
sil = 1 - win(55.69, 56.62, 0.12, 0.12) * 0.85                      # a pausa da virada
sfx *= sil[:, None]; mus *= (1 - win(55.6, 56.62, 0.1, 0.05))[:, None]

# ---- a narração por cima: os efeitos abaixam ~8 dB enquanto ele fala ----
vo = load(os.path.join(ROOT, 'narracao', '35_narracao.mp3'))[:N, 0]; vo = np.pad(vo, (0, N - len(vo)))
hop = 480; env = np.array([np.sqrt(np.mean(vo[i:i + hop] ** 2)) for i in range(0, N, hop)]); envn = env / max(env.max(), 1e-9)
on = np.clip((20 * np.log10(envn + 1e-6) + 40) / 15, 0, 1)
sm = np.zeros_like(on); a_up, a_dn = np.exp(-hop / (0.03 * SR)), np.exp(-hop / (0.25 * SR))
for i in range(len(on)): sm[i] = on[i] + (sm[i - 1] - on[i]) * (a_up if on[i] > sm[i - 1] else a_dn) if i else on[i]
DUCK = 10 ** (-8 / 20); duck = np.repeat(1 - (1 - DUCK) * sm, hop)[:N]
sfx *= duck[:, None]
pk = max(np.abs(sfx).max(), 1e-9); sfx *= min(1.0, 0.89 / pk)
spk = np.repeat(on > 0.5, hop)[:N]
v_rms = np.sqrt(np.mean(vo[spk] ** 2)); m_rms = np.sqrt(np.mean(mus[spk, 0] ** 2)) * 0.55 * 0.62
mus *= (v_rms * 10 ** (-20 / 20)) / max(m_rms, 1e-12)
m_rms2 = np.sqrt(np.mean(mus[spk, 0] ** 2)) * 0.55 * 0.62
EV.append((0.0, f'música {20 * np.log10(m_rms2 / v_rms):.1f} dB em relação à voz (RMS nos trechos falados, antes do ducking do assemble)'))
assert np.abs(mus).max() < 1.0
wavfile.write(os.path.join(OUT, 'sfx.wav'), SR, (sfx * 32767).astype(np.int16))
wavfile.write(os.path.join(OUT, 'music.wav'), SR, (mus * 32767).astype(np.int16))
json.dump(sorted(EV), open(os.path.join(OUT, 'sfx_events.json'), 'w'), ensure_ascii=False, indent=0)
print('ok', len(EV), 'eventos', f'música {20 * np.log10(m_rms2 / v_rms):.1f} dB')
