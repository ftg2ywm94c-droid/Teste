"""Mix de Ele pagou caro pra perder (adaptada da mix da vila) (do Claude, fora da engine): voz já gerada na frente, efeitos sintetizados
um a um (cada ocorrência com semente própria: nenhum efeito repetido idêntico), música pizzicato ~25 LU abaixo da voz,
programa final a -14 LUFS integrado com pico verdadeiro <= -1 dBTP.

Uso: python sfx_mix.py <história>   ->  out/mix.wav, out/efeitos.md, out/loudness.json
"""

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.io.wavfile import write
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfilt

SR = 48000
LENGTH = 60.2
story = Path(sys.argv[1])
OUT = story / "out"
N = int(LENGTH * SR)
EVENTS = []  # (t, dur, stem, nome, descrição)


# ------------------------------------------------------------------ tools
def clock(sec):
    return np.arange(int(SR * sec)) / SR


def noise(n, seed):
    return np.random.default_rng(seed).normal(size=n)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], fs=SR, btype="band", output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, fs=SR, btype="low", output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, fs=SR, btype="high", output="sos"), x)


def norm(x):
    p = np.max(np.abs(x)) or 1.0
    return x / p


def env(t, a, d):
    return (1 - np.exp(-t / max(a, 1e-4))) * np.exp(-t / d)


def tone(t, f):
    return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, t.shape)) / SR)


stems = {k: np.zeros((N, 2)) for k in ("sfx", "amb", "music")}


def put(stem, at, x, db, pan=0.0, name=None, desc=None):
    x = np.asarray(x, float)
    if x.ndim == 1:
        g = 10 ** (db / 20)
        x = np.stack([x * g * np.sqrt(0.5 * (1 - pan)), x * g * np.sqrt(0.5 * (1 + pan))], 1)
    else:
        x = x * 10 ** (db / 20)
    i = int(at * SR)
    if i >= N:
        return
    j = min(N, i + len(x))
    stems[stem][i:j] += x[: j - i]
    if name:
        EVENTS.append((round(at, 2), round(len(x) / SR, 2), stem, name, desc or ""))


def echo(x, taps, cutoff=1800):
    out = np.concatenate([x, np.zeros(int(SR * (max(d for d, _ in taps) + 0.5)))])
    for d, g in taps:
        i = int(d * SR)
        out[i:i + len(x)] += lp(x, cutoff) * g
    return out


# ------------------------------------------------------------------ effect generators (seed = variation)
def boom(seed, dur=2.6, f0=62, f1=32, dark=900):
    t = clock(dur)
    body = tone(t, f1 + (f0 - f1) * np.exp(-t * 6)) * env(t, 0.004, 0.55)
    burst = lp(noise(len(t), seed), dark) * env(t, 0.002, 0.18)
    crack = hp(noise(len(t), seed + 1), 2500) * env(t, 0.0005, 0.02)
    return norm(1.0 * body + 0.8 * norm(burst) + 0.25 * norm(crack))


def whistle(seed, dur):
    t = clock(dur)
    u = t / dur
    f = 1500 - 820 * u + 18 * np.sin(2 * np.pi * 6.5 * t)
    a = np.sin(np.pi * np.clip(u * 1.1, 0, 1)) ** 0.7
    air = bp(noise(len(t), seed), 900, 3200) * 0.25
    return norm((tone(t, f) * 0.6 + norm(air) * 0.4) * a)


def thud(seed, dur=0.9, cut=260, f=70):
    t = clock(dur)
    return norm(lp(noise(len(t), seed), cut, 4) * env(t, 0.003, 0.12) + 0.8 * tone(t, f * (1 + 0.4 * np.exp(-t * 20))) * env(t, 0.002, 0.16))


def rumble(seed, dur=2.2, peak=0.35):
    t = clock(dur)
    e = np.interp(t / dur, [0, peak, 1], [0, 1, 0]) ** 1.2
    x = 0.9 * norm(bp(noise(len(t), seed), 30, 110)) + 0.45 * norm(bp(noise(len(t), seed + 3), 110, 380))
    return norm(x * e * (1 + 0.3 * np.sin(2 * np.pi * 3.1 * t)))


def wind(seed, dur, lo=140, hi=900, gust=0.12):
    t = clock(dur)
    lfo = 0.65 + 0.35 * np.sin(2 * np.pi * gust * t + seed) * np.sin(2 * np.pi * gust * 0.37 * t + 2 * seed)
    x = norm(bp(noise(len(t), seed), lo, hi)) * lfo
    fade = np.minimum(1, np.minimum(t / 0.6, (dur - t) / 0.6))
    return x * fade


def crunch(seed, dur=0.16, bright=1.0):
    rng = np.random.default_rng(seed)
    t = clock(dur)
    x = np.zeros(len(t))
    for _ in range(rng.integers(5, 10)):  # granular crunch: packed snow compressing
        i = rng.integers(0, int(len(t) * 0.7))
        g = rng.uniform(0.3, 1.0)
        n = rng.integers(60, 400)
        x[i:i + n] += noise(n, rng.integers(1e9))[: len(x[i:i + n])] * g
    x = bp(x, 500 * bright, min(9000, 6000 * bright))
    return norm(x * env(t, 0.003, dur * 0.45))


def knock(seed, f=330, dur=0.25):
    rng = np.random.default_rng(seed)
    t = clock(dur)
    ff = f * rng.uniform(0.9, 1.1)
    x = tone(t, ff) * env(t, 0.001, 0.05) + 0.6 * tone(t, ff * 2.7) * env(t, 0.001, 0.025)
    x += 0.5 * bp(noise(len(t), seed), 800, 3000) * env(t, 0.0005, 0.008)
    return norm(x)


def bell(seed, dur=3.5, f=520, muffle=None, decay=1.6):
    t = clock(dur)
    rng = np.random.default_rng(seed)
    x = np.zeros(len(t))
    for r, g, d in ((0.5, 0.5, 1.4), (1.0, 1.0, 1.0), (1.19, 0.6, 0.7), (1.5, 0.45, 0.6), (2.0, 0.4, 0.5), (2.74, 0.25, 0.3)):
        x += g * tone(t, f * r * rng.uniform(0.995, 1.005)) * env(t, 0.002, decay * d)
    x = norm(x)
    if muffle:  # wrapped in wool: dull, short, thuddy
        x = lp(x, muffle, 4) * np.exp(-t * 3.5)
        x = norm(x + 0.5 * thud(seed + 9, dur, 300, f / 4))
    return x


def creak(seed, dur=0.6, f0=180, f1=260):
    t = clock(dur)
    rng = np.random.default_rng(seed)
    f = f0 + (f1 - f0) * (t / dur) + 25 * np.sin(2 * np.pi * rng.uniform(5, 9) * t)
    saw = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (rng.random(len(t)) > 0.15)  # stick-slip
    return norm(bp(saw, 300, 2500) * np.sin(np.pi * t / dur) ** 0.8)


def hammer(seed):
    t = clock(0.45)
    x = tone(t, 190 * np.random.default_rng(seed).uniform(0.92, 1.08)) * env(t, 0.0005, 0.06)
    x += 0.7 * bp(noise(len(t), seed), 1200, 6000) * env(t, 0.0003, 0.01) + 0.4 * tone(t, 1340) * env(t, 0.001, 0.09)
    return norm(x)


def power_down(seed, dur=1.3):
    t = clock(dur)
    f = 60 + 200 * np.exp(-t * 2.6)
    x = tone(t, f) * 0.7 + 0.3 * tone(t, 2 * f) + 0.15 * norm(bp(noise(len(t), seed), 200, 1200))
    x = x * np.exp(-t * 1.5)
    x[-int(0.15 * SR):] *= np.linspace(1, 0, int(0.15 * SR))
    click = np.zeros(len(t))
    click[: int(0.2 * SR)] = knock(seed + 1, 120, 0.2)[: int(0.2 * SR)] * 0.6
    return norm(x + np.roll(click, int(0.95 * SR)))


def ski(seed, dur):
    t = clock(dur)
    sw = 0.6 + 0.4 * np.sin(2 * np.pi * 0.9 * t + seed) ** 2  # rhythmic carving, never a braking scrape
    x = norm(bp(noise(len(t), seed), 900, 5200)) * 0.7 + 0.3 * norm(bp(noise(len(t), seed + 1), 300, 900))
    return x * sw * np.minimum(1, np.minimum(t / 0.3, (dur - t) / 0.3))


def crackle(seed, dur, density=18, snap=False):
    rng = np.random.default_rng(seed)
    t = clock(dur)
    x = np.zeros(len(t))
    for _ in range(int(density * dur)):
        i = rng.integers(0, len(t) - 2000)
        k = knock(rng.integers(1e9), rng.uniform(600, 1800) if not snap else rng.uniform(250, 700), 0.04)
        x[i:i + len(k)] += k * rng.uniform(0.2, 1.0)
    return norm(x)


def motor(seed, dur, f=34):
    t = clock(dur)
    ff = f * (1 + 0.04 * np.sin(2 * np.pi * 0.7 * t))
    x = sum(tone(t, ff * h) / h ** 1.2 for h in range(1, 9))
    x = lp(x, 500) + 0.2 * norm(bp(noise(len(t), seed), 80, 400))
    return norm(x) * np.minimum(1, np.minimum(t / 0.25, (dur - t) / 0.3))


def starter(seed):
    t = clock(1.0)
    pulses = (np.sin(2 * np.pi * 11 * t) > 0.3) * (t < 0.6)
    x = norm(bp(noise(len(t), seed), 150, 1500)) * pulses * 0.6
    return norm(x + np.where(t > 0.55, motor(seed + 1, 1.0, 40), 0) * np.clip((t - 0.55) / 0.1, 0, 1))


def door(seed):
    t = clock(0.5)
    return norm(thud(seed, 0.5, 400, 90) + 0.4 * knock(seed + 1, 900, 0.5) * (t < 0.06))


def squeal(seed, dur=0.7):
    t = clock(dur)
    x = tone(t, 2300 + 150 * np.sin(2 * np.pi * 7 * t)) * 0.4 + norm(bp(noise(len(t), seed), 700, 4000)) * 0.6
    return norm(x * env(t, 0.01, dur * 0.5))


def scrape(seed, dur):
    t = clock(dur)
    x = norm(bp(noise(len(t), seed), 250, 1800)) * (0.5 + 0.5 * np.clip(t / dur, 0, 1))
    return x * np.minimum(1, (dur - t) / 0.05)


def wiper(seed):
    t = clock(0.28)
    f = 950 + 380 * np.sin(np.pi * t / 0.28)
    x = tone(t, f) * (np.random.default_rng(seed).random(len(t)) > 0.3) * np.sin(np.pi * t / 0.28)
    return norm(bp(x, 600, 3000) + 0.3 * knock(seed, 140, 0.28))


def avalanche(seed, dur):
    t = clock(dur)
    u = t / dur
    e = np.clip(u / 0.85, 0, 1) ** 1.6
    x = 1.0 * norm(bp(noise(len(t), seed), 22, 90, 3)) + 0.7 * norm(bp(noise(len(t), seed + 1), 90, 400))
    x += 0.35 * norm(bp(noise(len(t), seed + 2), 400, 2500)) * (0.4 + 0.6 * u)
    x += 0.6 * tone(t, 33 + 4 * np.sin(2 * np.pi * 0.3 * t))  # sub that swallows the hotel
    x = norm(x * e * (1 + 0.25 * np.sin(2 * np.pi * 4.3 * t)))
    x[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))  # hard cut into silence
    return x


# ------------------------------------------------------------------ geradores próprios deste vídeo
def paper(seed, dur=0.35, bright=2500):
    t = clock(dur)
    return norm(bp(noise(len(t), seed), 900, bright * 2) * env(t, 0.02, dur * 0.4) * (1 + 0.5 * noise(len(t), seed + 1) ** 2))


def clink(seed, f=2900):
    t = clock(0.5)
    r = np.random.default_rng(seed)
    x = sum(tone(t, f * m * (1 + 0.01 * r.normal())) * np.exp(-t / (0.12 / m)) for m in (1.0, 1.52, 2.31))
    return norm(x + 0.3 * hp(noise(len(t), seed), 4000) * np.exp(-t / 0.005))


def laugh(seed, n=5, f0=240):
    out = []
    r = np.random.default_rng(seed)
    for i in range(n):
        t = clock(0.16)
        f = f0 * (1.0 - 0.04 * i) * (1 + 0.03 * r.normal())
        voice = sum(tone(t, f * h) / h for h in range(1, 7))
        x = bp(voice + 0.3 * noise(len(t), seed + i), 500, 2400) * env(t, 0.01, 0.07)
        out += [x, np.zeros(int(0.07 * SR))]
    return norm(np.concatenate(out))


def click(seed):
    t = clock(0.08)
    return norm(bp(noise(len(t), seed), 2000, 9000) * np.exp(-t / 0.004) + 0.4 * tone(t, 1800) * np.exp(-t / 0.01))


def shutter(seed):
    a = click(seed)
    return np.concatenate([a, np.zeros(int(0.05 * SR)), 0.7 * click(seed + 1)])


def kiss(seed):
    t = clock(0.18)
    f = 900 + 1400 * t / 0.18
    return norm(bp(tone(t, f) + 0.4 * noise(len(t), seed), 600, 4000) * env(t, 0.005, 0.04))


def clank(seed, f=180):
    t = clock(0.4)
    return norm(sum(tone(t, f * m) * np.exp(-t / 0.09) for m in (1, 2.7, 4.1)) + 0.5 * bp(noise(len(t), seed), 300, 3000) * np.exp(-t / 0.02))


def boing(seed, f0=180, f1=520, dur=0.45):
    t = clock(dur)
    f = f0 + (f1 - f0) * (1 - np.exp(-t / 0.05)) + 30 * np.sin(2 * np.pi * 14 * t)
    return norm(tone(t, f) * env(t, 0.004, 0.16))


def crowd(seed, dur):
    t = clock(dur)
    x = bp(noise(len(t), seed), 400, 3500) * (0.6 + 0.4 * lp(np.abs(noise(len(t), seed + 1)), 6))
    claps = np.zeros(len(t))
    r = np.random.default_rng(seed)
    for at in np.sort(r.uniform(0, dur - 0.05, int(dur * 28))):
        i = int(at * SR)
        c = bp(noise(int(0.03 * SR), int(at * 1e3)), 900, 5000) * np.exp(-clock(0.03) / 0.006)
        claps[i:i + len(c)] += c * r.uniform(0.4, 1)
    e = np.minimum(1, t / 0.3) * np.minimum(1, (dur - t) / 0.6)
    return norm((0.6 * norm(x) + norm(claps)) * e)


def horn(seed, dur=0.7, f=196):
    t = clock(dur)
    x = sum(tone(t, f * h * (1 + 0.002 * seed)) / h ** 0.7 for h in range(1, 9)) + sum(tone(t, f * 1.26 * h) / h for h in range(1, 6))
    return norm(lp(x, 2600) * np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.05))


def bark(seed, f=330):
    t = clock(0.22)
    fr = f * (1 + 0.6 * np.exp(-t / 0.03))
    x = sum(tone(t, fr * h) / h for h in range(1, 8)) + 0.5 * noise(len(t), seed)
    return norm(bp(x, 300, 3000) * env(t, 0.006, 0.07))


def rain_bed(seed, dur):
    t = clock(dur)
    drops = np.zeros(len(t))
    r = np.random.default_rng(seed)
    for at in r.uniform(0, dur - 0.02, int(dur * 220)):
        i = int(at * SR)
        d = np.exp(-clock(0.012) / 0.002) * r.uniform(0.2, 1)
        drops[i:i + len(d)] += d
    x = 0.6 * norm(bp(noise(len(t), seed), 800, 7000)) + 0.5 * norm(hp(drops, 2500))
    return norm(x * np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.8))


def kaching(seed):
    t = clock(1.6)
    drawer = np.concatenate([clank(seed, 140)[: int(0.15 * SR)] * 0.6, np.zeros(len(t) - int(0.15 * SR))])
    b = sum(tone(t, f) * np.exp(-t / 0.5) for f in (2093, 2637, 3136)) * (t > 0.12)
    return norm(drawer + 0.8 * b)


# ------------------------------------------------------------------ a partitura de efeitos (um efeito desenhado por beat)
put("amb", 0.0, wind(1, 12.4, 150, 900, 0.1), -42, 0, "ar quente de estrada", "0-12,4 s, quase inaudível")
put("sfx", 1.02, paper(10, 0.38), -20, 0.1, "envelope deslizando", "na mesa, no \"perder\" (1,21 s)")
put("sfx", 3.6, lp(motor(11, 2.0, 46), 1800), -30, -0.3, "carros passando", "3,6-5,6 s, nas duas mãos")
for i, at in enumerate((12.66, 12.82, 12.98, 14.77)):
    put("sfx", at + 0.2, clink(20 + i, 2700 + 180 * i), -22, 0.2, "moedas na catraca" if i == 0 else None,
        "três moedas no \"pedágio\" e uma no \"ridículo\"")
put("sfx", 16.3, laugh(30, 6, 230), -18, 0.2, "risada do rival", "no \"riu\" (16,30 s)")
put("sfx", 20.38, click(40), -18, -0.2, "clique da caneta", "no \"guardou\"")
for i, at in enumerate((22.82, 23.12, 23.5, 24.1, 25.42)):
    put("sfx", at - 0.02, shutter(50 + i), -20, 0.3 * (-1) ** i, "câmeras fotográficas" if i == 0 else None,
        "um disparo por flash: 22,82 / 23,12 / 23,5 / 24,1 / 25,42 s")
put("sfx", 24.04, kiss(60), -20, 0.2, "beijo na planta", "no \"beijou\"")
put("sfx", 26.57, motor(70, 3.6, 30), -22, -0.1, "máquinas", "26,57-30,1 s: diesel + batidas metálicas")
for i, at in enumerate((27.0, 27.83, 28.61, 29.37)):
    put("sfx", at, clank(71 + i, 160 + 20 * i), -26, -0.2, None)
put("sfx", 30.55, boing(80, 170, 520), -18, -0.3, "placas brotando", "30,55 e 30,75 s")
put("sfx", 30.75, boing(81, 200, 600), -20, -0.4)
put("sfx", 31.38, laugh(82, 7, 260), -16, -0.2, "risada mais alta", "no \"ria\" (31,38 s)")
put("sfx", 32.79, crowd(90, 3.1), -20, 0, "aplausos e confete", "32,79-35,9 s")
put("sfx", 33.95, horn(91, 0.7, 196), -18, 0.3, "buzinas dos caminhões", "33,95 e 34,4 s")
put("sfx", 34.4, horn(92, 0.5, 220), -21, 0.4)
put("sfx", 35.99, laugh(93, 4, 300), -18, -0.1, "grito do rival", "risada curta e aguda no \"Gritou\"")
put("sfx", 40.23, bark(100, 300), -16, -0.3, "latido do cachorro", "40,23 e 40,55 s, no \"cachorro\"")
put("sfx", 40.55, bark(101, 340), -18, -0.3)
for i, at in enumerate((42.2, 43.56, 43.9)):
    put("sfx", at, shutter(110 + i), -20, 0.4, "foto do celular" if i == 0 else None, "42,2 / 43,56 / 43,9 s")
put("sfx", 44.62, clank(120, 520), -24, 0.2, "tigela", "no \"comida\"")
put("sfx", 45.05, clink(121, 1700), -24, 0.3, "frasco de remédio", "no \"remédio\"")
put("sfx", 46.4, paper(122, 0.4, 2000), -20, 0.2, "envelope do depósito", "entregue no \"depósito\"")
put("amb", 48.6, rain_bed(130, 11.6), -24, 0, "chuva", "48,6 s até o fim da cena da mesa (56,5 s)")
put("sfx", 49.6, crackle(131, 0.9, 30, snap=True), -16, 0, "asfalto rachando", "no \"rachaduras\" (49,6 s)")
put("sfx", 50.75, paper(132, 2.2, 3500), -20, 0, "chuva de contas", "50,75-52,9 s, papel caindo")
put("sfx", 56.6, clank(140, 90) * 0.5, -26, 0.3, "luzes do posto ligando", "56,6 s, um tranco elétrico")
put("sfx", 59.3, kaching(150), -14, 0.15, "sino da caixa registradora", "no \"Rafael\" (59,3 s)")


# ------------------------------------------------------------------ music: pizzicato waltz, cut before the avalanche
def pluck(f, dur, seed):
    t = clock(dur)
    return (tone(t, f) + 0.3 * tone(t, 2 * f) + 0.1 * tone(t, 3 * f)) * env(t, 0.003, dur * 0.35)


chords = [[50, 57, 62, 66, 69], [45, 52, 61, 64, 69], [47, 54, 62, 66, 71], [43, 50, 59, 62, 67]]
hz = lambda n: 440 * 2 ** ((n - 69) / 12)  # noqa: E731
MUSIC_END = 56.4  # a música corta antes da última frase ("E o único posto...")
for bar in range(int(MUSIC_END)):
    ch = chords[bar % 4]
    put("music", bar, pluck(hz(ch[0]), 0.5, bar), 0, -0.2)
    for j in (1, 2):
        for n in ch[2:]:
            put("music", bar + j / 3, pluck(hz(n), 0.25, bar * 10 + j), -8, 0.3)
    put("music", bar + 0.5, pluck(hz(ch[(bar % 3) + 2] + 12), 0.35, bar + 99), -4, -0.3)
fade = int(0.4 * SR)
e = int(MUSIC_END * SR)
stems["music"][e - fade:e] *= np.linspace(1, 0, fade)[:, None]
stems["music"][e:] = 0


# ------------------------------------------------------------------ voice, levels, mix
def read_voice():
    cmd = ["ffmpeg", "-v", "error", "-i", str(story / "voice.mp3"), "-t", str(LENGTH), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    v = np.frombuffer(subprocess.check_output(cmd), "<f4").astype(float)
    out = np.zeros(N)
    out[: min(N, len(v))] = v[:N]
    return np.stack([out, out], 1) * np.sqrt(0.5)


def meter(x):
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
           "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"]
    rep = subprocess.run(cmd, input=x.astype("<f4").tobytes(), capture_output=True).stderr.decode(errors="replace")
    summ = rep[rep.rfind("Summary"):]
    i = float(re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", summ).group(1))
    lra = float(re.search(r"LRA:\s+(-?[\d.]+) LU", summ).group(1))
    tp = float(re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", summ).group(1))
    return i, lra, tp


voice = read_voice()
lv, _, _ = meter(voice)
music_span = stems["music"][: int(MUSIC_END * SR)]
lm, _, _ = meter(music_span)
stems["music"] *= 10 ** (((lv - 25) - lm) / 20)  # music 25 LU under the voice
# keep the voice in front: duck effects/ambience 4 dB under speech (smooth envelope)
speech = uniform_filter1d(maximum_filter1d(np.abs(voice[:, 0]), int(0.08 * SR)), int(0.12 * SR))
duck = 10 ** (-4 * np.clip(speech / (np.percentile(speech, 90) + 1e-9), 0, 1) / 20)
mix = voice + (stems["sfx"] + stems["amb"]) * duck[:, None] + stems["music"]
for attempt in range(4):
    li, _, _ = meter(mix)
    mix *= 10 ** ((-14 - li) / 20)
    peaks = maximum_filter1d(np.max(np.abs(mix), axis=1), 481)
    gain = uniform_filter1d(np.minimum(1, 0.82 / np.maximum(peaks, 1e-6)), 241)  # ~-1.7 dBFS sample ceiling
    mix *= gain[:, None]
li, lra, tp = meter(mix)
# measure the stems at the final gain
g = 10 ** ((-14 - meter(voice + (stems["sfx"] + stems["amb"]) * duck[:, None] + stems["music"])[0]) / 20)
report = {
    "teste": "EXTRA (Claude) - mix fora da engine",
    "programa_final": {"integrado_LUFS": li, "LRA_LU": lra, "pico_verdadeiro_dBTP": tp},
    "voz_LUFS": meter(voice * g)[0],
    "musica_LUFS_no_trecho_com_musica": meter(stems["music"][: int(MUSIC_END * SR)] * g)[0],
    "efeitos_LUFS": meter((stems["sfx"] + stems["amb"]) * g)[0],
    "musica_corta_em_s": MUSIC_END,
}
report["musica_abaixo_da_voz_LU"] = round(report["voz_LUFS"] - report["musica_LUFS_no_trecho_com_musica"], 1)
write(OUT / "mix.wav", SR, (np.clip(mix, -1, 1) * 32767).astype("<i2"))
(OUT / "loudness.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
rows = sorted(EVENTS)
md = ["# Efeitos sonoros com timestamp (NÃO POSTAR)", "", "| tempo (s) | dur (s) | camada | efeito | detalhe |", "|---|---|---|---|---|"]
md += [f"| {t:.2f} | {d:.2f} | {s} | {n} | {x} |" for t, d, s, n, x in rows]
(OUT / "efeitos.md").write_text("\n".join(md) + "\n")
print(json.dumps(report, indent=1, ensure_ascii=False))
print(len(rows), "efeitos listados")
