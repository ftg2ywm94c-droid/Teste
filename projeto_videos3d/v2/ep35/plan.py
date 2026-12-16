"""Vídeo 35 "Ela caiu três mil metros presa na cadeira" (canal E se?, pt; história real, selo HISTÓRIA DE FICÇÃO • FATOS REAIS) na skill Xavier:
teste_xavier/src/videos/juliane (JulianeShort). 3D em 1080x1920 NATIVO. Os lotes seguem os planos de f35.SHOTS35.
Narração: narracao/35_vozes/N1.mp3 (eleven_v3, pt, voz Luciano, com as pausas aprovadas)."""
import math, os
FPS = 30; TOTAL = 1943; END = TOTAL / 30     # 64,77 s
NATIVE = os.environ.get('PREVIA') != '1'
SFX_BUS = (1.6, 2)
LIMITER = 0.8
W_TENSAO = 0.4
RENDER_RES = '1080x1920 nativo (Remotion + three.js, skill Xavier; avião e cabine modelados no Blender)'
F = lambda t: math.floor(t * FPS + 0.5)
_t = [0, 2.27, 5.02, 5.82, 10.67, 12.6, 13.4, 15.3, 17.2, 23.17, 28.0, 31.84, 38.77, 41.2, 43.16, 49.25, 52.2, 53.42, 55.69, 60.6, 61.75]
_cuts = [F(t) for t in _t] + [TOTAL]
_names = ['L01_raio', 'L02_queda', 'L03_olho', 'L04_cabine', 'L05_tremor', 'L06_amazonia', 'L07_rasgo', 'L08_sugada', 'L09_queda2', 'L10_semente',
          'L11_copas', 'L12_sozinha', 'L13_busca', 'L14_tapete', 'L15_pai', 'L16_riacho', 'L17_noite', 'L18_cabana', 'L19_lenhadores', 'L20_sobe', 'L21_floresta']
class Shot:
    def __init__(self, name, a, b): self.name, self.a, self.b, self.t0, self.t1 = name, a, b, a / FPS, b / FPS
    @property
    def frames(self): return range(self.a, self.b)
SHOTS = [Shot(n, _cuts[i], _cuts[i + 1]) for i, n in enumerate(_names)]
BY_NAME = {s.name: s for s in SHOTS}
BLUR = []
