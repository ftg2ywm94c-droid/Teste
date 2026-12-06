"""Som do vídeo 30 (O carteiro e a pedra, 63,0 s), pelo storyboard (v2/ep30/storyboard_blender.md) e pelos tempos das palavras
(narracao/30_vozes/N1_palavras.json). Ambiente por cenário: estrada/campo (A), jardim (B), casa (C), cemitério (D); noite com grilos.
Passos no cascalho, o tropeço (pedra), brilho no "castelo", papel na casa, 2 pops do A/B + tique no "casa", pedra no bolso/cesto/carrinho,
lanterna e pedras assentadas à noite, a bolsa e os cartões voando, os blocos encaixando, o tempo passando na pausa, o palácio pronto,
os visitantes, a nota grave no "Não deixaram" e a última pedra do túmulo. Só efeitos já existentes (assets/sfx_cc0 e assets/sfx_ia). Saída: v2/ep30/out/."""

import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 48000; END = 1890 / 30; N = int(END * SR)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
S = os.path.join(ROOT, 'assets', 'sfx_cc0'); IA = os.path.join(ROOT, 'assets', 'sfx_ia'); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE); import plan as P
rng = np.random.default_rng(30)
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
# ---- zonas por cenário (f30.SHOTS30): A estrada, B jardim, C casa, D cemitério; noite em 32,9–36,1 ----
win = lambda a, b, fa=0.12, fb=0.12: np.clip((tg - a) / fa, 0, 1) * np.clip(1 - (tg - b) / fb, 0, 1)
zA = np.clip(win(0, 6.4) + win(12.6, 24.8) + win(28.4, 32.9), 0, 1)
zB = np.clip(win(6.4, 9.5) + win(24.8, 28.4) + win(36.1, 56.9), 0, 1)
zC = win(9.5, 12.6); zD = win(56.9, END + 1); zN = win(32.9, 36.1, 0.3, 0.2)
dusk = np.clip((tg - 28.4) / 4.5, 0, 1) * win(28.4, 32.9)                               # cena 8: o campo vira noite
campo = loop(norm(ia('campo_manha.mp3')), END); vento = loop(norm(ia('vento_outono.mp3')), END)
grilos = loop(norm(cc0('grilos_loop.flac')), END); noite = loop(norm(ia('noite_mato.mp3')), END)
sfx += campo * (0.3 * (zA * (1 - dusk) + zB) * (1 - win(12.6, 19.6) * 0.6))[:, None]
sfx += vento * (0.16 * (zA + zB) + 0.3 * zD)[:, None]
sfx += lp(campo, 700) * (0.1 * zC)[:, None]
sfx += grilos * (0.32 * (zN + dusk))[:, None] + noite * (0.18 * zN)[:, None]
sfx += loop(norm(ia('praca_tarde.mp3')), END) * (0.4 * win(49.0, 53.0, 0.5, 0.4))[:, None]
EV.append((0.0, 'ambiente por cenário: campo e vento (A, B), casa abafada (C), vento no cemitério (D), grilos no crepúsculo e à noite, visitantes 49–53 s'))
cas = norm(ia('cascalho.mp3')); pg = norm(ia('passos_grama.mp3'))
put(fade(cas[:int(1.0 * SR)], 0.02, 0.2), 0.05, 0.35, tag='passos no cascalho')
put(norm(cc0('impacto_rock_hit_01.flac')), 1.08, 0.5, tag='o tropeço na pedra')
put(fade(cas[int(1.0 * SR):int(1.6 * SR)], 0.01, 0.2), 1.12, 0.45)
put(fade(norm(ia('brilho_sol.mp3')), 0.05, 0.6), 2.7, 0.4, tag='brilho: "castelo"')
put(fade(pg[:int(2.6 * SR)], 0.05, 0.4), 3.6, 0.35, tag='passos na rota (cena 2)')
put(fade(norm(ia('tempo_passando.mp3')), 0.2, 0.8)[:int(3.0 * SR)], 6.5, 0.3, tag='o palácio de sonho (cena 3)')
pf = norm(ia('papel_folhear.mp3'))
put(fade(pf, 0.02, 0.3)[:int(1.2 * SR)], 9.7, 0.35, tag='desenhando'); put(fade(pf, 0.02, 0.3)[:int(0.8 * SR)], 11.6, 0.5, tag='esconde o papel')
pp = norm(ia('pop_cartao.mp3'))
for t_ in (13.1, 14.46, 17.5): put(pp, t_, 0.5)
EV.append((13.1, 'pops: título, A, B'))
put(norm(ia('tique.mp3')), 19.0, 0.6, tag='tique no "casa"')
for t_, g in ((21.92, 0.4), (23.02, 0.55), (24.05, 0.7)): put(fade(cas[:int(0.7 * SR)], 0.01, 0.2), t_, g)
EV.append((21.92, 'pedra no bolso, no cesto, no carrinho (cada vez mais pedra)'))
put(fade(norm(ia('carroca_rampa.mp3')), 0.05, 0.4)[:int(1.4 * SR)], 23.4, 0.3, tag='o carrinho de mão rodando')
put(fade(pg[:int(3.5 * SR)], 0.05, 0.4), 28.5, 0.3, tag='passos pesados no crepúsculo')
put(norm(ia('lanterna_clique.mp3')), 33.0, 0.4, tag='o lampião')
for t_ in (33.9, 34.7, 35.5): put(norm(cc0('impacto_rock_hit_01.flac')), t_, 0.28)
EV.append((33.9, 'pedras assentadas à noite'))
put(fade(norm(ia('pasta_fecha.mp3')), 0.01, 0.2), 36.5, 0.4, tag='a bolsa abre')
for t_ in (36.7, 37.4, 38.2): put(sw(4), t_, 0.18)
EV.append((36.7, 'os cartões voam'))
put(fade(norm(ia('tempo_passando.mp3')), 0.1, 0.6)[:int(2.5 * SR)], 39.2, 0.25, tag='cartões viram paredes')
me = norm(ia('madeira_encaixe.mp3'))
for i in range(0, 13, 2): put(fade(me[:int(0.4 * SR)], 0.005, 0.1), 42.85 + i * 0.22 + 0.4, 0.3)
EV.append((43.25, 'blocos se encaixando sozinhos'))
put(fade(norm(ia('anos_passando.mp3')), 0.2, 0.6), 45.6, 0.4, tag='a pausa: anos passando')
put(fade(norm(ia('brilho_sol.mp3')), 0.05, 0.8), 46.9, 0.5, tag='o palácio pronto')
put(fade(norm(ia('nota_suspense.mp3')), 0.3, 1.0), 56.1, 0.45, tag='nota grave: "Não deixaram"')
put(norm(cc0('impacto_rock_hit_01.flac')), 58.96, 0.55, tag='a última pedra do túmulo')
# ---- trilha: pad quente; abre no palácio, fecha no fim ----
def pad(freqs, d, gg=0.06):
    t = np.arange(int(d * SR)) / SR; m = np.zeros_like(t)
    for f in freqs:
        for det in (-0.6, 0.6): m += np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6))
    m = lp(m, 1400) * gg / len(freqs); a = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.6)
    return np.stack([m * a, np.roll(m, 240) * a], 1)
for a, b, frq, g in [(0.0, 12.6, (98.0, 146.8, 196.0), 0.05), (12.6, 19.6, (92.5, 138.6, 185.0), 0.055), (19.6, 32.9, (87.3, 130.8, 174.6), 0.055),
                     (32.9, 45.8, (82.4, 123.5, 164.8), 0.06), (46.9, 56.0, (98.0, 146.8, 196.0, 246.9), 0.075), (56.0, END, (87.3, 130.8, 174.6), 0.06)]:
    put(pad(frq, b - a + 0.6, g), a, 1.0, bus=mus)
# ---- a narração por cima: os efeitos abaixam ~8 dB enquanto ele fala (ataque 30 ms, volta em 250 ms) e voltam cheios nas pausas ----
vo = load(os.path.join(ROOT, 'narracao', '30_narracao.mp3'))[:N, 0]; vo = np.pad(vo, (0, N - len(vo)))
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
