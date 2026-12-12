"""Som do vídeo 27 (Vire à direita, 59,0 s): cada efeito sai de um tempo da cena (teste_xavier/src/videos/gps/f27.ts).
O carro por dentro (pneu e motor, pela velocidade) e por fora (a noite: grilos e vento no mato), os avisos do GPS, o recalcular,
a freada até a boca da estradinha, o sinal que some, o rádio chiando, o carro parado que acende os faróis, o zumbido do outdoor,
o coração na escolha. Saída: v2/ep27/out/."""
import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 48000; END = 59.0; N = int(END * SR)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
S = os.path.join(ROOT, 'assets', 'sfx_cc0'); IA = os.path.join(ROOT, 'assets', 'sfx_ia'); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE); import plan as P
rng = np.random.default_rng(27)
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
# ---- ambiente: dentro do carro (pneu e motor pela velocidade; parado, a marcha lenta) e fora (a noite), pela zona da câmera ----
win = lambda a, b, fa=0.3, fb=0.4: np.clip((tg - a) / fa, 0, 1) * np.clip(1 - (tg - b) / fb, 0, 1)
inside = np.clip(sum(win(a, b) for a, b in [(0, 2.9), (8.6, 15.9), (18.2, 20.1), (22.0, 24.9), (30.5, 33.3), (40.1, 42.6), (56.8, END + 1)]), 0, 1)
out = 1 - inside
v = np.where(tg < 23.4, 1.0, np.where(tg < 30.0, 1 - (tg - 23.4) / 6.6, 0.0))                          # velocidade / 86 km/h (f27.carSpeed)
idle = np.clip((tg - 28.5) / 1.5, 0, 1)
sfx += loop(norm(ia('carro_interior.mp3')), END) * (v * (0.12 + 0.42 * inside))[:, None]
sfx += loop(norm(ia('carro_externo.mp3')), END) * (v * 0.3 * out)[:, None]
sfx += loop(norm(ia('motor_marcha_lenta.mp3')), END) * (idle * (0.06 + 0.22 * inside))[:, None]
sfx += loop(norm(ia('noite_mato.mp3')), END) * (0.06 + 0.32 * out * (1 - 0.6 * v))[:, None]
EV.append((0.0, 'ambiente: o carro por dentro (pneu e motor pela velocidade; parado, a marcha lenta) e a noite lá fora (grilos, vento), pela zona da câmera'))
ga = norm(ia('gps_aviso.mp3'))
for ta, g in ((1.45, 0.45), (12.2, 0.45), (23.35, 0.45), (41.3, 0.65)): put(ga, ta, g, tag=f'aviso do GPS ({ta} s)')
put(norm(ia('recalculando.mp3')), 21.8, 0.5, tag='o GPS recalcula')
put(fade(norm(ia('freada.mp3')), 0.05, 0.5), 23.8, 0.55, tag='a freada até a boca da estradinha (para em 30 s)')
put(norm(ia('sinal_perdido.mp3')), 31.0, 0.5, tag='o sinal do celular some')
rc = norm(ia('radio_chiado.mp3')); put(fade(rc, 0.05, 0.6), 32.1, 0.5, tag='o rádio chia')
put(fade(loop(rc[int(2.5 * SR):], END - 37.2), 0.6, 1.0), 37.2, 0.07, tag='o chiado do rádio fica baixo até o fim')
put(fade(norm(ia('cascalho.mp3')), 0.05, 0.4), 37.45, 0.5, tag='você chega mais perto (cascalho)')
put(norm(ia('farol_acende.mp3')), 38.8, 0.75, tag='o carro parado acende os faróis')
bz = loop(norm(ia('outdoor_zumbido.mp3')), END); nb = np.clip(1 - np.abs(tg - 53.0) / 2.2, 0, 1) + 0.25 * win(33.3, 37.5)
sfx += bz * (0.4 * nb)[:, None]; EV.append((51.0, 'o zumbido e os estalos dos refletores do outdoor (mais forte perto dele)'))
put(fade(norm(ia('coracao.mp3')), 0.3, 0.6), 41.7, 0.55, tag='coração: vire agora'); put(fade(norm(ia('coracao.mp3')), 0.2, 0.8), 45.6, 0.45)
for tw in (2.9, 16.2, 20.5, 25.5, 33.5, 39.9, 42.9, 49.3, 52.3, 54.8, 57.1): put(sw(10), tw, 0.1)
EV.append((2.9, 'swishes nas travessias da câmera'))
# ---- trilha: pad grave e frio, sobe com a seta, mais tenso no carro parado e na escolha ----
def pad(freqs, d, gg=0.06):
    t = np.arange(int(d * SR)) / SR; m = np.zeros_like(t)
    for f in freqs:
        for det in (-0.6, 0.6): m += np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6))
    m = lp(m, 1400) * gg / len(freqs); a = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.6)
    return np.stack([m * a, np.roll(m, 240) * a], 1)
for a, b, frq, g in [(0.0, 3.6, (73.4, 110.0, 155.6), 0.06), (3.6, 12.1, (87.3, 130.8, 174.6), 0.045), (12.1, 21.8, (77.8, 116.5, 164.8), 0.065),
                     (21.8, 33.3, (73.4, 103.8, 146.8, 155.6), 0.07), (33.3, 49.0, (69.3, 103.8, 138.6, 146.8), 0.075), (49.0, END, (73.4, 110.0, 155.6), 0.06)]:
    put(pad(frq, b - a + 0.6, g), a, 1.0, bus=mus)
# ---- a narração por cima: os efeitos abaixam ~8 dB enquanto ele fala (ataque 30 ms, volta em 250 ms) e voltam cheios nas pausas ----
vo = load(os.path.join(ROOT, 'narracao', '27_narracao.mp3'))[:N, 0]; vo = np.pad(vo, (0, N - len(vo)))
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
