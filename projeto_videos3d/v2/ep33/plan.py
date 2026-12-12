"""Vídeo 33 "O médico que bebeu as bactérias" (canal E se?, pt; história real) na skill Xavier: teste_xavier/src/videos/bacteria (BacteriaShort).
3D em 1080x1920 NATIVO. Os lotes seguem os planos de f33.SHOTS33. Narração: narracao/33_narracao.mp3 (= 33_vozes/N1.mp3 + pausas, eleven_v3, pt)."""
import math, os
FPS = 30; END = 1869 / 30     # TOTAL33 = 1869 quadros (62,3 s)
NATIVE = os.environ.get('PREVIA') != '1'
SFX_BUS = (1.6, 2)
LIMITER = 0.8
W_TENSAO = 0.45
RENDER_RES = '1080x1920 nativo (Remotion + three.js, skill Xavier)'
F = lambda t: math.floor(t * FPS + 0.5)
_t = [0, 4.27, 7.85, 11.1, 14.4, 23.42, 29.08, 34.25, 38.97, 45.7, 49.2, 56.15]
_cuts = [F(t) for t in _t] + [1869]
_names = ['L01_copo', 'L02_congresso', 'L03_microscopio', 'L04_recusado', 'L05_dilema', 'L06_gole', 'L07_enjoo', 'L08_goteira',
          'L09_exame', 'L10_curado', 'L11_nobel', 'L12_copo_vazio']
class Shot:
    def __init__(self, name, a, b): self.name, self.a, self.b, self.t0, self.t1 = name, a, b, a / FPS, b / FPS
    @property
    def frames(self): return range(self.a, self.b)
SHOTS = [Shot(n, _cuts[i], _cuts[i + 1]) for i, n in enumerate(_names)]
BY_NAME = {s.name: s for s in SHOTS}
BLUR = []
