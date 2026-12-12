"""Vídeo 34 "O pedreiro que molhava a parede pronta" (canal E se?, pt; ficção) na skill Xavier: teste_xavier/src/videos/pedreiro (PedreiroShort).
3D em 1080x1920 NATIVO. Os lotes seguem os planos de f34.SHOTS34. Narração: narracao/34_narracao.mp3 (= 34_vozes/N1.mp3 + pausas, eleven_v3, pt)."""
import math, os
FPS = 30; TOTAL = 1821; END = TOTAL / 30     # 60,7 s
NATIVE = os.environ.get('PREVIA') != '1'
SFX_BUS = (1.6, 2)
LIMITER = 0.8
W_TENSAO = 0.4
RENDER_RES = '1080x1920 nativo (Remotion + three.js, skill Xavier)'
F = lambda t: math.floor(t * FPS + 0.5)
_t = [0, 2.2, 4.4, 7.8, 10.9, 15.7, 19.24, 23.2, 31.15, 34.68, 43.15, 45.05, 53.1]
_cuts = [F(t) for t in _t] + [TOTAL]
_names = ['L01_balde', 'L02_risada', 'L03_dia1', 'L04_sol', 'L05_mangueira', 'L06_rindo', 'L07_desconto', 'L08_dia3',
          'L09_dia7', 'L10_racha', 'L11_a_dele', 'L12_concreto', 'L13_final']
class Shot:
    def __init__(self, name, a, b): self.name, self.a, self.b, self.t0, self.t1 = name, a, b, a / FPS, b / FPS
    @property
    def frames(self): return range(self.a, self.b)
SHOTS = [Shot(n, _cuts[i], _cuts[i + 1]) for i, n in enumerate(_names)]
BY_NAME = {s.name: s for s in SHOTS}
BLUR = []
