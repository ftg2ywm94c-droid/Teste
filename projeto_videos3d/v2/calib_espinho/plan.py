"""C1 — CALIBRAÇÃO PRIVADA, NÃO POSTAR (espinho no volante; ficção, selo HISTÓRIA DE FICÇÃO). Skill Xavier:
teste_xavier/src/videos/calib (CalibShort). 3D em 1080x1920 NATIVO. Os lotes seguem fC.SHOTS.
Narração: narracao/C1_vozes/N1.mp3 (eleven_v3, pt, voz Luciano; pausa de 1 s antes de "Ela nunca veio", 0,5 s antes da última frase)."""
import math, os
FPS = 30; TOTAL = 1820; END = TOTAL / 30     # 60,67 s
NATIVE = os.environ.get('PREVIA') != '1'
SFX_BUS = (1.6, 2)
LIMITER = 0.8
W_TENSAO = 0.4
RENDER_RES = '1080x1920 nativo (Remotion + three.js, skill Xavier; carro modelado no Blender)'
F = lambda t: math.floor(t * FPS + 0.5)
_t = [0.0, 2.7, 4.95, 6.72, 12.0, 17.2, 19.15, 21.3, 23.3, 28.75, 31.85, 33.7, 36.95, 40.3, 45.6, 48.9, 52.2, 56.15]
_cuts = [F(t) for t in _t] + [TOTAL]
_names = ['A1_voo', 'A2_espinho', 'A3_riu', 'B1_grafico', 'B2_aposta', 'C1_caixa', 'C2_parafusa', 'C3_lataria', 'D1_dentro', 'E1_velhinha', 'E2_entregador', 'E3_taxi', 'F1_delegacia', 'F2_placar', 'G1_tirar', 'G2_colegas', 'G3_oculos', 'H1_aplauso']
class Shot:
    def __init__(self, name, a, b): self.name, self.a, self.b, self.t0, self.t1 = name, a, b, a / FPS, b / FPS
    @property
    def frames(self): return range(self.a, self.b)
SHOTS = [Shot(n, _cuts[i], _cuts[i + 1]) for i, n in enumerate(_names)]
BY_NAME = {s.name: s for s in SHOTS}
BLUR = []
