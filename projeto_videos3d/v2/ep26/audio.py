"""Som do vídeo 26 (O 13º andar, 61,0 s): cada efeito sai de um tempo da cena (teste_xavier/src/videos/elevador/f26.ts).
A cabine (luz e ventilação), o corredor do 13 (silêncio e a lâmpada falhando), o ding, as portas, os botões, a fita voltando,
o interruptor, o motor descendo e a parada, o interfone chiando, o coração nos cinco segundos. Saída: v2/ep26/out/."""
import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 48000; END = 61.0; N = int(END * SR)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
S = os.path.join(ROOT, 'assets', 'sfx_cc0'); IA = os.path.join(ROOT, 'assets', 'sfx_ia'); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE); import plan as P
rng = np.random.default_rng(26)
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
# ---- ambiente: a cabine (luz e ventilação) e o corredor (silêncio, a lâmpada falhando), pela zona da câmera ----
win = lambda a, b, fa=0.6, fb=0.8: np.clip((tg - a) / fa, 0, 1) * np.clip(1 - (tg - b) / fb, 0, 1)
cab = (win(1.9, 17.4, 0.4, 0.6) + win(26.5, 39.7, 0.5, 0.6))
cor = np.clip(1 - cab, 0, 1)
sfx += loop(norm(ia('cabine_ambiente.mp3')), END) * (0.12 + 0.3 * cab)[:, None]
sfx += loop(norm(ia('corredor_ambiente.mp3')), END) * (0.1 + 0.45 * cor)[:, None]
EV.append((0.0, 'ambiente: a cabine (zumbido da luz, ventilação) e o corredor do 13 (silêncio), pela zona da câmera'))
lamp = loop(norm(ia('lampada_pisca.mp3')), END); near = np.clip(1 - np.abs(tg - 20.8) / 4.5, 0, 1)
sfx += lamp * (cor * (0.08 + 0.3 * near))[:, None]; EV.append((18.0, 'a lâmpada falhando: estalos e zumbido (mais forte perto dela)'))
ding = norm(ia('elevador_ding.mp3')); put(ding, 0.1, 0.5, tag='ding: chegou ao andar que não existe'); put(ding, 3.45, 0.35, tag='ding no 18 (a fita voltou)'); put(ding, 11.4, 0.5, tag='ding: parou no 13')
ab = norm(ia('porta_abre.mp3')); fe = norm(ia('porta_fecha.mp3'))
for ta in (0.3, 3.55, 16.45): put(ab, ta, 0.5, tag=f'a porta abre ({ta} s)')
put(fe, 2.1, 0.4, tag='a porta fecha (a fita volta)'); put(fe, 7.2, 0.45, tag='a porta fecha no 18')
put(norm(ia('porta_trava.mp3')), 28.85, 0.6, tag='a porta ensaia fechar e volta')
put(fe, 41.7, 0.5, tag='a porta começa a fechar'); put(fe[int(1.6 * SR):], 47.4, 0.6, tag='a porta fecha de vez (49 s)')
put(norm(ia('fita_volta.mp3')), 2.65, 0.45, tag='a fita volta: 13 -> 18')
put(norm(ia('interruptor.mp3')), 4.42, 0.55, tag='você apaga as luzes do escritório')
bt = norm(ia('botao_clique.mp3'))
for tb in (6.84, 26.42, 27.85): put(bt, tb, 0.6, tag=f'botão ({tb} s)')
put(fade(norm(ia('elevador_motor.mp3'))[:int(3.6 * SR)], 0.2, 0.5), 7.9, 0.5, tag='o motor: a cabine desce')
put(norm(ia('elevador_para.mp3')), 11.25, 0.65, tag='a cabine para com um tranco')
ic = norm(ia('interfone_chiado.mp3')); put(fade(ic, 0.05, 0.4), 30.75, 0.55, tag='o interfone chia (a voz é a narração)'); put(fade(ic[int(2 * SR):], 0.3, 0.6), 34.6, 0.35)
put(bt, 38.35, 0.45, tag='o térreo acende sozinho'); put(ding, 40.3, 0.25, tag='ding distante: alguém chamou lá embaixo')
put(fade(norm(ia('coracao.mp3')), 0.3, 0.6), 42.0, 0.55, tag='coração: a porta fechando'); put(fade(norm(ia('coracao.mp3')), 0.2, 0.8), 46.5, 0.5)
for tw in (17.6, 25.6, 39.0, 44.3, 48.0): put(sw(10), tw, 0.1)
EV.append((17.6, 'swishes nas travessias da câmera'))
# ---- trilha: pad grave e frio, sobe no 13, mais tenso no interfone e nos cinco segundos ----
def pad(freqs, d, gg=0.06):
    t = np.arange(int(d * SR)) / SR; m = np.zeros_like(t)
    for f in freqs:
        for det in (-0.6, 0.6): m += np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6))
    m = lp(m, 1400) * gg / len(freqs); a = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.6)
    return np.stack([m * a, np.roll(m, 240) * a], 1)
for a, b, frq, g in [(0.0, 2.6, (73.4, 110.0, 155.6), 0.06), (2.6, 11.3, (87.3, 130.8, 174.6), 0.045), (11.3, 25.5, (77.8, 116.5, 164.8), 0.065),
                     (25.5, 41.6, (73.4, 103.8, 146.8, 155.6), 0.07), (41.6, 51.4, (69.3, 103.8, 138.6, 146.8), 0.075), (51.4, END, (73.4, 110.0, 155.6), 0.06)]:
    put(pad(frq, b - a + 0.6, g), a, 1.0, bus=mus)
# ---- a narração por cima: os efeitos abaixam ~8 dB enquanto ele fala (ataque 30 ms, volta em 250 ms) e voltam cheios nas pausas ----
vo = load(os.path.join(ROOT, 'narracao', '26_narracao.mp3'))[:N, 0]; vo = np.pad(vo, (0, N - len(vo)))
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
