"""Som do vídeo 23 (os bastões de contagem, 68,2 s): cada efeito sai de um tempo da cena (teste_xavier/src/videos/bastoes/f23.ts).
Moinho de manhã, moedas na mão, a faca fazendo os cortes e rachando, o vento de outono "meses depois", os passos até Londres,
o eco do salão, o encaixe, os anos passando, a carroça na rampa, a pá na fornalha, o fogo no duto, o incêndio no rio e a brasa na água.
Saída: v2/ep23/out/sfx.wav, music.wav, sfx_events.json."""
import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 48000; END = 68.2; N = int(END * SR)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
S = os.path.join(ROOT, 'assets', 'sfx_cc0'); IA = os.path.join(ROOT, 'assets', 'sfx_ia'); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE); import plan as P
rng = np.random.default_rng(23)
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
K = P.W; tg = np.arange(N) / SR
hpf = lambda x, f: sosfilt(sos('highpass', f), x, axis=0)
sw = lambda k: norm(cc0(f'swish_{k}.flac')); woo = norm(cc0('whoosh_ar.flac'))
# ---- ambiente: o moinho (roda e riacho) até a porta do salão; o eco do salão; o porão; o incêndio no rio ----
win = lambda a, b, fa=0.6, fb=0.8: np.clip((tg - a) / fa, 0, 1) * np.clip(1 - (tg - b) / fb, 0, 1)
sfx += hpf(loop(norm(ia('moinho_manha.mp3')), END), 200) * win(-1, 26.6, 0.6, 1.4)[:, None] * 0.5
EV.append((0.0, 'ambiente: moinho de manhã (roda e riacho) até entrar no salão'))
sfx += hpf(loop(norm(ia('vento_outono.mp3')), END), 150) * win(15.3, 17.6, 0.4, 0.8)[:, None] * 0.45
EV.append((15.3, 'vento de outono: as árvores mudam de cor ("meses depois")'))
sfx += loop(norm(ia('salao_eco.mp3')), END) * win(26.4, 47.5, 1.0, 1.5)[:, None] * 0.35
EV.append((26.4, 'eco do salão de pedra, pena no pergaminho'))
sfx += lp(loop(norm(ia('fogo_duto.mp3')), END), 900) * win(50.0, 56.0, 0.8, 0.6)[:, None] * 0.25
EV.append((50.0, 'a fornalha rugindo baixo no porão'))
sfx += loop(norm(ia('incendio_grande.mp3')), END) * np.clip((tg - 58.2) / 2.0, 0, 1)[:, None] * 0.55
EV.append((58.2, 'o incêndio: fogo grande, madeira estalando, multidão ao longe'))
# ---- moedas, faca, racha ----
put(norm(ia('moedas_mao.mp3')), 0.95, 0.55, tag='as moedas caindo na mão do cobrador')
put(norm(sw(4)), 4.6, 0.2, tag='ele tira o bastão do cinto')
put(norm(ia('faca_entalhe.mp3')), K['e_corte'] + 0.1, 0.6, tag='a faca faz os 10 cortes')
put(norm(ia('madeira_racha.mp3')), K['e_racha'] - 0.3, 0.65, tag='a faca racha o bastão de ponta a ponta')
put(norm(sw(7)), 13.15, 0.18, tag='uma metade para cada um')
# ---- passos: ele vai embora e volta; os dois andando até o Tesouro ----
pg = norm(ia('passos_grama.mp3')); put(pg[:int(1.2 * SR)], 14.9, 0.28, tag='passos do cobrador indo embora'); put(pg[:int(1.2 * SR)], 16.3, 0.3, tag='e voltando')
pc = norm(ia('passos_calcada.mp3')); put(fade(pc[:int(3.9 * SR)], 0.1, 0.5), 24.4, 0.32, tag='os dois andando até o Tesouro (terra, depois pedra)')
put(norm(sw(1)), 24.0, 0.16, tag='a metade sai do avental')
# ---- o salão: o encaixe e os anos passando ----
put(norm(ia('madeira_encaixe.mp3')), K['e_encaixou'] + 0.05, 0.7, tag='as duas metades encaixam')
put(fade(norm(ia('anos_passando.mp3')), 0.3, 0.6), K['e_seiscentos'] - 0.2, 0.4, tag='os anos passando (prateleiras enchendo)')
put(fade(norm(ia('carroca_rampa.mp3')), 0.2, 0.6), 45.8, 0.45, tag='a carroça descendo a rampa')
# ---- 1834: a pá, o fogo no duto, a brasa ----
fp = norm(ia('fornalha_pa.mp3')); put(fp, 52.3, 0.55, tag='a pá joga os bastões na fornalha'); put(fp[int(0.3 * SR):], 53.95, 0.45)
put(fade(norm(ia('fogo_duto.mp3')), 0.05, 0.4), K['e_dutos'] - 0.3, 0.7, tag='o fogo correndo pelo duto')
put(norm(cc0('impacto_rock_hit_01.flac')), 58.35, 0.3, tag='o fogo rompe o piso')
put(fade(norm(ia('brasa_agua.mp3')), 0.3, 0.6), 64.6, 0.5, tag='a brasa boiando no rio')
for tw in (25.9, 41.5, 48.4, 56.3, 60.6): put(sw(10), tw, 0.14)
EV.append((25.9, 'swishes nas travessias da câmera'))
# ---- trilha: pad de curiosidade (quintas, ar medieval), escurece em 1834, sobe no incêndio ----
def pad(freqs, d, gg=0.06):
    t = np.arange(int(d * SR)) / SR; m = np.zeros_like(t)
    for f in freqs:
        for det in (-0.6, 0.6): m += np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6))
    m = lp(m, 1400) * gg / len(freqs); a = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.6)
    return np.stack([m * a, np.roll(m, 240) * a], 1)
for a, b, frq, g in [(0.0, 15.5, (146.8, 220.0, 293.7), 0.06), (15.5, 25.8, (130.8, 196.0, 261.6, 311.1), 0.06), (25.8, 36.4, (146.8, 220.0, 293.7, 370.0), 0.065),
                     (36.4, 45.3, (164.8, 246.9, 329.6), 0.06), (45.3, 50.3, (110.0, 164.8, 220.0), 0.05), (50.3, 58.4, (98.0, 146.8, 196.0), 0.055),
                     (58.4, 64.9, (110.0, 164.8, 207.7, 220.0), 0.065), (64.9, END, (146.8, 220.0, 293.7), 0.05)]:
    put(pad(frq, b - a + 0.6, g), a, 1.0, bus=mus)
# ---- a narração por cima: os efeitos abaixam ~8 dB enquanto ele fala (ataque 30 ms, volta em 250 ms) e voltam cheios nas pausas ----
vo = load(os.path.join(ROOT, 'narracao', '23_narracao.mp3'))[:N, 0]; vo = np.pad(vo, (0, N - len(vo)))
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
