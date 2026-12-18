"""Espinho (C1, NÃO POSTAR) · trilha sintetizada aqui (sem amostra de terceiros), 60,8 s, 48 kHz estéreo.
Duas partes, como pede o briefing: até ~30 s (a cidade batendo e rindo dele) um pizzicato teimoso em ré menor com contrabaixo;
de ~30 s em diante (o placar sobe, a cidade devagar) sinos e pad em ré maior, mais leve. Termina seca com a última palavra.
  python3 shorts/espinho/audio/musica.py   →  shorts/espinho/audio/musica.wav
"""
import os
import numpy as np
from scipy.io import wavfile

SR, END, VIRA = 48000, 60.8, 30.6
N = int(SR * END); mus = np.zeros((N, 2))
t_ = lambda d: np.arange(int(SR * d)) / SR
def env(n, a=0.005, r=0.3):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / r)
def put(x, t0, g, pan=0.0):
    i = int(t0 * SR); x = x[: max(0, N - i)]
    mus[i:i + len(x), 0] += x * g * (1 - pan) / 2 * 2 ** 0.5; mus[i:i + len(x), 1] += x * g * (1 + pan) / 2 * 2 ** 0.5
def pluck(f, d=0.35):
    t = t_(d); return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)) * env(len(t), 0.003, d / 4)
def bass(f, d=0.5):
    t = t_(d); return (np.sin(2 * np.pi * f * t) + 0.2 * np.sin(4 * np.pi * f * t)) * env(len(t), 0.01, d / 2.5)
def bell(f, d=1.6):
    t = t_(d); return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 3) + 0.25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 6)) * env(len(t), 0.002, d / 3)
def pad(fs, d, a=0.8):
    t = t_(d); x = sum(np.sin(2 * np.pi * f * t + k) + 0.3 * np.sin(2 * np.pi * f * 1.003 * t) for k, f in enumerate(fs))
    return x * np.minimum(1, t / a) * np.minimum(1, (d - t) / 0.6) / len(fs)

# parte 1: 0-30,6 s, 112 bpm, ré menor teimoso (pizzicato em colcheias, baixo nos tempos)
B = 60 / 112
DM = [293.7, 349.2, 440.0, 349.2, 293.7, 440.0, 392.0, 349.2]   # ré fá lá fá ré lá sol fá
GM = [293.7, 392.0, 466.2, 392.0, 293.7, 466.2, 440.0, 392.0]
t = 0.0; bar = 0
while t < VIRA - 4 * B:
    seq = GM if bar % 4 == 2 else DM
    for k, f in enumerate(seq): put(pluck(f), t + k * B / 2, 0.16, pan=-0.3 if k % 2 else 0.3)
    for k, f in enumerate([73.4, 73.4, 110.0, 73.4] if bar % 4 != 2 else [98.0, 98.0, 146.8, 98.0]): put(bass(f), t + k * B, 0.35)
    t += 4 * B; bar += 1
# a virada: um acorde parado de 1 s (o gole de café)
put(pad((146.8, 220.0, 293.7), 2.0), VIRA - 1.6, 0.12)
# parte 2: 30,6-60,8 s, ré maior leve: sinos e pad
T = VIRA
prog = [(146.8, 185.0, 220.0), (196.0, 246.9, 293.7), (220.0, 277.2, 329.6), (146.8, 185.0, 220.0)]
mel = [587.3, 659.3, 740.0, 880.0, 740.0, 659.3, 587.3, 659.3]
k = 0
while T < END - 2:
    put(pad(prog[k % 4], 4 * B * 2 + 0.3), T, 0.1)
    for j, f in enumerate(mel): put(bell(f if k % 2 == 0 else f * 0.89), T + j * B, 0.045, pan=0.25 if j % 2 else -0.25)
    for j in range(4): put(bass(prog[k % 4][0] / 2, 0.7), T + j * 2 * B, 0.22)
    T += 8 * B; k += 1
# fim seco: some em 0,4 s antes do último quadro
fade = np.ones(N); i0 = int((END - 0.6) * SR); fade[i0:] = np.linspace(1, 0, N - i0)
mus *= fade[:, None]; mus /= max(1e-9, np.abs(mus).max()) / 0.7
wavfile.write(os.path.join(os.path.dirname(os.path.abspath(__file__)), "musica.wav"), SR, (mus * 32767).astype(np.int16))
print("musica.wav", END, "s; virada em", VIRA, "s")
