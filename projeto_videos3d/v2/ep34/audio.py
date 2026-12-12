"""Som do vídeo 34 (O pedreiro que molhava a parede pronta, 60,7 s), pelas cenas de teste_xavier/src/videos/pedreiro/f34.ts (SHOTS34)
e pelos tempos das palavras (narracao/34_vozes/N1_palavras.json). Efeitos: assets/sfx_ia (gerar_34.py) e assets/sfx_cc0.
Música: leve e brincalhona (pizzicato em dó maior) até a pausa de 1 s; na virada vira um pad grave e tenso (lá menor);
no final volta quente. Nível: ~20 dB abaixo da voz (medido sobre os trechos falados). Saída: v2/ep34/out/ (ou OUT_DIR)."""
import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 48000; END = 1821 / 30; N = int(END * SR)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
S = os.path.join(ROOT, 'assets', 'sfx_cc0'); IA = os.path.join(ROOT, 'assets', 'sfx_ia'); OUT = os.environ.get('OUT_DIR', os.path.join(HERE, 'out')); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(34)
def load(path, t0=0.0, d=None):
    c = ['ffmpeg', '-v', 'error', '-ss', str(t0), '-i', path] + (['-t', str(d)] if d else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
cc0 = lambda n, *a: load(os.path.join(S, n), *a); ia = lambda n, *a: load(os.path.join(IA, n), *a)
def loop(x, d): reps = int(np.ceil(d * SR / len(x))) + 1; return np.tile(x, (reps, 1))[:int(d * SR)]
def fade(x, a=0.05, b=0.3):
    x = x.copy(); na, nb = min(len(x), int(a * SR)), min(len(x), int(b * SR)); x[:na] *= np.linspace(0, 1, na)[:, None]; x[len(x) - nb:] *= np.linspace(1, 0, nb)[:, None]; return x
sos = lambda k, f, o=2: butter(o, f, k, fs=SR, output='sos')
lp = lambda x, f: sosfilt(sos('lowpass', f), x, axis=0); hpf = lambda x, f: sosfilt(sos('highpass', f), x, axis=0)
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

# ---- ambiente: obra de dia (fora do mergulho), cigarras no dia 7 ----
obra = loop(norm(ia('obra_ambiente.mp3')), END); cig = loop(norm(ia('cigarras.mp3')), END)
sfx += obra * (0.13 * (win(0, 45.05, 0.05, 0.25) + win(53.1, END + 1, 0.3, 0.1)))[:, None]
sfx += cig * (0.10 * win(31.15, 45.05, 0.4, 0.3) + 0.06 * win(53.1, END + 1, 0.4, 0.1))[:, None]
sfx += cig * (0.22 * win(33.6, 34.75, 0.15, 0.15))[:, None]                     # na pausa de 1 s: só cigarra
EV.append((0.0, 'ambiente: obra de dia (marteladas longe, betoneira, cidade); cigarras no dia 7, sozinhas na pausa de 1 s'))
# ---- a água ----
put(norm(ia('balde_parede.mp3')), 0.48, 0.75, tag='o balde: água batendo na parede (sincronizado com o respingo 0,6 s)')
put(norm(cc0('swish_4.flac')), 0.22, 0.35, tag='o balde voando')
mg = norm(ia('mangueira.mp3'))
put(fade(loop(mg, 4.8), 0.2, 0.4), 10.9, 0.3, tag='a mangueira (time-lapse)')
put(fade(loop(mg, 3.4), 0.2, 0.4), 15.7, 0.2, tag='a mangueira ao fundo')
put(fade(loop(mg, 7.3), 0.2, 0.4), 27.3, 0.22, tag='a mangueira no dia 3 e no dia 7')
put(norm(ia('giz_risco.mp3')), 11.2, 0.35, tag='o risco de giz'); put(norm(ia('giz_risco.mp3')), 23.4, 0.3)
put(norm(ia('balde_chao.mp3')), 57.35, 0.45, tag='o encarregado entrega o balde')
# ---- as risadas (2 vezes na tela) ----
put(norm(ia('risada_encarregado.mp3')), 2.95, 0.6, tag='RISADA 1: o encarregado ri na cara dele (riu 3,32 s)')
put(norm(ia('risada_dois.mp3')), 17.1, 0.5, tag='RISADA 2: os pedreiros passam rindo (rindo 17,32 s)')
# ---- a pintura ----
put(fade(norm(ia('rolo_tinta.mp3')), 0.1, 0.4), 23.4, 0.3, tag='o rolo de tinta do vizinho')
# ---- a rachadura ----
est = norm(ia('estalo_fino.mp3'))
put(est, 37.28, 0.8, tag='1º estalo (37,3 s)'); put(est, 38.57, 0.85, tag='2º estalo (38,6 s)')
put(fade(norm(ia('racha_parede.mp3')), 0.02, 0.5), 39.58, 0.8, tag='a rachadura descendo (39,6–42,5 s)')
put(norm(cc0('impacto_rock_hit_01.flac')), 42.45, 0.3, tag='a rachadura chega embaixo')
put(norm(cc0('whoosh_ar.flac')), 44.75, 0.35, tag='a câmera entra na parede')
put(norm(ia('forno_ding.mp3')), 48.62, 0.35, tag='o bolo no forno (ding)')
put(est, 51.3, 0.6, tag='o lado seco racha'); put(norm(ia('racha_parede.mp3'))[:int(0.9 * SR)], 51.32, 0.4)
put(norm(cc0('whoosh_ar.flac')), 52.85, 0.3, tag='volta para a obra')

# ---- música ----
def pluck(f, d=0.5):
    t = np.arange(int(d * SR)) / SR; x = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 9)
    x *= np.minimum(1, t / 0.004); return np.stack([x, x], 1)
def pad(freqs, d, gg=0.06):
    t = np.arange(int(d * SR)) / SR; m = np.zeros_like(t)
    for f in freqs:
        for det in (-0.6, 0.6): m += np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6))
    m = lp(m, 1400) * gg / len(freqs); a = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.6)
    return np.stack([m * a, np.roll(m, 240) * a], 1)
C, D, E_, F_, G, A, B = 261.6, 293.7, 329.6, 349.2, 392.0, 440.0, 493.9
bars = [(C, E_, G, E_), (F_, A, C * 2, A), (G, B, D * 2, B), (C, G, E_, G)]
beat = 60 / 112 / 2                                             # colcheias a 112 bpm
t = 0.0; k = 0
while t < 33.5:                                                 # brincalhão até a pausa de 1 s
    bar = bars[(k // 8) % 4]; f = bar[k % 4] * (0.5 if k % 8 >= 4 else 1)
    put(pluck(f), t, 0.05 if k % 2 else 0.07, bus=mus); put(pluck(bar[0] / 4, 0.7), t, 0.06, bus=mus) if k % 4 == 0 else None
    t += beat; k += 1
EV.append((0.0, 'música: pizzicato leve em dó maior (112 bpm) até 33,5 s'))
for a, b, frq, g in [(34.68, 45.05, (55.0, 82.4, 110.0, 130.8), 0.06), (45.05, 53.1, (65.4, 98.0, 130.8, 155.6), 0.05),
                     (53.1, END, (65.4, 98.0, 130.8, 164.8, 196.0), 0.05)]:
    put(pad(frq, b - a + 0.6, g), a, 1.0, bus=mus)
EV.append((34.68, 'virada: a música muda para pad grave e tenso (lá menor); no final, dó maior quente'))

# ---- a narração por cima: os efeitos abaixam ~8 dB enquanto ele fala ----
vo = load(os.path.join(ROOT, 'narracao', '34_narracao.mp3'))[:N, 0]; vo = np.pad(vo, (0, N - len(vo)))
hop = 480; env = np.array([np.sqrt(np.mean(vo[i:i + hop] ** 2)) for i in range(0, N, hop)]); envn = env / max(env.max(), 1e-9)
on = np.clip((20 * np.log10(envn + 1e-6) + 40) / 15, 0, 1)
sm = np.zeros_like(on); a_up, a_dn = np.exp(-hop / (0.03 * SR)), np.exp(-hop / (0.25 * SR))
for i in range(len(on)): sm[i] = on[i] + (sm[i - 1] - on[i]) * (a_up if on[i] > sm[i - 1] else a_dn) if i else on[i]
DUCK = 10 ** (-8 / 20); duck = np.repeat(1 - (1 - DUCK) * sm, hop)[:N]
sfx *= duck[:, None]
pk = max(np.abs(sfx).max(), 1e-9); sfx *= min(1.0, 0.89 / pk)
# música ~20 dB abaixo da voz: RMS da voz nos trechos falados vs RMS da música no mesmo trecho, já com o peso do assemble (0,55 x 0,62)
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
