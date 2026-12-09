"""Som do vídeo 33 (O médico que bebeu as bactérias, 62,3 s), pelas cenas de teste_xavier/src/videos/bacteria/f33.ts (SHOTS33)
e pelos tempos das palavras (narracao/33_vozes/N1_palavras.json). Efeitos já existentes (assets/sfx_cc0 e assets/sfx_ia). Saída: v2/ep33/out/ (ou OUT_DIR)."""

import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 48000; END = 1869 / 30; N = int(END * SR)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
S = os.path.join(ROOT, 'assets', 'sfx_cc0'); IA = os.path.join(ROOT, 'assets', 'sfx_ia'); OUT = os.environ.get('OUT_DIR', os.path.join(HERE, 'out')); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE); import plan as P
rng = np.random.default_rng(33)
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
hpf = lambda x, f: sosfilt(sos('highpass', f), x, axis=0)
sw = lambda k: norm(cc0(f'swish_{k}.flac')); woo = norm(cc0('whoosh_ar.flac'))


win = lambda a, b, fa=0.12, fb=0.12: np.clip((tg - a) / fa, 0, 1) * np.clip(1 - (tg - b) / fb, 0, 1)
LAB = [(0, 4.27), (7.85, 9.6), (14.4, 29.08), (38.97, 39.9), (45.7, 49.2), (56.15, END + 1)]
AUD = [(4.27, 7.85), (11.1, 14.4)]
gel = loop(norm(cc0('geladeira_loop.flac')), END); zum = loop(norm(cc0('zumbido_eletrico.flac')), END)
salao = loop(norm(ia('salao_eco.mp3')), END); festa = loop(norm(ia('festa_abafada.mp3')), END); campo = loop(norm(ia('campo_manha.mp3')), END)
for a, b in LAB: sfx += (lp(gel, 500) * 0.14 + hpf(zum, 200) * 0.03) * win(a, b, 0.08, 0.08)[:, None]
for a, b in AUD: sfx += (salao * 0.16 + lp(festa, 900) * 0.12) * win(a, b, 0.08, 0.08)[:, None]
sfx += campo * (0.16 * win(29.08, 38.97, 0.1, 0.1))[:, None]
sfx += lp(festa, 1200) * (0.16 * win(49.2, 56.15, 0.3, 0.3))[:, None]
EV.append((0.0, 'ambiente: laboratório à noite (geladeira + zumbido), auditório (sala com eco + plateia), casa de manhã (pássaros), salão do Nobel'))
bol = norm(cc0('bolhas_loop.flac'))
put(fade(loop(bol, 2.4), 0.2, 0.4) * 0.5, 0.0, 0.35, tag='o caldo borbulhando no copo')
put(fade(loop(bol, 1.8), 0.1, 0.3), 56.3, 0.12, tag='o copo vazio (eco das bolhas)')
put(norm(ia('pop_cartao.mp3')), 6.0, 0.25, tag='o slide ÚLCERA = ESTRESSE')
put(norm(cc0('impacto_hit_03.flac')), 12.62, 0.45, tag='carimbo RECUSADO')
put(lp(norm(ia('festa_abafada.mp3', 0, 1.8)), 1500), 13.4, 0.5, tag='a plateia ri (risada abafada)')
put(norm(ia('pop_cartao.mp3')), 15.84, 0.35); put(norm(ia('pop_cartao.mp3')), 20.36, 0.35); EV.append((15.84, 'pop dos cartões A e B'))
for t_, k in ((26.05, 1), (26.35, 2), (26.62, 1)): put(norm(cc0(f'bolha_{k}.flac')), t_, 0.5)
EV.append((26.05, 'o gole (glub glub)'))
put(norm(ia('respira.mp3'))[:int(1.4 * SR)], 30.2, 0.35, tag='o bafo')
put(norm(ia('passos_calcada.mp3'))[:int(1.3 * SR)], 30.95, 0.25, tag='passos até a pia')
put(norm(ia('agua_escoando.mp3'))[:int(1.6 * SR)], 32.6, 0.25, tag='a torneira na pia (sem mostrar vômito)')
got = norm(cc0('gotas.flac'))
for t_ in (36.0, 37.15, 38.3): put(got[:int(0.6 * SR)], t_, 0.55)
EV.append((36.0, 'gotas da goteira caindo no balde'))
put(norm(ia('alerta_bipe.mp3')), 39.0, 0.25, tag='o monitor do exame')
put(fade(loop(norm(cc0('bolhas_loop.flac')), 5.8), 0.3, 0.6), 39.9, 0.12, tag='dentro do estômago')
put(norm(ia('pop_cartao.mp3')), 43.85, 0.3, tag='a pílula entra'); put(norm(ia('brilho_sol.mp3')), 45.2, 0.3, tag='curado')
put(norm(cc0('disjuntor_desliga.flac')), 48.25, 0.35, tag='a luminária apaga na pausa de 1 s')
put(fade(norm(cc0('aplausos.flac')), 0.4, 1.2), 53.4, 0.45, tag='ovação no Nobel')
put(norm(ia('medalha_brilho.mp3')), 54.0, 0.35, tag='a medalha')

def pad(freqs, d, gg=0.06):
    t = np.arange(int(d * SR)) / SR; m = np.zeros_like(t)
    for f in freqs:
        for det in (-0.6, 0.6): m += np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6))
    m = lp(m, 1400) * gg / len(freqs); a = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.6)
    return np.stack([m * a, np.roll(m, 240) * a], 1)
for a, b, frq, g in [(0.0, 14.4, (98.0, 146.8, 196.0), 0.04), (14.4, 23.4, (92.5, 138.6, 185.0), 0.045), (23.4, 38.97, (82.4, 123.5, 164.8), 0.05),
                     (38.97, 48.25, (77.8, 116.5, 155.6), 0.05), (49.3, 57.9, (110.0, 164.8, 220.0, 277.2), 0.06)]:
    put(pad(frq, b - a + 0.6, g), a, 1.0, bus=mus)
# ---- a narração por cima: os efeitos abaixam ~8 dB enquanto ele fala (ataque 30 ms, volta em 250 ms) e voltam cheios nas pausas ----
vo = load(os.path.join(ROOT, 'narracao', '33_narracao.mp3'))[:N, 0]; vo = np.pad(vo, (0, N - len(vo)))
hop = 480; env = np.array([np.sqrt(np.mean(vo[i:i + hop] ** 2)) for i in range(0, N, hop)]); env = env / max(env.max(), 1e-9)
on = np.clip((20 * np.log10(env + 1e-6) + 40) / 15, 0, 1)                      # 0 abaixo de -40 dB, 1 acima de -25 dB (relativo ao pico)
sm = np.zeros_like(on); a_up, a_dn = np.exp(-hop / (0.03 * SR)), np.exp(-hop / (0.25 * SR))
for i in range(len(on)): sm[i] = on[i] + (sm[i - 1] - on[i]) * (a_up if on[i] > sm[i - 1] else a_dn) if i else on[i]
DUCK = 10 ** (-8 / 20); duck = np.repeat(1 - (1 - DUCK) * sm, hop)[:N]
sfx *= duck[:, None]; mus *= (1 - 0.6 * (1 - duck))[:, None]
EV.append((0.0, 'efeitos -8 dB enquanto a narração fala (envelope da voz), cheios nas pausas'))
pk = max(np.abs(sfx).max(), 1e-9); sfx *= min(1.0, 0.89 / pk)
pk = max(np.abs(mus).max(), 1e-9); mus *= 0.38 / pk   # trilha um pouco mais baixa que no 21 (não cobrir a narração)
wavfile.write(os.path.join(OUT, 'sfx.wav'), SR, (sfx * 32767).astype(np.int16))
wavfile.write(os.path.join(OUT, 'music.wav'), SR, (mus * 32767).astype(np.int16))
json.dump(sorted(EV), open(os.path.join(OUT, 'sfx_events.json'), 'w'), ensure_ascii=False, indent=0)
print('ok', len(EV), 'eventos')
