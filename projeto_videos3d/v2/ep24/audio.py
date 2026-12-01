"""Som do vídeo 24 (The Milkman's Watch, 69,0 s): cada efeito sai de um tempo da cena (teste_xavier/src/videos/relogio/f24.ts).
Antigo: vídeo 23 (os bastões de contagem, 68,2 s): cada efeito sai de um tempo da cena (teste_xavier/src/videos/bastoes/f23.ts).
Moinho de manhã, moedas na mão, a faca fazendo os cortes e rachando, o vento de outono "meses depois", os passos até Londres,
o eco do salão, o encaixe, os anos passando, a carroça na rampa, a pá na fornalha, o fogo no duto, o incêndio no rio e a brasa na água.
Saída: v2/ep23/out/sfx.wav, music.wav, sfx_events.json."""
import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 48000; END = 69.0; N = int(END * SR)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
S = os.path.join(ROOT, 'assets', 'sfx_cc0'); IA = os.path.join(ROOT, 'assets', 'sfx_ia'); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE); import plan as P
rng = np.random.default_rng(24)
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
# ---- ambiente: estação de 1853 (pássaros, a locomotiva parada chiando), o trem correndo, o silêncio da foto, a estação de 1883 ----
win = lambda a, b, fa=0.6, fb=0.8: np.clip((tg - a) / fa, 0, 1) * np.clip(1 - (tg - b) / fb, 0, 1)
sfx += loop(norm(ia('estacao_1853.mp3')), END) * win(-1, 17.5, 0.6, 1.5)[:, None] * 0.5
EV.append((0.0, 'ambiente: estação de 1853 de manhã, a locomotiva parada chiando'))
tr = loop(norm(ia('trem_correndo.mp3')), END) * (np.clip((tg - 17.0) / 2.5, 0, 1) * np.clip(1 - (tg - 35.32) / 0.04, 0, 1))[:, None]
sfx += tr * (0.35 + 0.25 * np.clip((tg - 25) / 9, 0, 1))[:, None]
EV.append((17.0, 'o trem correndo no trilho único (cresce até o encontro, corta seco no clarão)'))
sfx += lp(loop(norm(ia('estacao_1853.mp3')), END), 700) * win(35.6, 39.8, 0.6, 1.0)[:, None] * 0.18
EV.append((35.6, 'a foto: quase silêncio, só um vento abafado'))
sfx += loop(norm(ia('estacao_1883.mp3')), END) * win(46.4, 58.6, 1.0, 1.4)[:, None] * 0.42
EV.append((46.4, 'ambiente: plataforma de 1883 ao meio-dia, gente e a locomotiva chiando'))
# ---- o relógio de bolso: tique-taque de perto quando ele aparece ----
tk = norm(ia('relogio_bolso.mp3'))
for a, b, g in [(0.0, 4.6, 0.35), (21.9, 24.6, 0.3), (40.0, 44.2, 0.45), (65.2, END, 0.4)]: put(fade(loop(tk, b - a), 0.1, 0.4), a, g, tag=f'tique-taque do relógio de bolso ({a:.1f}–{b:.1f} s)')
put(norm(ia('corrente_relogio.mp3')), 3.6, 0.45, tag='a corrente passa da mão do leiteiro para a do condutor')
# ---- o trem 1 parte, os apitos, o encontro ----
put(fade(norm(ia('locomotiva_partida.mp3')), 0.05, 1.0), 15.0, 0.6, tag='a locomotiva parte (vapor dos cilindros, baforadas acelerando)')
ap = norm(ia('apito_vapor.mp3')); put(ap, 15.8, 0.45, tag='apito da partida'); put(lp(ap, 2500), 31.0, 0.35, tag='o apito do outro trem, lá longe')
put(norm(ia('apito_alarme.mp3')), 33.5, 0.55, tag='dois apitos de alarme e os freios')
fc = norm(ia('freio_choque.mp3')); fc = fade(fc[:int(1.6 * SR)], 0.02, 0.05); put(fc, 33.72, 0.55, tag='rodas travando (corta no clarão, antes do choque)')
put(norm(ia('camera_antiga.mp3')), 35.22, 0.6, tag='o "puf" do flash da câmera antiga = o clarão; vira foto')
put(norm(cc0('impacto_rock_hit_01.flac')), 35.32, 0.35, tag='baque abafado no clarão (sem mostrar o choque)')
# ---- 30 anos: o tempo passa; 1883: sino ao meio-dia, os ponteiros voltados, sino de novo ----
put(fade(norm(ia('tempo_passando.mp3')), 0.2, 0.6), 44.0, 0.5, tag='os 30 anos passando (o relógio acelera)')
sn = norm(ia('sino_estacao.mp3')); sn = fade(sn[:int(2.6 * SR)], 0.01, 0.6)
put(sn, 47.95, 0.5, tag='sino: o primeiro meio-dia'); put(sn, 56.0, 0.55, tag='sino: o segundo meio-dia')
put(norm(ia('relogio_ajuste.mp3')), 51.3, 0.55, tag='o chefe volta os ponteiros (catraca do relógio)')
put(fade(norm(ia('locomotiva_partida.mp3')), 0.05, 1.0), 57.6, 0.5, tag='o trem de 1883 parte')
put(fade(norm(ia('trem_passa.mp3')), 0.1, 0.8), 62.0, 0.6, tag='o trem passa pelos relógios e pelo astrônomo')
put(lp(ap, 3000), 64.4, 0.3, tag='apito curto ao passar')
for tw in (9.2, 16.2, 25.0, 40.2, 46.8, 58.6): put(sw(10), tw, 0.12)
EV.append((9.2, 'swishes nas travessias da câmera'))
# ---- trilha: pad de curiosidade (1853), escurece até o encontro, silêncio da foto, abre em 1883 ----
def pad(freqs, d, gg=0.06):
    t = np.arange(int(d * SR)) / SR; m = np.zeros_like(t)
    for f in freqs:
        for det in (-0.6, 0.6): m += np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6))
    m = lp(m, 1400) * gg / len(freqs); a = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.6)
    return np.stack([m * a, np.roll(m, 240) * a], 1)
for a, b, frq, g in [(0.0, 9.0, (146.8, 220.0, 293.7), 0.055), (9.0, 20.2, (164.8, 246.9, 329.6), 0.06), (20.2, 27.5, (146.8, 220.0, 277.2), 0.06),
                     (27.5, 35.2, (110.0, 164.8, 207.7, 233.1), 0.07), (36.2, 44.0, (98.0, 146.8, 185.0), 0.05), (44.0, 58.4, (174.6, 261.6, 349.2), 0.06),
                     (58.4, 66.4, (196.0, 293.7, 392.0), 0.06), (66.4, END, (146.8, 220.0, 293.7), 0.05)]:
    put(pad(frq, b - a + 0.6, g), a, 1.0, bus=mus)
# ---- a narração por cima: os efeitos abaixam ~8 dB enquanto ele fala (ataque 30 ms, volta em 250 ms) e voltam cheios nas pausas ----
vo = load(os.path.join(ROOT, 'narracao', '24_narracao.mp3'))[:N, 0]; vo = np.pad(vo, (0, N - len(vo)))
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
