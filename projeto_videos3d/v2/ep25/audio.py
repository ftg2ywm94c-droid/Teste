"""Som do vídeo 25 (O alarme dos 5 mísseis, 61,5 s): cada efeito sai de um tempo da cena (teste_xavier/src/videos/petrov/f25.ts).
O bunker (ventilação, fluorescentes), a sirene do alarme, os bipes e o contador dos mísseis, o coração na dúvida, o radar vazio,
o fone, a órbita (silêncio grave e o brilho do sol), a pasta e o carimbo, e o alarme voltando no loop. Saída: v2/ep25/out/."""
import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 48000; END = 61.5; N = int(END * SR)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
S = os.path.join(ROOT, 'assets', 'sfx_cc0'); IA = os.path.join(ROOT, 'assets', 'sfx_ia'); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE); import plan as P
rng = np.random.default_rng(25)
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
# ---- ambiente: o bunker (some na órbita), o espaço na órbita ----
win = lambda a, b, fa=0.6, fb=0.8: np.clip((tg - a) / fa, 0, 1) * np.clip(1 - (tg - b) / fb, 0, 1)
bunk = loop(norm(ia('bunker_ambiente.mp3')), END)
sfx += bunk * (win(-1, 43.2, 0.5, 0.3) + win(46.0, END + 2, 0.3, 0.5))[:, None] * 0.45
EV.append((0.0, 'ambiente: o bunker (ventilação, fluorescentes, relés)'))
sfx += loop(norm(ia('espaco_ambiente.mp3')), END) * win(43.0, 46.1, 0.3, 0.3)[:, None] * 0.55
EV.append((43.0, 'a órbita: grave silencioso perto do satélite'))
# ---- o alarme: sirene do quadro 0 até ele relatar a falha (40,4 s) e de novo no fim (loop) ----
sr = loop(norm(ia('sirene_alarme.mp3')), END)
sfx += sr * (win(-1, 40.4, 0.2, 0.6) * (0.34 - 0.12 * np.clip((tg - 15) / 6, 0, 1)) + win(55.0, END + 2, 0.4, 0.5) * 0.3)[:, None]
EV.append((0.0, 'sirene do alarme (mais baixa durante a dúvida, some quando ele relata a falha; volta em 55 s)'))
bp = norm(ia('alerta_bipe.mp3')); put(bp, 0.05, 0.55, tag='bipes do computador: lançamento'); put(bp, 55.0, 0.45, tag='bipes de novo (loop)')
ck = norm(ia('contador_clique.mp3'))
for tc in (12.3, 12.9, 13.5, 14.06): put(ck, tc, 0.6, tag=f'o contador muda: mais um míssil ({tc} s)')
put(fade(norm(ia('coracao.mp3')), 0.3, 0.6), 22.9, 0.5, tag='coração: alguma coisa não bate'); put(fade(norm(ia('coracao.mp3')), 0.2, 0.6), 28.9, 0.6, tag='coração: você tem segundos')
rp = norm(ia('radar_varredura.mp3')); put(rp, 28.3, 0.5, tag='o radar em terra varre... vazio'); put(rp, 29.7, 0.4)
put(norm(ia('telefone_fone.mp3')), 37.3, 0.6, tag='ele tira o fone do gancho'); put(norm(ia('telefone_desliga.mp3')), 41.7, 0.55, tag='devolve o fone ao gancho')
put(norm(ia('brilho_sol.mp3')), 43.7, 0.5, tag='o brilho do sol nas nuvens')
put(norm(ia('papel_folhear.mp3')), 48.9, 0.45, tag='o diário de bordo'); put(norm(ia('pasta_fecha.mp3')), 50.6, 0.6, tag='a pasta fecha e o carimbo de SEGREDO')
for tw in (2.0, 9.6, 14.9, 27.9, 42.05, 46.0, 55.2): put(sw(10), tw, 0.12)   # v3: no meio das viradas novas
EV.append((2.8, 'swishes nas travessias da câmera'))
# ---- trilha: pad grave e tenso no alarme, abre na órbita, aliviado na bronca, tenso de novo no fim ----
def pad(freqs, d, gg=0.06):
    t = np.arange(int(d * SR)) / SR; m = np.zeros_like(t)
    for f in freqs:
        for det in (-0.6, 0.6): m += np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6))
    m = lp(m, 1400) * gg / len(freqs); a = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.6)
    return np.stack([m * a, np.roll(m, 240) * a], 1)
for a, b, frq, g in [(0.0, 11.3, (73.4, 110.0, 155.6), 0.06), (11.3, 22.9, (77.8, 116.5, 164.8), 0.065), (22.9, 36.7, (73.4, 103.8, 146.8, 155.6), 0.07),
                     (36.7, 43.0, (98.0, 146.8, 196.0), 0.05), (43.0, 46.2, (130.8, 196.0, 261.6, 329.6), 0.06), (46.2, 52.6, (110.0, 164.8, 220.0), 0.05),
                     (52.6, END, (73.4, 110.0, 155.6), 0.06)]:
    put(pad(frq, b - a + 0.6, g), a, 1.0, bus=mus)
# ---- a narração por cima: os efeitos abaixam ~8 dB enquanto ele fala (ataque 30 ms, volta em 250 ms) e voltam cheios nas pausas ----
vo = load(os.path.join(ROOT, 'narracao', '25_narracao.mp3'))[:N, 0]; vo = np.pad(vo, (0, N - len(vo)))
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
