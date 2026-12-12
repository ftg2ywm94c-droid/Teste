"""Som do vídeo 32 (O Pix que voltou duas vezes, 61,7 s), pelas cenas de teste_xavier/src/videos/pix/f32.ts (SHOTS32, MSG_T, buzzAt, flyAt)
e pelos tempos das palavras (narracao/32_vozes/N1_palavras.json). Ambiente: quarto de manhã com pássaros (0–13,7 s), rua (13,7–28,05 s),
quarto à noite com grilos (28,05–36,55 s), quarto de dia frio e quieto (36,55–48 s), quarto com sol quente (48 s–fim).
Vibração do celular em cada tremor de buzzAt, toque de notificação a cada balão, passos na rua, whoosh das notas (flyAt).
Efeitos já existentes (assets/sfx_cc0 e assets/sfx_ia). Saída: v2/ep32/out/.
(cabeçalho herdado do vídeo 31:) (O homem atingido por um raio 7 vezes, 61,4 s), pelas cenas de teste_xavier/src/videos/raio/f31.ts (SHOTS31, BOLTS31)
e pelos tempos das palavras (narracao/31_vozes/N1_palavras.json). Ambiente por cenário: tempestade (cena 1), mirante com sol (2), trilha
com a chuva chegando (3), tempestade (4–7, 9), guarita por dentro (8a), céu nublado (8b–8c), lago (10–11), pôr do sol (12).
Trovão (estalo + ronco) em cada raio de BOLTS31, sintetizado; o resto vem de efeitos já existentes (assets/sfx_cc0 e assets/sfx_ia).
Saída: v2/ep31/out/."""

import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 48000; END = 1851 / 30; N = int(END * SR)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
S = os.path.join(ROOT, 'assets', 'sfx_cc0'); IA = os.path.join(ROOT, 'assets', 'sfx_ia'); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE); import plan as P
rng = np.random.default_rng(32)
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


win = lambda a, b, fa=0.12, fb=0.12: np.clip((tg - a) / fa, 0, 1) * np.clip(1 - (tg - b) / fb, 0, 1)
campo = loop(norm(ia('campo_manha.mp3')), END); praca = loop(norm(ia('praca_tarde.mp3')), END); grilos = loop(norm(cc0('grilos_loop.flac')), END)
gel = loop(norm(cc0('geladeira_loop.flac')), END)
sfx += campo * (0.22 * win(0, 13.7, 0.3, 0.1) + 0.16 * win(48.0, END + 1, 0.6, 0.3))[:, None]
sfx += praca * (0.3 * win(13.7, 28.05, 0.1, 0.1))[:, None]
sfx += grilos * (0.2 * win(28.05, 36.55, 0.2, 0.1))[:, None]
sfx += lp(gel, 400) * (0.12 * win(36.55, 48.0, 0.1, 0.4))[:, None]
EV.append((0.0, 'ambiente: pássaros de manhã no quarto, rua do bairro, grilos à noite, quarto quieto de dia, pássaros de novo no sol'))
vib = norm(ia('celular_vibra.mp3'))
BUZZ = [(0.4, 1.5), (2.0, 2.9), (10.7, 11.2), (14.0, 14.4), (15.1, 15.5), (16.25, 16.7), (19.75, 20.0), (20.35, 20.6), (20.95, 21.2), (21.45, 21.8), (32.6, 33.2), (39.0, 39.5), (42.09, 42.5)]
for a, b in BUZZ: put(fade(loop(vib, b - a + 0.1), 0.01, 0.06), a, 0.5)
EV.append((0.4, 'vibração do celular em cada tremor (f32.buzzAt)'))
notif = norm(ia('notificacao.mp3'))
for t_ in (0.4, 10.7, 14.0, 15.1, 16.25, 17.3, 19.75, 20.35, 20.95, 21.45): put(notif, t_, 0.4)
EV.append((10.7, 'toque de notificação a cada mensagem (f32.MSG_T)'))
pc = norm(ia('passos_calcada.mp3'))
put(fade(loop(pc, 8.1), 0.1, 0.4), 13.7, 0.35, tag='passos na calçada (13,7–21,8 s)')
put(norm(ia('botao_clique.mp3')), 27.0, 0.5, tag='o polegar confirma o Pix'); put(norm(ia('mensagem_enviada.mp3')), 27.25, 0.45, tag='Pix enviado')
put(fade(norm(ia('rangido_assoalho.mp3'))[:int(1.2 * SR)], 0.05, 0.3), 28.3, 0.15, tag='a cama à noite')
put(norm(ia('lampada_pisca.mp3'))[:int(0.8 * SR)], 32.55, 0.25, tag='o celular acende sozinho')
put(norm(ia('nota_suspense.mp3')), 35.2, 0.3, tag='a sombra escolhe a sua chave')
put(norm(ia('alerta_bipe.mp3')), 38.95, 0.35, tag='o débito na tela')
put(norm(ia('pop_cartao.mp3')), 46.0, 0.4, tag='contestação aceita')
for t_ in (48.25, 50.15): put(woo, t_, 0.4)
put(norm(ia('moedas_mao.mp3'))[:int(1.0 * SR)], 50.3, 0.3)
EV.append((48.25, 'whoosh das duas notas voando até a sombra, moedas no 2×'))
put(norm(ia('medalha_brilho.mp3')), 51.5, 0.3, tag='o botão Devolver acende')

def pad(freqs, d, gg=0.06):
    t = np.arange(int(d * SR)) / SR; m = np.zeros_like(t)
    for f in freqs:
        for det in (-0.6, 0.6): m += np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6))
    m = lp(m, 1400) * gg / len(freqs); a = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.6)
    return np.stack([m * a, np.roll(m, 240) * a], 1)
for a, b, frq, g in [(0.0, 13.7, (98.0, 146.8, 196.0), 0.04), (13.7, 28.05, (92.5, 138.6, 185.0), 0.045), (28.05, 35.75, (82.4, 123.5, 164.8), 0.05),
                     (36.8, 48.0, (77.8, 116.5, 155.6), 0.055), (48.0, 59.3, (73.4, 110.0, 146.8), 0.06)]:
    put(pad(frq, b - a + 0.6, g), a, 1.0, bus=mus)
# ---- a narração por cima: os efeitos abaixam ~8 dB enquanto ele fala (ataque 30 ms, volta em 250 ms) e voltam cheios nas pausas ----
vo = load(os.path.join(ROOT, 'narracao', '32_narracao.mp3'))[:N, 0]; vo = np.pad(vo, (0, N - len(vo)))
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
