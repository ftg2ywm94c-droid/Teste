"""Som do vídeo 31 (O homem atingido por um raio 7 vezes, 61,4 s), pelas cenas de teste_xavier/src/videos/raio/f31.ts (SHOTS31, BOLTS31)
e pelos tempos das palavras (narracao/31_vozes/N1_palavras.json). Ambiente por cenário: tempestade (cena 1), mirante com sol (2), trilha
com a chuva chegando (3), tempestade (4–7, 9), guarita por dentro (8a), céu nublado (8b–8c), lago (10–11), pôr do sol (12).
Trovão (estalo + ronco) em cada raio de BOLTS31, sintetizado; o resto vem de efeitos já existentes (assets/sfx_cc0 e assets/sfx_ia).
Saída: v2/ep31/out/."""

import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 48000; END = 1842 / 30; N = int(END * SR)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
S = os.path.join(ROOT, 'assets', 'sfx_cc0'); IA = os.path.join(ROOT, 'assets', 'sfx_ia'); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE); import plan as P
rng = np.random.default_rng(31)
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

# ---- trovão sintetizado: estalo (ruído agudo curto) + ronco (ruído grave com rolagem), longe = só ronco abafado ----
def trovao(perto=1.0, d=3.2):
    n = int(d * SR); t = np.arange(n) / SR; x = rng.standard_normal((n, 2))
    ronco = lp(x, 160 + 300 * perto) * (np.exp(-t / (0.9 + 0.6 * (1 - perto))) * (1 + 0.6 * np.sin(2 * np.pi * 2.3 * t) ** 2))[:, None]
    est = hpf(x, 1800) * (np.exp(-t / 0.05) * (t < 0.4))[:, None] * perto
    y = norm(ronco) * 0.9 + norm(est) * 0.8 * perto
    return fade(y, 0.004, 0.6)
BOLTS = [(0.5, 1.0), (10.4, 0.25), (10.7, 0.2), (10.98, 0.3), (11.3, 0.2), (11.58, 0.3), (11.92, 0.35), (12.3, 0.5),
         (23.45, 0.9), (26.85, 1.0), (28.42, 0.8), (28.86, 1.0), (39.15, 0.5), (40.35, 0.6), (41.55, 0.6), (42.65, 0.75), (48.45, 1.0)]
for t_, p in BOLTS: put(trovao(p), t_, 0.55 + 0.4 * p)
for t_ in (2.9, 58.6, 60.6): put(lp(trovao(0.15, 4.0), 220), t_, 0.35)   # ronco longe: "o céu não tinha terminado" / a nuvem ainda ronca
EV.append((0.5, 'trovão em cada raio (estalo + ronco; os 7 da cena 4 longe), ronco distante no fim'))
win = lambda a, b, fa=0.12, fb=0.12: np.clip((tg - a) / fa, 0, 1) * np.clip(1 - (tg - b) / fb, 0, 1)
chuva = loop(norm(cc0('chuva_loop.flac')), END); vento = loop(norm(ia('vento_outono.mp3')), END); campo = loop(norm(ia('campo_manha.mp3')), END)
rio = loop(norm(ia('rio_noite.mp3')), END)
chuv = np.clip(win(9.6, 33.02, 0.6, 0.1) + win(38.47, 45.56, 0.1, 0.3) * np.clip(0.4 + (tg - 41.5) / 2.0 * 0.6, 0.4, 1), 0, 1)
chuv *= 1 - 0.55 * win(12.6, 21.3) - 0.5 * win(27.9, 33.02)          # abafada sob o cartão e dentro do carro
sfx += chuva * (0.42 * chuv)[:, None]
sfx += vento * (0.3 * win(0, 4.17) + 0.18 * win(35.0, 38.47) + 0.25 * win(38.47, 45.56) + 0.12 * win(45.56, END + 1))[:, None]
sfx += campo * (0.32 * win(4.17, 9.8, 0.1, 0.6) + 0.18 * win(52.4, END + 1, 1.5, 0.3))[:, None]
sfx += rio * (0.22 * win(45.56, END + 1, 0.2, 0.5))[:, None]
sfx += lp(chuva, 600) * (0.3 * win(33.02, 35.0))[:, None]
EV.append((0.0, 'ambiente: vento na tempestade, campo com sol, chuva crescendo na trilha, abafada no cartão e no carro, lago, pôr do sol'))
pg = norm(ia('passos_grama.mp3'))
put(fade(pg[:int(2.5 * SR)], 0.05, 0.3), 4.2, 0.3, tag='passos no mirante'); put(fade(pg[:int(3.3 * SR)], 0.05, 0.3), 6.85, 0.3, tag='passos na trilha')
put(fade(norm(ia('respira.mp3')), 0.02, 0.3)[:int(1.2 * SR)], 1.5, 0.35, tag='o susto')
pp = norm(ia('pop_cartao.mp3'))
for t_ in (12.85, 14.22, 16.24): put(pp, t_, 0.5)
put(norm(ia('tique.mp3')), 15.26, 0.55); put(norm(ia('tique.mp3')), 17.36, 0.55)
for t_ in (18.46, 20.23): put(pp, t_, 0.3)
EV.append((12.85, 'pops do cartão A/B, tique no "tempestade" e no "casa", pops dos custos'))
fogo = norm(ia('incendio_grande.mp3'))
put(fade(fogo[:int(4.6 * SR)], 0.3, 0.8), 23.5, 0.55, tag='o telhado pega fogo')
put(fade(norm(ia('madeira_racha.mp3')), 0.01, 0.3), 23.6, 0.5)
put(fade(norm(ia('ponte_passos.mp3'))[:int(2.6 * SR)], 0.05, 0.3), 24.97, 0.5, tag='ele desce a escada correndo')
put(norm(cc0('impacto_hit_03.flac')), 26.9, 0.4, tag='o raio na perna')
put(fade(loop(norm(ia('carro_interior.mp3')), 5.2), 0.2, 0.3), 27.9, 0.35, tag='dentro do carro')
put(fade(norm(cc0('zumbido_eletrico.flac'))[:int(1.0 * SR)], 0.01, 0.4), 28.9, 0.35, tag='o arco na janela')
put(fade(norm(ia('brasa_agua.mp3'))[:int(1.2 * SR)], 0.05, 0.4), 32.45, 0.3, tag='o relógio fumegando')
put(fade(norm(ia('fogo_duto.mp3'))[:int(1.6 * SR)], 0.1, 0.5), 33.8, 0.45, tag='o cabelo pega fogo')
for t_ in (34.3, 34.6, 34.9): put(norm(cc0('impacto_hit_01.flac')), t_, 0.15)
EV.append((34.3, 'ele abafa com as mãos'))
put(fade(norm(ia('agua_escoando.mp3'))[:int(1.4 * SR)], 0.1, 0.4), 35.8, 0.2, tag='a lata d\'água balançando')
put(fade(norm(ia('carro_passa.mp3')), 0.2, 0.5)[:int(2.4 * SR)], 37.3, 0.35, tag='a caminhonete sob a nuvem')
put(sw(7), 47.3, 0.25, tag='ele lança a linha')
put(fade(norm(ia('brasa_agua.mp3'))[:int(1.5 * SR)], 0.05, 0.4), 48.6, 0.35, tag='o chapéu fumegando')
put(fade(norm(ia('agua_escoando.mp3'))[:int(1.8 * SR)], 0.05, 0.5), 53.0, 0.4, tag='ele joga a água do jarro')
put(fade(norm(ia('brasa_agua.mp3'))[:int(1.0 * SR)], 0.05, 0.4), 53.4, 0.35)
put(pp, 57.95, 0.45); put(pp, 59.96, 0.45)
EV.append((57.95, 'pops do CTA'))
# ---- trilha: pad grave na tempestade, sobe no dilema e na torre, abre quente no pôr do sol ----
def pad(freqs, d, gg=0.06):
    t = np.arange(int(d * SR)) / SR; m = np.zeros_like(t)
    for f in freqs:
        for det in (-0.6, 0.6): m += np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6))
    m = lp(m, 1400) * gg / len(freqs); a = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.6)
    return np.stack([m * a, np.roll(m, 240) * a], 1)
for a, b, frq, g in [(0.0, 4.17, (73.4, 110.0, 146.8), 0.05), (4.17, 10.28, (98.0, 146.8, 196.0), 0.045), (10.28, 21.4, (92.5, 138.6, 185.0), 0.055),
                     (21.4, 38.47, (87.3, 130.8, 174.6), 0.055), (38.47, 44.0, (82.4, 123.5, 164.8), 0.06), (45.56, 52.23, (77.8, 116.5, 155.6), 0.05),
                     (52.23, END, (98.0, 146.8, 196.0, 246.9), 0.07)]:
    put(pad(frq, b - a + 0.6, g), a, 1.0, bus=mus)
# ---- a narração por cima: os efeitos abaixam ~8 dB enquanto ele fala (ataque 30 ms, volta em 250 ms) e voltam cheios nas pausas ----
vo = load(os.path.join(ROOT, 'narracao', '31_narracao.mp3'))[:N, 0]; vo = np.pad(vo, (0, N - len(vo)))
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
