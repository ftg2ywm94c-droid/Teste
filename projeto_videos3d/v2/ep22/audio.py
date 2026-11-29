"""Som do vídeo 22 (O Exército Fantasma, 73 s): cada efeito sai de um tempo da cena (teste_xavier/src/videos/fantasma/f22.ts).
o arranco da chave, o tranco no pulso, a corrida (os seus passos e os dele, mais pesados), o chaveiro tremendo e raspando na fechadura,
o clique, a porta batendo, as 4 pancadas, o silêncio (o ambiente some), a vibração do celular, o interruptor do quarto e o rangido em cima.
Saída: v2/ep22/out/sfx.wav, music.wav, sfx_events.json."""
import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 48000; END = 73.0; N = int(END * SR)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
S = os.path.join(ROOT, 'assets', 'sfx_cc0'); IA = os.path.join(ROOT, 'assets', 'sfx_ia'); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE); import plan as P
rng = np.random.default_rng(22)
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
# ---- ambiente pela hora do dia: campo de manhã (dia) -> grilos (noite) -> pássaros de novo ao amanhecer (o loop emenda) ----
day = hpf(loop(norm(ia('campo_manha.mp3')), END), 300); night = loop(cc0('grilos_loop.flac'), END)
dk = np.clip(1 - (tg - 33.8) / 3.6, 0, 1) + np.clip((tg - 62.0) / 2.6, 0, 1); nk = 1 - np.clip(dk, 0, 1)
sfx += day * np.clip(dk, 0, 1)[:, None] * 0.55 + night * nk[:, None] * 0.12
EV.append((0.0, 'ambiente: campo de manhã até anoitecer (34–37 s), grilos de noite, pássaros de novo ao amanhecer (62–65 s)'))
for tw in (8.7, 14.9, 24.8, 46.0, 56.9, 70.3): put(sw(7), tw, 0.18)
EV.append((8.7, 'swishes nas travessias da câmera'))
# ---- o tanque murcho enchendo; a borracha rangendo quando os 4 levantam e quando põem no chão ----
put(fade(norm(ia('ar_enchendo.mp3')), 0.05, 0.4), K['e_ar'] - 0.3, 0.42, tag='compressor enchendo o tanque de borracha')
br = norm(ia('borracha_range.mp3')); put(br, K['e_levanta'], 0.5, tag='a borracha range: levantam'); put(br[int(0.8 * SR):], 31.0, 0.4, tag='põem no chão')
put(sw(4), K['e_fortes'] - 0.1, 0.2, tag='o "muque"')
# ---- de noite: o motor do caminhão e o som de tanques saindo do alto-falante; o rádio na barraca ----
mk = np.clip((tg - 36.3) / 0.6, 0, 1) * np.clip(1 - (tg - 45.4) / 1.2, 0, 1)
sfx += lp(loop(norm(ia('caminhao_motor.mp3')), END), 1800) * mk[:, None] * 0.22
lk = np.clip((tg - 37.0) / 0.4, 0, 1) * np.clip(1 - (tg - 41.8) / 0.9, 0, 1) + 0.35 * np.clip((tg - 41.8) / 0.1, 0, 1) * np.clip(1 - (tg - 45.6) / 0.8, 0, 1)
sfx += loop(norm(ia('tanques_alto_falante.mp3')), END) * np.clip(lk, 0, 1)[:, None] * 0.34
EV.append((36.8, 'motor do caminhão + som gravado de tanques no alto-falante (abafa dentro da barraca)'))
put(fade(hpf(norm(ia('radio_morse.mp3')), 400), 0.1, 0.5), 41.9, 0.26, tag='rádio: estática e morse')
# ---- o Reno de noite; o brilho dos binóculos; a ponte ----
rk = np.clip((tg - 45.8) / 1.2, 0, 1) * np.clip(1 - (tg - 63.4) / 1.2, 0, 1)
sfx += hpf(loop(norm(ia('rio_noite.mp3')), END), 150) * rk[:, None] * 0.5
md = norm(ia('medalha_brilho.mp3'))
for tg_ in (54.35, 55.55): put(hpf(md, 2500), tg_, 0.08)
EV.append((54.35, 'dois brilhos bem baixos nas lentes dos binóculos'))
pk2 = np.clip((tg - 57.0) / 1.0, 0, 1) * np.clip(1 - (tg - 63.2) / 1.0, 0, 1)
sfx += loop(norm(ia('ponte_passos.mp3')), END) * pk2[:, None] * 0.3
EV.append((57.0, 'passos na ponte de barcos'))
# ---- 2024: a medalha e aplausos baixos ----
put(md, 65.3, 0.3, tag='medalha (brilho)'); put(fade(norm(cc0('aplausos.flac')), 0.6, 1.2)[:int(4.6 * SR)], 64.6, 0.16, tag='aplausos baixos')
# ---- trilha: pad de curiosidade (maior), escurece na noite, abre no amanhecer ----
def pad(freqs, d, gg=0.06):
    t = np.arange(int(d * SR)) / SR; m = np.zeros_like(t)
    for f in freqs:
        for det in (-0.6, 0.6): m += np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6))
    m = lp(m, 1400) * gg / len(freqs); a = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.6)
    return np.stack([m * a, np.roll(m, 240) * a], 1)
for a, b, frq, g in [(0.0, 9.0, (130.8, 164.8, 196.0, 261.6), 0.06), (9.0, 18.0, (146.8, 185.0, 220.0, 293.7), 0.06), (18.0, 25.0, (174.6, 220.0, 261.6, 349.2), 0.065),
                     (25.0, 36.5, (196.0, 246.9, 293.7, 392.0), 0.065), (36.5, 46.0, (110.0, 130.8, 164.8, 220.0), 0.05), (46.0, 56.5, (98.0, 116.5, 146.8, 196.0), 0.05),
                     (56.5, 63.5, (110.0, 138.6, 164.8, 220.0), 0.055), (63.5, END, (130.8, 164.8, 196.0, 261.6), 0.06)]:
    put(pad(frq, b - a + 0.6, g), a, 1.0, bus=mus)
# ---- a narração por cima: os efeitos abaixam ~8 dB enquanto ele fala (ataque 30 ms, volta em 250 ms) e voltam cheios nas pausas ----
vo = load(os.path.join(ROOT, 'narracao', '22_narracao.mp3'))[:N, 0]; vo = np.pad(vo, (0, N - len(vo)))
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
