# Zumbido do mosquito sintetizado (fêmea de Aedes: batida de asa ~500 Hz, com harmônicos), com volume, lado (L/R)
# e leve Doppler seguindo a distância até a câmera ("o ouvido"). Gera zumbido_gancho.wav e zumbido_decola.wav.
import numpy as np, wave
SR = 44100
def interp(keys, t):
    ks = np.array([k[0] for k in keys]); vs = np.array([k[1] for k in keys]); return np.interp(t, ks, vs)
def buzz(dur, f0, dist_keys, pan_keys, seed, stop_hard=None):
    rg = np.random.default_rng(seed); t = np.arange(int(dur * SR)) / SR
    d = interp(dist_keys, t); dd = np.gradient(d, 1 / SR)
    dd = np.convolve(dd, np.ones(2205) / 2205, mode="same")
    dop = 1.0 - 0.9 * dd                                  # aproximando: mais agudo; afastando: mais grave (exagerado de leve)
    jit = 1 + 0.018 * np.convolve(rg.standard_normal(len(t)), np.ones(4410) / 4410, mode="same") * 30 + 0.01 * np.sin(2 * np.pi * 3.1 * t)
    f = f0 * dop * jit; ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.zeros_like(t)
    for h, a in enumerate([1.0, 0.75, 0.55, 0.42, 0.3, 0.22, 0.15, 0.1, 0.07, 0.05], start=1):
        y += a * np.sin(h * ph + rg.uniform(0, 6.28)) * (1 + 0.15 * np.sin(2 * np.pi * (2.3 + h * 0.4) * t))
    y += 0.06 * np.convolve(rg.standard_normal(len(t)), [1, -0.9], mode="same")      # sopro das asas
    amp = (0.012 / np.maximum(d, 0.008)) ** 1.6
    bright = np.clip(0.02 / d, 0.3, 1.0)                  # perto do ouvido: mais brilho (passa-alta simples)
    hp = y - np.convolve(y, np.ones(9) / 9, mode="same"); y = y * (1 - 0.4 * bright) + hp * 1.2 * bright
    y *= amp
    if stop_hard is not None:                             # para seco no pouso
        k = int(stop_hard * SR); y[k:] *= np.exp(-np.arange(len(y) - k) / (0.025 * SR))
    pan = interp(pan_keys, t); L = y * np.sqrt(0.5 * (1 - pan)); R = y * np.sqrt(0.5 * (1 + pan))
    return np.stack([L, R], 1)
def save(fn, x, peak=0.7):
    x = x / max(1e-9, np.abs(x).max()) * peak
    fi = np.concatenate([np.linspace(0, 1, 441), np.ones(len(x) - 441)])[:, None]; x = x * fi
    w = wave.open(fn, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
# gancho: passa colado na lente pela esquerda, cruza para a direita, faz arcos mais longe, pousa aos 2,30 s
g = buzz(2.6, 505, [(0, 0.016), (0.18, 0.011), (0.4, 0.03), (0.85, 0.045), (1.35, 0.05), (1.8, 0.058), (2.3, 0.06), (2.6, 0.06)],
         [(0, -0.85), (0.2, -0.2), (0.4, 0.6), (0.85, -0.3), (1.35, 0.3), (2.0, 0.05), (2.6, 0.0)], 1, stop_hard=2.30)
save("zumbido_gancho.wav", g)
# decolagem: barriga cheia, batida mais grave e pesada, se afastando até sumir no último quadro
dk = [(0, 0.05), (0.15, 0.048), (0.6, 0.07), (1.1, 0.14)]
dcl = buzz(1.15, 440, dk, [(0, 0.0), (1.15, 0.5)], 2)
dcl *= np.concatenate([np.linspace(0, 1, int(0.12 * SR)), np.ones(len(dcl) - int(0.12 * SR))])[:, None]
save("zumbido_decola.wav", dcl, 0.5)
print("ok")
