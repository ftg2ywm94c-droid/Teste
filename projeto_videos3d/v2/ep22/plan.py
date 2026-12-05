"""Vídeo 22 "O Exército Fantasma" (história real; roteiros/22_exercito_fantasma.md) na skill Xavier: teste_xavier/src/videos/fantasma
(FantasmaShort). 3D em 1080x1920 NATIVO, UMA câmera contínua (ESTILO §10): os "planos" abaixo são só lotes de render, não cortes.
Narração: narracao/22_narracao.mp3 (= narracao/22_vozes/N2.mp3, Spuds Oxley, eleven_v3, pt, velocidade original)."""
import math
FPS = 30; END = 73.0          # TOTAL = 2190 quadros (f22.ts)
NATIVE = True
SFX_BUS = (1.6, 2)
LIMITER = 0.8
W_TENSAO = 0.5
RENDER_RES = '1080x1920 nativo (Remotion + three.js, skill Xavier)'
W = dict(e_1945=0.0, e_artistas=9.24, e_borracha=14.84, e_verdade=18.34, e_ar=22.46, e_franceses=25.16, e_levanta=26.6, e_gira=29.2,
         e_respondeu=31.44, e_fortes=33.46, e_noite=36.8, e_radio=41.98, e_marco=45.78, e_alemaes=54.23, e_real=56.68, e_medalha=64.4, e_caido=70.5)
F = lambda t: math.floor(t * FPS + 0.5)
_cuts = [0, 365, 730, 1095, 1460, 1825, 2190]
_names = ['F1_campo', 'F2_tanque', 'F3_estrada', 'F4_noite', 'F5_rio', 'F6_veteranos']
class Shot:
    def __init__(self, name, a, b): self.name, self.a, self.b, self.t0, self.t1 = name, a, b, a / FPS, b / FPS
    @property
    def frames(self): return range(self.a, self.b)
SHOTS = [Shot(n, _cuts[i], _cuts[i + 1]) for i, n in enumerate(_names)]
BY_NAME = {s.name: s for s in SHOTS}
