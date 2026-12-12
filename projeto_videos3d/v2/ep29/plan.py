"""Vídeo 29 "Seu motorista chegou" (canal E se?, pt; ficção pura; roteiros/29_corrida_v2.md + 29_storyboard.md) na skill Xavier:
teste_xavier/src/videos/corrida (CorridaShort). 3D em 1080x1920 NATIVO; câmera com um corte limpo por mudança de ideia (f29.CUTS29).
Os lotes abaixo são só lotes de render, não cortes. Narração: narracao/29_narracao.mp3 (= narracao/29_vozes/N2.mp3, eleven_v3, pt)."""
import math
FPS = 30; END = 1864 / 30     # TOTAL29 = 1864 quadros (62,13 s)
NATIVE = True
SFX_BUS = (1.6, 2)
LIMITER = 0.8
W_TENSAO = 0.4
RENDER_RES = '1080x1920 nativo (Remotion + three.js, skill Xavier)'
F = lambda t: math.floor(t * FPS + 0.5)
_cuts = [0, 360, 690, 1020, 1290, 1560, 1864]
_names = ['L1_festa', 'L2_dilema', 'L3_travas', 'L4_retrovisor', 'L5_posto', 'L6_final']
class Shot:
    def __init__(self, name, a, b): self.name, self.a, self.b, self.t0, self.t1 = name, a, b, a / FPS, b / FPS
    @property
    def frames(self): return range(self.a, self.b)
SHOTS = [Shot(n, _cuts[i], _cuts[i + 1]) for i, n in enumerate(_names)]
BY_NAME = {s.name: s for s in SHOTS}
BLUR = [(12.0, 19.3), (57.9, 62.2)]   # cartões A/B e CTA por cima do 3D desfocado
