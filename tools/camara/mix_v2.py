"""Mixagem da câmara de ar v2: voz dona do vídeo em -14 LUFS, efeitos ElevenLabs 6-10 dB abaixo, ducking pelas palavras
(words.json), risadas só dentro de pausas, trilha tensa bem baixa que sobe só no clímax e corta seco no fim (loop).
Uso: python3 tools/camara/mix_v2.py  -> pilotos/remotion-jarro/public/camara2/mix.m4a + stories/camara-de-ar-v2/sfx/mix.json"""
import json
import re
import subprocess
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[2]
H = RAIZ / 'stories/camara-de-ar-v2'
SFX = H / 'sfx'
SAIDA = RAIZ / 'pilotos/remotion-jarro/public/camara2/mix.m4a'
SR, DUR = 48000, 57.4
VOZ_LUFS = -14.0
ABAIXO_PALAVRA, ABAIXO_PAUSA = 10.0, 6.0   # dB abaixo da voz: sob palavra / no respiro entre frases


def ler(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def lufs(x):
    """loudness integrada (EBU R128) medida pelo ffmpeg ebur128"""
    p = Path('/tmp/claude-0/s/981117855497/scratchpad/_lufs.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', str(p)], input=x.astype(np.float32).tobytes(), check=True)
    err = subprocess.run(['ffmpeg', '-nostats', '-i', str(p), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = re.findall(r'I:\s+(-?[\d.]+) LUFS', err)
    return float(m[-1]) if m else -70.0


def db(g):
    return 10 ** (g / 20)


voz = ler(H / 'voice.mp3')
N = int(SR * DUR)
voz = np.pad(voz, (0, max(0, N - len(voz))))[:N]
gv = VOZ_LUFS - lufs(voz)
voz *= db(gv)

# envelope de fala: 1 durante palavra (com 60 ms de folga), 0 em pausa; suavizado 80 ms
W = json.loads((H / 'words.json').read_text())
fala = np.zeros(N, np.float32)
for w in W:
    a, b = int((w['s'] - 0.06) * SR), int((w['e'] + 0.06) * SR)
    fala[max(0, a):min(N, b)] = 1
k = int(0.08 * SR)
fala = np.convolve(fala, np.ones(k) / k, mode='same')
PAUSAS = [(W[i]['e'], W[i + 1]['s']) for i in range(len(W) - 1) if W[i + 1]['s'] - W[i]['e'] > 0.25] + [(W[-1]['e'], DUR)]

# (nome, início s, fatia [ini, fim] do arquivo em s ou None, nível: 'efeito' | 'risada' | 'ambiente', repetições)
CUES = [
    ('porta_aco_trava', 20.15, None, 'efeito', 1, 'porta de aço bate e trava (fim do fechamento 20,25 s, trava 20,3 s)'),
    ('vapor_chiado', 20.6, None, 'ambiente', 3, 'ar entrando com a saída fechada, até o ar escapar (45,3 s)'),
    ('relogio_apita_acelera', 22.0, None, 'efeito', 1, 'relógio apitando e acelerando enquanto a contagem acelera (22-34 s)'),
    ('ouvido_estala', 28.96, None, 'efeito', 1, 'ouvido estala logo depois de "estalou" (28,35-28,96 s)'),
    ('risada_rival', 30.76, (0.0, 0.58), 'risada', 1, 'risada debochada curta do Rival, dentro da pausa 30,76-31,36 s'),
    ('palma_vidro', 31.84, None, 'efeito', 1, 'palma batendo no vidro nas batidas 31,86 / 32,12 / 32,38 s'),
    ('alarme_grave', 35.45, None, 'efeito', 2, 'alarme grave com a luz vermelha (35,4-45,7 s)'),
    ('valvula_range_ar', 43.7, None, 'efeito', 1, 'válvula rangendo ao girar (43,75 s) e ar saindo de uma vez (45,0 s)'),
    ('porta_abre_alivio', 46.0, None, 'efeito', 1, 'porta destrava (46,0 s) e abre com alívio de pressão (46,4-47,4 s)'),
    ('passos_correndo', 46.5, (0.0, 0.9), 'efeito', 1, 'Rival corre até o lado da porta (46,5-47,4 s)'),
    ('passos_correndo', 48.5, None, 'efeito', 1, 'Rival entra correndo até a mesa (48,5-51,5 s)'),
    ('sensor_apita', 50.62, None, 'efeito', 1, 'sensor do chão apita no pisão (50,62 s)'),
    ('porta_aco_trava', 52.85, None, 'efeito', 1, 'porta bate atrás do Rival (52,45-52,95 s) e trava'),
    ('relogio_apita_acelera', 54.62, (0.0, 0.45), 'efeito', 1, 'apito do relógio voltando a 04:00 em "relógio" (54,65 s)'),
    ('risada_rafael', 56.86, (0.0, 0.52), 'risada', 1, 'risada final curta do Rafael, depois da última palavra (56,84 s)'),
]
mix_fx = np.zeros(N, np.float32)
REF = np.sqrt(np.mean(voz[fala > 0.5] ** 2))   # RMS da voz falando (referência)
relatorio = []
for nome, t0, fatia, tipo, rep, nota in CUES:
    x = ler(SFX / f'{nome}.mp3')
    if fatia:
        x = x[int(fatia[0] * SR):int(fatia[1] * SR)]
    f = min(len(x) // 4, int(0.04 * SR))
    x[:f] *= np.linspace(0, 1, f)
    x[-f:] *= np.linspace(1, 0, f)
    x = np.concatenate([x] * rep)
    L = lufs(x)
    a = int(t0 * SR)
    b = min(N, a + len(x))
    seg = x[:b - a]
    if tipo == 'risada':
        # risada nunca por cima da narração: confere que cai inteira numa pausa
        assert any(p0 - 0.02 <= t0 and t0 + len(seg) / SR <= p1 + 0.02 for p0, p1 in PAUSAS), (nome, t0)
        g = np.full(len(seg), VOZ_LUFS - ABAIXO_PAUSA - L)
    else:
        extra = 8.0 if tipo == 'ambiente' else 0.0          # ambiente contínuo fica mais baixo que efeito pontual
        d = fala[a:b]
        g = VOZ_LUFS - (ABAIXO_PALAVRA * d + ABAIXO_PAUSA * (1 - d)) - extra - L
    if nome == 'vapor_chiado':                              # o chiado some quando o ar escapa
        tt = (np.arange(a, b) / SR)
        g = g + 20 * np.log10(np.clip(1 - (tt - 45.0) / 0.5, 1e-4, 1))
    y = seg * db(g)
    pk = np.max(np.abs(y)) + 1e-9
    teto = db(-9.0)                                          # efeito transiente nunca passa de -9 dBFS (a voz fica na frente)
    if pk > teto:
        y *= teto / pk
    ativo = np.abs(y) > 0.05 * np.max(np.abs(y))
    rms_y = np.sqrt(np.mean(y[ativo] ** 2)) if ativo.any() else 1e-9
    if tipo != 'ambiente':                                  # trava a faixa: efeito/risada entre -6,5 e -9,5 dB (RMS) da voz
        alvo = np.clip(20 * np.log10(rms_y / REF), -9.5, -6.5)
        y *= db(alvo - 20 * np.log10(rms_y / REF)); rms_y = REF * db(alvo)
    mix_fx[a:b] += y
    relatorio.append({'efeito': nome, 'entra_s': t0, 'dur_s': round(len(seg) / SR, 2), 'tipo': tipo,
                      'nivel_vs_voz_db': ('-6 (pausa)' if tipo == 'risada' else f'-{ABAIXO_PAUSA:.0f} no respiro / -{ABAIXO_PALAVRA:.0f} sob palavra' + (' / -8 extra (ambiente)' if tipo == 'ambiente' else '')),
                      'medido_rms_vs_voz_db': round(20 * np.log10(rms_y / REF), 1), 'lufs_arquivo': round(L, 1), 'nota': nota})

# trilha tensa: -30 dB abaixo da voz no corpo, sobe para -20 no clímax (38-46 s), abaixa 4 dB sob palavra, corta seco em 57,4 s
tr = ler(SFX / 'trilha_tensa.mp3')
xf = int(1.0 * SR)
loop = tr.copy()
while len(loop) < N:
    r = np.linspace(0, 1, xf)
    loop = np.concatenate([loop[:-xf], loop[-xf:] * (1 - r) + tr[:xf] * r, tr[xf:]])
loop = loop[:N]
Lt = lufs(loop)
tt = np.arange(N) / SR
sub = np.clip((tt - 38) / 3, 0, 1) * np.clip((47 - tt) / 1.5, 0, 1)
gt = VOZ_LUFS - 30 + 10 * sub - 4 * fala - Lt
gt[tt < 2.0] += 20 * np.log10(np.clip(tt[tt < 2.0] / 2.0, 1e-4, 1))
trilha = loop * db(gt)

mix = voz + mix_fx + trilha
from scipy.ndimage import minimum_filter1d, uniform_filter1d
lim = db(-1.0)                                             # limitador de pico com antecipação de 5 ms (só onde passa de -1 dBFS)
gr = np.minimum(1.0, lim / (np.abs(mix) + 1e-9))
k = int(0.005 * SR)
gr = uniform_filter1d(minimum_filter1d(gr, size=2 * k + 1), size=k)
mix = mix * np.minimum(gr, lim / (np.abs(mix) + 1e-9))
def limitar(m):
    g = np.minimum(1.0, lim / (np.abs(m) + 1e-9)); g = uniform_filter1d(minimum_filter1d(g, size=2 * k + 1), size=k)
    return m * np.minimum(g, lim / (np.abs(m) + 1e-9))
for _ in range(3):                                         # ganho de compensação até o mix inteiro fechar em -14 LUFS
    mix = limitar(mix * db(VOZ_LUFS - lufs(mix)))
SAIDA.parent.mkdir(parents=True, exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ac', '2', '-c:a', 'aac', '-b:a', '192k', str(SAIDA)],
               input=mix.astype(np.float32).tobytes(), check=True)
res = {'voz_lufs': round(lufs(voz), 1), 'mix_lufs': round(lufs(mix), 1), 'efeitos_lufs': round(lufs(mix_fx), 1), 'trilha_lufs': round(lufs(trilha), 1),
       'pico_dbfs': round(20 * np.log10(np.max(np.abs(mix)) + 1e-9), 1), 'ganho_voz_db': round(gv, 1), 'efeitos': relatorio,
       'trilha': 'trilha_tensa: -30 dB abaixo da voz, sobe a -20 entre 38 e 46 s, -4 dB sob palavra, corte seco em 57,4 s (loop)'}
(SFX / 'mix.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))
print(json.dumps({k: v for k, v in res.items() if k != 'efeitos'}, ensure_ascii=False))
