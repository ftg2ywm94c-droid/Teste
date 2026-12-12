"""Vídeo 25 "O alarme dos 5 mísseis" (canal E se?, pt; Você decide + fatos reais; roteiros/25_petrov.md) na skill Xavier:
teste_xavier/src/videos/petrov (PetrovShort). 3D em 1080x1920 NATIVO, câmera contínua (ESTILO §10/§11); os lotes abaixo são só
lotes de render, não cortes. Narração: narracao/25_narracao.mp3 (= narracao/25_vozes/N2.mp3, Luciano, eleven_v3, pt)."""
import math
FPS = 30; END = 61.5          # TOTAL = 1845 quadros (f25.ts): narração 56,5 s + 5 s do cartão final
NATIVE = True
SFX_BUS = (1.6, 2)
LIMITER = 0.8
W_TENSAO = 0.4
RENDER_RES = '1080x1920 nativo (Remotion + three.js, skill Xavier)'
F = lambda t: math.floor(t * FPS + 0.5)
_cuts = [0, 369, 738, 1107, 1476, 1845]
_names = ['L1_alarme', 'L2_telefone', 'L3_escolha', 'L4_orbita', 'L5_bronca']
class Shot:
    def __init__(self, name, a, b): self.name, self.a, self.b, self.t0, self.t1 = name, a, b, a / FPS, b / FPS
    @property
    def frames(self): return range(self.a, self.b)
SHOTS = [Shot(n, _cuts[i], _cuts[i + 1]) for i, n in enumerate(_names)]
BY_NAME = {s.name: s for s in SHOTS}
