"""Som da calibração C1 (NÃO POSTAR; espinho no volante, 60,67 s), pelas tomadas de teste_xavier/src/videos/calib/fC.ts (SHOTS)
e pelos tempos das palavras (narracao/C1_vozes/N1_palavras.json). Efeitos: assets/sfx_ia (gerar_C1.py e anteriores) e assets/sfx_cc0.
Um efeito em cada impacto (espinho brilhando, caixa na bancada, catraca, placar virando, espinho saindo, óculos).
Música: brincalhona (pizzicato em dó maior) na piada; tensa no primeiro dia (lá menor + coração na tensão); leve na cidade mudada;
relógio no placar; subida e silêncio de 1 s antes de "Ela nunca veio"; triunfal em fá maior no aplauso. Nível ~20 dB abaixo da voz."""
import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 48000; END = 1820 / 30; N = int(END * SR)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
S = os.path.join(ROOT, 'assets', 'sfx_cc0'); IA = os.path.join(ROOT, 'assets', 'sfx_ia'); OUT = os.environ.get('OUT_DIR', os.path.join(HERE, 'out')); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(101)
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
win = lambda a, b, fa=0.12, fb=0.12: np.clip((tg - a) / fa, 0, 1) * np.clip(1 - (tg - b) / fb, 0, 1)
def bed(x, w): global sfx; sfx += loop(norm(x), END) * w[:, None]

# ---- ambientes por lugar (rua / sala / oficina / dentro do carro) ----
rua = ia('cidade_ambiente.mp3')
bed(rua, 0.16 * win(0, 6.72, 0.02, 0.1) + 0.18 * win(28.75, 45.6, 0.1, 0.1) + 0.14 * win(56.15, END + 1, 0.1, 0.1))
EV.append((0.0, 'rua: cidade calma (carros devagar, pássaros, passos)'))
bed(ia('escritorio_ambiente.mp3'), 0.12 * (win(6.72, 17.2, 0.08, 0.08) + win(48.9, 52.2, 0.08, 0.05)))
EV.append((6.72, 'sala de reunião: ar-condicionado e relógio'))
bed(ia('oficina_ambiente.mp3'), 0.14 * (win(17.2, 23.3, 0.08, 0.1) + win(45.6, 48.9, 0.08, 0.08)))
EV.append((17.2, 'oficina: compressor longe, ferramenta tilintando'))
bed(ia('carro_interior.mp3'), 0.2 * (win(23.3, 28.75, 0.05, 0.1) + win(52.2, 56.15, 0.08, 0.1)))
EV.append((23.3, 'dentro do carro: motor baixo, rodando devagar'))
bed(ia('passaros_amanhecer.mp3'), 0.07 * win(40.3, 45.6, 0.4, 0.2))
# ---- um efeito em cada impacto ----
put(norm(cc0('whoosh_ar.flac')), 0.0, 0.35, tag='a câmera desce do alto da cidade')
put(norm(ia('espinho_brilho.mp3')), 2.75, 0.55, tag='o espinho aparece no volante (brilho)')
put(norm(ia('multidao_risada.mp3')), 4.85, 0.6, tag='a turma ri (plateia rindo 1)')
put(norm(ia('reuniao_risada.mp3')), 13.05, 0.55, tag='os colegas riem e batem na mesa (plateia rindo 2)')
nm = norm(ia('notas_mesa.mp3')); put(nm, 14.25, 0.45, tag='notas de dinheiro na mesa (a aposta)'); put(nm[int(0.3 * SR):], 15.3, 0.3)
put(norm(ia('caixa_bancada.mp3')), 18.2, 0.7, tag='a caixa de espinhos cai na bancada')
cat = norm(ia('catraca_parafuso.mp3')); put(cat, 19.3, 0.6, tag='catraca parafusando o espinho'); put(cat[int(0.4 * SR):], 20.4, 0.45)
put(norm(ia('espinho_brilho.mp3')), 21.55, 0.4, tag='o reflexo corre na lataria')
put(norm(cc0('swish_7.flac')), 23.15, 0.5, tag='a câmera atravessa o vidro')
put(norm(ia('espinho_brilho.mp3')), 24.6, 0.35, tag='"a ponta brilha"')
put(fade(norm(ia('bengala_passos.mp3')), 0.05, 0.3), 28.85, 0.45, tag='a velhinha com a bengala na faixa')
cp = norm(ia('carro_passa.mp3')); put(cp, 29.6, 0.3, tag='carros passando devagar'); put(cp, 33.9, 0.25)
put(fade(norm(ia('moto_passa.mp3')), 0.1, 0.4), 31.8, 0.5, tag='o entregador passa de moto')
put(fade(loop(norm(ia('seta_pisca.mp3')), 2.5), 0.02, 0.2), 34.4, 0.35, tag='o táxi dá seta')
fl = norm(ia('placar_vira.mp3'))
for tt, tag in [(42.62, 'placar: 1'), (44.3, 'placar: 10'), (44.92, 'placar: 30')]: put(fl, tt - 0.12, 0.65, tag=tag)
put(norm(ia('espinho_tira.mp3')), 46.8, 0.65, tag='o mecânico tira o espinho')
put(norm(ia('oculos_desliza.mp3')), 53.0, 0.6, tag='os óculos de sol descem')
put(fade(norm(ia('multidao_comemora.mp3')), 0.2, 0.8), 56.15, 0.55, tag='a cidade aplaude (vingança)')
put(fade(norm(cc0('aplausos.flac')), 0.4, 1.0), 57.4, 0.4)

# ---- música ----
def pad(freqs, d, gg=0.06, cut=1400):
    t = np.arange(int(d * SR)) / SR; m = np.zeros_like(t)
    for f in freqs:
        for det in (-0.6, 0.6): m += np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6))
    m = lp(m, cut) * gg / len(freqs); a = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.6)
    return np.stack([m * a, np.roll(m, 240) * a], 1)
def pluck(f, d=0.5):
    t = np.arange(int(d * SR)) / SR; x = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2 * f * t) + 0.15 * np.sin(2 * np.pi * 3 * f * t)) * np.exp(-t * 9)
    x *= np.minimum(1, t / 0.003); return np.stack([x, np.roll(x, 90)], 1)
def bell(f, d=2.2):
    t = np.arange(int(d * SR)) / SR; x = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2.01 * f * t) + 0.12 * np.sin(2 * np.pi * 3.0 * f * t)) * np.exp(-t * 2.2)
    x *= np.minimum(1, t / 0.005); return np.stack([x, np.roll(x, 120)], 1)
# 1) a piada (0–23,3 s): pizzicato saltitante em dó maior, 120 bpm
line = [261.6, 329.6, 392.0, 329.6, 293.7, 349.2, 440.0, 349.2, 261.6, 392.0, 523.3, 392.0, 246.9, 293.7, 392.0, 293.7]
for k, tt in enumerate(np.arange(0.1, 23.2, 0.25)):
    if k % 4 == 3 and k % 16 != 15: continue
    put(pluck(line[k % 16] * (0.5 if k % 2 else 1)), tt, 0.05 if k % 2 == 0 else 0.035, bus=mus)
for k, tt in enumerate(np.arange(0.1, 23.2, 1.0)): put(pluck([65.4, 98.0, 87.3, 98.0][k % 4], 0.9), tt, 0.09, bus=mus)
EV.append((0.0, 'música 1: pizzicato brincalhão em dó maior (a piada, a aposta, a oficina) até 23,3 s'))
# 2) o primeiro dia (23,3–28,75 s): pad tenso em lá menor
put(pad((55.0, 82.4, 110.0, 130.8, 164.8), 5.6, 0.07, 900), 23.25, 1.0, bus=mus)
EV.append((23.3, 'música 2: pad tenso em lá menor dentro do carro (com o coração da camada de tensão)'))
# 3) a cidade muda (28,75–40,3 s): sinos leves em sol maior, devagar
for k, tt in enumerate(np.arange(28.8, 40.2, 0.8)): put(bell([392.0, 493.9, 587.3, 493.9, 440.0, 392.0][k % 6], 1.6), tt, 0.03, bus=mus)
put(pad((98.0, 146.8, 196.0, 246.9), 11.6, 0.04), 28.7, 1.0, bus=mus)
EV.append((28.75, 'música 3: sinos leves em sol maior (a cidade devagar)'))
# 4) o placar e o dia 31 (40,3–48,9 s): pad que sobe, um sino a cada número
put(pad((87.3, 130.8, 174.6, 220.0), 8.7, 0.045), 40.25, 1.0, bus=mus)
for tt, f in [(42.62, 523.3), (44.3, 587.3), (44.92, 659.3)]: put(bell(f, 1.8), tt, 0.04, bus=mus)
EV.append((40.3, 'música 4: pad sustentado + um sino a cada número do placar'))
# 5) a espera (48,9–51,23 s): só a subida da camada de tensão; depois 1 s de silêncio antes de "Ela nunca veio"
put(pad((73.4, 110.0, 146.8), 2.4, 0.04, 700), 48.85, 1.0, bus=mus)
EV.append((51.23, 'PAUSA de 1 s antes de "Ela nunca veio": música e efeitos quase em silêncio'))
# 6) a virada até o fim (52,25 s em diante): triunfal em fá maior
put(pad((87.3, 130.8, 174.6, 220.0, 261.6), END - 52.2, 0.06), 52.2, 1.0, bus=mus)
for k, (tt, f) in enumerate([(52.3, 349.2), (53.4, 440.0), (54.5, 523.3), (56.2, 698.5), (57.3, 523.3), (58.5, 587.3), (59.6, 698.5)]): put(bell(f, 2.6), tt, 0.045, bus=mus)
EV.append((52.25, 'música 6: triunfal em fá maior (a virada e o aplauso); nada depois da última frase'))
sil = 1 - win(51.23, 52.2, 0.1, 0.08) * 0.85
sfx *= sil[:, None]; mus *= (1 - win(51.15, 52.2, 0.1, 0.05))[:, None]

# ---- a narração por cima: os efeitos abaixam ~8 dB enquanto ele fala ----
vo = load(os.path.join(ROOT, 'narracao', 'C1_narracao.mp3'))[:N, 0]; vo = np.pad(vo, (0, N - len(vo)))
hop = 480; env = np.array([np.sqrt(np.mean(vo[i:i + hop] ** 2)) for i in range(0, N, hop)]); envn = env / max(env.max(), 1e-9)
on = np.clip((20 * np.log10(envn + 1e-6) + 40) / 15, 0, 1)
sm = np.zeros_like(on); a_up, a_dn = np.exp(-hop / (0.03 * SR)), np.exp(-hop / (0.25 * SR))
for i in range(len(on)): sm[i] = on[i] + (sm[i - 1] - on[i]) * (a_up if on[i] > sm[i - 1] else a_dn) if i else on[i]
DUCK = 10 ** (-8 / 20); duck = np.repeat(1 - (1 - DUCK) * sm, hop)[:N]
sfx *= duck[:, None]
pk = max(np.abs(sfx).max(), 1e-9); sfx *= min(1.0, 0.89 / pk)
spk = np.repeat(on > 0.5, hop)[:N]
v_rms = np.sqrt(np.mean(vo[spk] ** 2)); m_rms = np.sqrt(np.mean(mus[spk, 0] ** 2)) * 0.55 * 0.62
mus *= (v_rms * 10 ** (-20 / 20)) / max(m_rms, 1e-12)
m_rms2 = np.sqrt(np.mean(mus[spk, 0] ** 2)) * 0.55 * 0.62
EV.append((0.0, f'música {20 * np.log10(m_rms2 / v_rms):.1f} dB em relação à voz (RMS nos trechos falados, antes do ducking do assemble)'))
assert np.abs(mus).max() < 1.0
wavfile.write(os.path.join(OUT, 'sfx.wav'), SR, (sfx * 32767).astype(np.int16))
wavfile.write(os.path.join(OUT, 'music.wav'), SR, (mus * 32767).astype(np.int16))
json.dump(sorted(EV), open(os.path.join(OUT, 'sfx_events.json'), 'w'), ensure_ascii=False, indent=0)
print('ok', len(EV), 'eventos', f'música {20 * np.log10(m_rms2 / v_rms):.1f} dB')
