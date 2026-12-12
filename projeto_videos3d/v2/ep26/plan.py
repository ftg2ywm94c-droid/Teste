"""Vídeo 26 "O 13º andar" (canal E se?, pt; Você decide, ficção; roteiros/26_elevador_13.md) na skill Xavier:
teste_xavier/src/videos/elevador (ElevadorShort). 3D em 1080x1920 NATIVO, câmera contínua (ESTILO §10/§11); os lotes abaixo são só
lotes de render, não cortes. Narração: narracao/26_narracao.mp3 (= narracao/26_vozes/N1.mp3, Luciano, eleven_v3, pt)."""
import math
FPS = 30; END = 61.0          # TOTAL = 1830 quadros (f26.ts): narração 57,0 s + 4 s do cartão final
NATIVE = True
SFX_BUS = (1.6, 2)
LIMITER = 0.8
W_TENSAO = 0.4
RENDER_RES = '1080x1920 nativo (Remotion + three.js, skill Xavier)'
F = lambda t: math.floor(t * FPS + 0.5)
_cuts = [0, 366, 732, 1098, 1464, 1830]
_names = ['L1_gancho', 'L2_descida', 'L3_corredor', 'L4_interfone', 'L5_escolha']
class Shot:
    def __init__(self, name, a, b): self.name, self.a, self.b, self.t0, self.t1 = name, a, b, a / FPS, b / FPS
    @property
    def frames(self): return range(self.a, self.b)
SHOTS = [Shot(n, _cuts[i], _cuts[i + 1]) for i, n in enumerate(_names)]
BY_NAME = {s.name: s for s in SHOTS}
