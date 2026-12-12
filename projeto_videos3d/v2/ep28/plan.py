"""Vídeo 28 "A piscina embaixo do reator" (canal E se?, pt; Você decide + fato real; roteiros/28_chernobyl.md) na skill Xavier:
teste_xavier/src/videos/cherno (ChernoShort). 3D em 1080x1920 NATIVO, câmera contínua (ESTILO §10/§11); os lotes abaixo são só
lotes de render, não cortes. Narração: narracao/28_narracao.mp3 (= narracao/28_vozes/N1.mp3, Luciano, eleven_v3, pt)."""
import math
FPS = 30; END = 59.5          # TOTAL = 1785 quadros (f28.ts): narração 57,7 s + o fim
NATIVE = True
SFX_BUS = (1.6, 2)
LIMITER = 0.8
W_TENSAO = 0.4
RENDER_RES = '1080x1920 nativo (Remotion + three.js, skill Xavier)'
F = lambda t: math.floor(t * FPS + 0.5)
_cuts = [0, 357, 714, 1071, 1428, 1785]
_names = ['L1_usina', 'L2_porao', 'L3_escolha', 'L4_valvulas', 'L5_verdade']
class Shot:
    def __init__(self, name, a, b): self.name, self.a, self.b, self.t0, self.t1 = name, a, b, a / FPS, b / FPS
    @property
    def frames(self): return range(self.a, self.b)
SHOTS = [Shot(n, _cuts[i], _cuts[i + 1]) for i, n in enumerate(_names)]
BY_NAME = {s.name: s for s in SHOTS}
