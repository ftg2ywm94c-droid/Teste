"""Som do vídeo 28 (A piscina embaixo do reator, 59,5 s): cada efeito sai de um tempo da cena (teste_xavier/src/videos/cherno/f28.ts).
Fora: o reator queimando à noite (fogo, vapor, vento). Dentro: o porão alagado (goteira, água batendo, zumbido dos canos), pela zona
da câmera. A porta de serviço, o contador Geiger na "água radioativa", o coração na escolha, o clique das lanternas, os passos na
água, a válvula forçada e a água escoando. Saída: v2/ep28/out/."""
import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 48000; END = 59.5; N = int(END * SR)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
S = os.path.join(ROOT, 'assets', 'sfx_cc0'); IA = os.path.join(ROOT, 'assets', 'sfx_ia'); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE); import plan as P
rng = np.random.default_rng(28)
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
# ---- ambiente: fora (o reator queimando) e dentro (o porão), pela zona da câmera (sim28: fora 0–8 s e 55–59,5 s) ----
win = lambda a, b, fa=0.3, fb=0.4: np.clip((tg - a) / fa, 0, 1) * np.clip(1 - (tg - b) / fb, 0, 1)
out = np.clip(win(-1, 8.0, 0.3, 1.2) + win(54.6, END + 1, 1.0, 0.4), 0, 1); inside = 1 - out
sfx += loop(norm(ia('reator_noite.mp3')), END) * (0.1 + 0.4 * out)[:, None]
sfx += loop(norm(ia('porao_alagado.mp3')), END) * (0.42 * inside * np.clip((tg - 9.0) / 2.5, 0, 1))[:, None]
EV.append((0.0, 'ambiente: o reator queimando à noite (fora) e o porão alagado (dentro), pela zona da câmera'))
put(fade(norm(ia('porta_metal.mp3')), 0.05, 0.5), 7.2, 0.45, tag='a porta de serviço')
gg = norm(ia('geiger.mp3')); put(fade(gg, 0.2, 0.8), 21.9, 0.35, tag='o contador Geiger: água radioativa'); put(fade(gg, 0.4, 1.0), 37.2, 0.22, tag='o Geiger na água')
put(fade(norm(ia('coracao.mp3')), 0.3, 0.6), 24.6, 0.5, tag='coração: precisam de voluntários'); put(fade(norm(ia('coracao.mp3')), 0.2, 0.8), 28.6, 0.45)
lc = norm(ia('lanterna_clique.mp3'))
for i, tl in enumerate((36.25, 36.45, 36.6)): put(lc, tl, 0.5 - 0.08 * i)
EV.append((36.25, 'o clique das três lanternas'))
pa = norm(ia('passos_agua.mp3')); put(fade(pa, 0.1, 0.4), 37.0, 0.5, tag='os passos na água (até as válvulas)'); put(fade(pa[int(1.0 * SR):], 0.3, 0.8), 41.6, 0.35)
put(fade(norm(ia('valvula_gira.mp3')), 0.05, 0.6), 43.4, 0.7, tag='a válvula forçada e a água entrando no cano')
put(fade(loop(norm(ia('agua_escoando.mp3')), 9.0), 0.8, 2.5), 44.6, 0.35, tag='a água escoando (o nível baixa)')
for tw in (3.0, 7.6, 9.8, 13.2, 49.4, 54.8, 57.2): put(sw(10), tw, 0.1)
EV.append((3.0, 'swishes nas travessias da câmera'))
# ---- trilha: pad grave e frio; sobe no medo, pulsa na escolha e na água, abre na verdade ----
def pad(freqs, d, gg=0.06):
    t = np.arange(int(d * SR)) / SR; m = np.zeros_like(t)
    for f in freqs:
        for det in (-0.6, 0.6): m += np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6))
    m = lp(m, 1400) * gg / len(freqs); a = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.6)
    return np.stack([m * a, np.roll(m, 240) * a], 1)
for a, b, frq, g in [(0.0, 5.6, (73.4, 110.0, 155.6), 0.06), (5.6, 15.8, (69.3, 103.8, 146.8), 0.05), (15.8, 24.6, (65.4, 98.0, 138.6, 146.8), 0.065),
                     (24.6, 31.9, (73.4, 103.8, 146.8, 155.6), 0.07), (31.9, 44.3, (69.3, 103.8, 138.6, 146.8), 0.075), (44.3, END, (87.3, 130.8, 174.6), 0.055)]:
    put(pad(frq, b - a + 0.6, g), a, 1.0, bus=mus)
# ---- a narração por cima: os efeitos abaixam ~8 dB enquanto ele fala (ataque 30 ms, volta em 250 ms) e voltam cheios nas pausas ----
vo = load(os.path.join(ROOT, 'narracao', '28_narracao.mp3'))[:N, 0]; vo = np.pad(vo, (0, N - len(vo)))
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
