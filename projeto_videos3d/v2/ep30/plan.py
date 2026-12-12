"""Vídeo 30 "O carteiro e a pedra" (canal E se?, pt; história real: Ferdinand Cheval, Palais Idéal) na skill Xavier:
teste_xavier/src/videos/carteiro (CarteiroShort). 3D em 1080x1920 NATIVO; câmera em movimento em 100% dos quadros (camtest30.ts).
Os lotes abaixo são só lotes de render, não cortes. Narração: narracao/30_narracao.mp3 (= narracao/30_vozes/N1.mp3, eleven_v3, pt)."""
import math
FPS = 30; END = 1890 / 30     # TOTAL30 = 1890 quadros (63,0 s)
NATIVE = True
SFX_BUS = (1.6, 2)
LIMITER = 0.8
W_TENSAO = 0.4
RENDER_RES = '1080x1920 nativo (Remotion + three.js, skill Xavier)'
F = lambda t: math.floor(t * FPS + 0.5)
_cuts = [0, 378, 588, 852, 1083, 1377, 1890]
_names = ['L1_gancho', 'L2_dilema', 'L3_pedras', 'L4_noite', 'L5_palacio', 'L6_final']
class Shot:
    def __init__(self, name, a, b): self.name, self.a, self.b, self.t0, self.t1 = name, a, b, a / FPS, b / FPS
    @property
    def frames(self): return range(self.a, self.b)
SHOTS = [Shot(n, _cuts[i], _cuts[i + 1]) for i, n in enumerate(_names)]
BY_NAME = {s.name: s for s in SHOTS}
BLUR = [(12.6, 19.6)]   # cartão A/B por cima do 3D desfocado
