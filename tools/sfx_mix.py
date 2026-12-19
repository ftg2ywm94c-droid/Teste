"""Mix nova do E se? · A vila do silêncio (do Claude, fora da engine): voz já gerada na frente, efeitos sintetizados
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
LENGTH = 58.6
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


# ------------------------------------------------------------------ the score of effects (seconds of the film)
put("amb", 0.0, wind(1, 0.9, 200, 700) * 0.5, -46, 0, "silêncio de neve", "ar quase parado antes do disparo")
put("sfx", 0.83, echo(boom(10), [(0.32, 0.45), (0.71, 0.3), (1.15, 0.18)], 1200), -6, -0.1, "estrondo do canhão",
    "grave com eco nas montanhas, no \"dispara\"")
put("sfx", 0.9, whistle(11, 2.8), -20, 0.2, "assobio do projétil", "da boca do canhão até o impacto")
put("sfx", 3.7, thud(12, 1.0, 220, 60), -10, 0, "impacto abafado", "bola na encosta, longe das casas")
put("sfx", 3.83, rumble(13, 2.0), -16, 0.1, "rumble curto", "a neve solta desce quietinha")
put("amb", 6.38, wind(2, 6.3), -36, -0.2, "vento leve na vila", "6,38-12,7 s")
for i, at in enumerate(np.arange(6.55, 11.9, 0.44)):
    put("sfx", float(at), crunch(100 + i, 0.15), -27 + 2 * np.sin(i), 0.3 * np.sin(i * 1.7),
        "passos na neve" if i == 0 else None, "turistas na ponte, 6,55-11,9 s (13 passos, cada um diferente)")
for i, at in enumerate(np.arange(9.73, 11.1, 0.23)):
    put("sfx", float(at), knock(200 + i, 300, 0.2), -25 - (i % 2), -0.2, "mala na ponte" if i == 0 else None,
        "rodinhas batendo nas tábuas, 9,73-11,1 s")
put("sfx", 12.13, lp(bell(300, 3.5, 560), 2500), -24, 0.4, "sino distante", "no \"é o Bruno\"")
put("sfx", 12.75, creak(310, 0.55, 240, 330), -24, -0.3, "janela", "o prefeito abre a janela")
put("sfx", 12.75 + 0.5, knock(311, 700, 0.15), -26, -0.3)
put("sfx", 13.35, creak(320, 0.5, 120, 170), -24, 0.2, "cama rangendo", "duas rangidas, 13,35 e 13,9 s")
put("sfx", 13.9, creak(321, 0.45, 150, 110), -25, 0.25)
put("sfx", 14.5, lp(boom(330, 2.0, 55, 35, 600), 700), -17, 0.5, "estrondo distante", "o que acorda o prefeito, no \"estrondo\"")
for i, at in enumerate((16.2, 16.42, 16.66)):
    put("sfx", at, hammer(340 + i), -16 - 2 * i, -0.1, "martelada da placa" if i == 0 else None, "três batidas no \"proíbe\"")
put("sfx", 16.61, power_down(350), -18, 0.1, "canhão desligando", "zumbido descendo + trava, no \"canhão\"")
put("sfx", 20.99, bell(400, 1.6, 480, muffle=500), -16, 0.2, "sino abafado de lã", "duas batidas, 20,99 e 21,6 s")
put("sfx", 21.6, bell(401, 1.6, 455, muffle=450), -18, -0.2)
put("sfx", 22.62, thud(410, 0.5, 160, 55), -16, 0.3, "baque fofo na porta acolchoada", "22,62 e 22,98 s")
put("sfx", 22.98, thud(411, 0.5, 140, 50), -18, 0.3)
put("amb", 23.62, wind(3, 1.5, 100, 400), -50, 0, "hotel quase mudo", "só um ar baixíssimo")
for i, at in enumerate(np.arange(25.15, 27.1, 0.5)):
    put("sfx", float(at), crunch(500 + i, 0.08, 1.4), -38, 0.3 * (-1) ** i, "turistas em ponta de pé" if i == 0 else None,
        "passinhos mínimos, 25,15-27,1 s")
put("sfx", 27.2, ski(600, 2.3), -21, 0, "esqui cortando neve", "27,2-29,5 s, sem frear")
put("amb", 27.2, wind(4, 2.3, 300, 2000, 0.4), -30, 0.2, "vento do esquiador")
put("amb", 29.5, wind(5, 3.7, 120, 600), -38, -0.2, "vento baixo nas camadas")
put("sfx", 32.25, crackle(610, 1.4, 10), -30, 0.1, "estalo fino da camada fraca", "32,25-33,65 s, junto com a rachadura")
put("sfx", 33.15, motor(700, 2.1), -24, 0, "motor", "carro andando, 33,15-35,25 s")
put("sfx", 37.45, door(710), -18, 0.3, "porta do carro", "o motorista entra")
put("sfx", 37.85, starter(711), -22, 0, "partida", "motor pega")
put("sfx", 38.8, motor(712, 0.95, 38), -24, 0, "motor andando", "38,8-39,75 s")
put("sfx", 39.74, squeal(720, 0.8), -18, 0, "freada", "no \"freada\"")
put("sfx", 40.54, scrape(730, 0.74), -20, 0, "placa de neve escorregando", "do teto para o para-brisa")
put("sfx", 41.28, thud(731, 1.1, 300, 65), -10, 0, "placa caindo no para-brisa", "baque pesado e fofo, no \"para-brisa\"")
put("sfx", 41.3, lp(noise(int(0.8 * SR), 732), 3000) * env(clock(0.8), 0.01, 0.25), -26, 0, None)
put("sfx", 41.73, wiper(740), -22, 0.1, "limpador", "duas passadas, 41,73 e 42,01 s")
put("sfx", 42.01, wiper(741), -23, -0.1)
put("amb", 42.32, wind(6, 1.95, 150, 700, 0.2), -36, 0, "vento do entardecer na torre")
for i, at in enumerate(np.arange(44.4, 47.0, 0.7)):  # one hush of snowfall per night
    put("amb", float(at), wind(800 + i, 0.9, 400, 3000, 1.0), -38, 0.3 * (-1) ** i, "nevada de cada noite" if i == 0 else None,
        "um sopro por noite, 44,4-46,5 s")
t = clock(2.6)
put("amb", 46.0, wind(9, 2.6, 120, 1400, 0.3) * np.clip(t / 2.4, 0, 1) ** 1.5, -26, 0, "vento crescendo", "46,0-48,6 s")
put("sfx", 48.35, scrape(900, 0.55) * 0.8 + 0.4 * crunch(901, 0.55, 1.2), -18, 0.2, "freada do esqui", "no \"freou\"")
put("sfx", 48.6, crackle(910, 1.0, 22, snap=True), -18, -0.2, "rachadura estalando", "48,6-49,6 s")
put("sfx", 49.4, avalanche(920, 4.65), -6, 0, "avalanche", "49,4-54,05 s: grave crescente que engole o hotel, corte seco")
EVENTS.append((54.05, 0.85, "—", "silêncio total", "54,05-54,9 s: nada além do silêncio"))
put("amb", 54.9, wind(10, 3.7, 160, 600), -40, 0, "vento leve no fechamento", "54,9-58,6 s")
put("sfx", 57.27, bell(990, 1.4, 500, muffle=650), -22, 0.15, "sino abafado", "no \"pijama\"")


# ------------------------------------------------------------------ music: pizzicato waltz, cut before the avalanche
def pluck(f, dur, seed):
    t = clock(dur)
    return (tone(t, f) + 0.3 * tone(t, 2 * f) + 0.1 * tone(t, 3 * f)) * env(t, 0.003, dur * 0.35)


chords = [[50, 57, 62, 66, 69], [45, 52, 61, 64, 69], [47, 54, 62, 66, 71], [43, 50, 59, 62, 67]]
hz = lambda n: 440 * 2 ** ((n - 69) / 12)  # noqa: E731
MUSIC_END = 49.3  # the music stops before the avalanche: after it, total silence, then only wind and a bell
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
