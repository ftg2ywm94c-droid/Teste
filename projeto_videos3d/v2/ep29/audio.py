"""Som do vídeo 29 (Seu motorista chegou, 62,1 s), pelo storyboard (roteiros/29_storyboard.md) e pelos tempos das palavras
(narracao/29_vozes/N2_palavras.json). Dentro do carro: motor/rodagem; fora: a festa abafada, a rua, o posto. Clique no gancho, o farol
piscando 2x, o tique no "Agora", o teclado e o envio, as travas, a vibração, a nota grave na virada, o acelerar, os 3 pops dos cartões,
o posto + freada, o prata passando, a trava subindo, a porta, os passos, a respiração, a notificação e o farol 2x no fim. Saída: v2/ep29/out/."""

import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 48000; END = 1864 / 30; N = int(END * SR)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
S = os.path.join(ROOT, 'assets', 'sfx_cc0'); IA = os.path.join(ROOT, 'assets', 'sfx_ia'); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE); import plan as P
rng = np.random.default_rng(29)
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
# ---- zonas da câmera (f29.CUTS29): fora do carro em 3,5–8,7 / 20,6–22,6 / 34,6–36,2 / 43,0–48,7 / 50,0 até o fim ----
win = lambda a, b, fa=0.08, fb=0.08: np.clip((tg - a) / fa, 0, 1) * np.clip(1 - (tg - b) / fb, 0, 1)
out = np.clip(win(3.5, 8.7) + win(20.6, 22.6) + win(34.6, 36.2) + win(43.0, 48.7) + win(50.0, END + 1), 0, 1); inside = 1 - out
moving = np.clip((tg - 8.6) / 1.2, 0, 1) * np.clip(1 - (tg - 48.2) / 0.8, 0, 1)        # o carro anda de ~9 s até parar no posto (~48,8 s)
party = loop(norm(ia('festa_abafada.mp3')), END) * (np.clip(1 - (tg - 9.5) / 2.0, 0, 1))[:, None]
sfx += lp(party, 900) * (0.22 * inside)[:, None] + party * (0.5 * out)[:, None]
sfx += loop(norm(ia('motor_marcha_lenta.mp3')), END) * (0.18 * inside * (1 - moving) * (tg < 50))[:, None]
sfx += loop(norm(ia('carro_interior.mp3')), END) * (0.32 * inside * moving)[:, None]
sfx += loop(norm(ia('carro_externo.mp3')), END) * (0.45 * out * moving)[:, None]
sfx += loop(norm(ia('posto_ambiente.mp3')), END) * (np.clip((tg - 43.0) / 0.4, 0, 1) * (0.35 * out + 0.12 * inside))[:, None]
EV.append((0.0, 'ambiente pela zona da câmera: festa abafada (dentro) / aberta (fora), motor parado, rodagem dentro e fora, posto'))
put(fade(norm(cc0('clique_3.flac')), 0.0, 0.05), 2.5, 0.5, tag='clique no gancho')
fa = norm(ia('farol_acende.mp3'))
for t_ in (7.68, 8.0, 56.88, 57.2): put(fade(fa, 0.0, 0.15)[:int(0.35 * SR)], t_, 0.4)
EV.append((7.68, 'o farol do prata piscando 2x (e de novo no fim, 56,9 s)'))
put(fade(norm(ia('carro_interior.mp3'))[:int(2.0 * SR)], 0.3, 0.8), 9.2, 0.35, tag='o carro arranca')
put(norm(ia('tique.mp3')), 18.63, 0.6, tag='tique no "Agora"')
put(fade(norm(ia('teclado_celular.mp3')), 0.02, 0.1)[:int(0.85 * SR)], 19.35, 0.45, tag='teclado do celular')
put(norm(ia('mensagem_enviada.mp3')), 20.17, 0.5, tag='mensagem enviada (whoosh)')
for tw in (3.5, 20.6, 34.6, 43.0, 50.0): put(sw(10), tw - 0.12, 0.12)
EV.append((3.5, 'swishes nos cortes para fora do carro'))
put(norm(ia('trava_carro.mp3')), 22.63, 0.85, tag='as travas descem')
vb = norm(ia('celular_vibra.mp3')); put(fade(vb, 0.01, 0.2)[:int(1.0 * SR)], 24.0, 0.6, tag='o celular vibra'); put(fade(vb, 0.01, 0.2)[:int(1.0 * SR)], 52.15, 0.6, tag='vibra de novo')
ns = norm(ia('nota_suspense.mp3')); put(fade(ns, 0.3, 1.0), 27.1, 0.55, tag='nota grave: o prata colado, de farol apagado'); put(fade(ns, 0.4, 1.2), 32.9, 0.4, tag='nota grave: "Não olha pra trás"')
put(fade(norm(ia('acelera_motor.mp3')), 0.05, 0.6), 34.55, 0.75, tag='ele acelera')
pp = norm(ia('pop_cartao.mp3'))
for t_ in (38.75, 39.33, 40.47): put(pp, t_, 0.5)
EV.append((38.75, '3 pops: nome, festa, rua'))
put(fade(norm(ia('carro_passa.mp3')), 0.05, 0.5), 47.3, 0.6, tag='o prata passa reto')
put(fade(norm(ia('freada.mp3')), 0.02, 0.5), 48.0, 0.45, tag='freada no posto')
put(norm(ia('destrava_carro.mp3')), 49.39, 0.8, tag='a trava sobe')
put(fade(norm(ia('porta_abre.mp3')), 0.01, 0.3), 50.15, 0.55, tag='a porta abre')
put(fade(norm(ia('passos_calcada.mp3'))[:int(1.2 * SR)], 0.02, 0.3), 50.35, 0.45, tag='os passos na calçada')
put(fade(norm(ia('respira.mp3')), 0.05, 0.4), 50.95, 0.5, tag='respira')
put(norm(ia('notificacao.mp3')), 53.85, 0.55, tag='ping: seu motorista chegou')
# ---- trilha: pad grave e frio; sobe no dilema e na perseguição, abre no posto, fecha no fim ----
def pad(freqs, d, gg=0.06):
    t = np.arange(int(d * SR)) / SR; m = np.zeros_like(t)
    for f in freqs:
        for det in (-0.6, 0.6): m += np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6))
    m = lp(m, 1400) * gg / len(freqs); a = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.6)
    return np.stack([m * a, np.roll(m, 240) * a], 1)
for a, b, frq, g in [(0.0, 12.0, (73.4, 110.0, 155.6), 0.05), (12.0, 19.3, (69.3, 103.8, 146.8), 0.06), (19.3, 27.1, (65.4, 98.0, 138.6), 0.06),
                     (27.1, 36.3, (73.4, 103.8, 146.8, 155.6), 0.075), (36.3, 43.0, (69.3, 103.8, 138.6), 0.065), (44.1, 54.9, (87.3, 130.8, 174.6), 0.05),
                     (54.9, END, (69.3, 103.8, 146.8, 155.6), 0.07)]:
    put(pad(frq, b - a + 0.6, g), a, 1.0, bus=mus)
# ---- a narração por cima: os efeitos abaixam ~8 dB enquanto ele fala (ataque 30 ms, volta em 250 ms) e voltam cheios nas pausas ----
vo = load(os.path.join(ROOT, 'narracao', '29_narracao.mp3'))[:N, 0]; vo = np.pad(vo, (0, N - len(vo)))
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
