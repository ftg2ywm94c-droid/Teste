"""Vídeo 24 "The Milkman's Watch" (canal You decide 3D, inglês; ficção baseada em fatos reais; roteiros/24_relogio_do_leiteiro.md) na skill Xavier:
teste_xavier/src/videos/relogio (RelogioShort). 3D em 1080x1920 NATIVO, UMA câmera contínua (ESTILO §10/§11): os "planos" abaixo
são só lotes de render, não cortes. Narração: narracao/24_narracao.mp3 (= narracao/24_vozes/N1.mp3, Spuds Oxley, eleven_v3, en)."""
import math
FPS = 30; END = 69.0          # TOTAL = 2070 quadros (f24.ts)
NATIVE = True
SFX_BUS = (1.6, 2)
LIMITER = 0.8
W_TENSAO = 0.35
RENDER_RES = '1080x1920 nativo (Remotion + three.js, skill Xavier)'
W = dict(e_1853=0.32, e_watch=3.2, e_milkman=3.88, e_died=6.88, e_noon=12.74, e_sun=14.22, e_ride=15.82, e_clock=18.2, e_conductor=20.5,
         e_checked=22.78, e_still=24.9, e_sidetrack=26.26, e_one=28.62, e_coming=30.16, e_another=31.8, e_met=34.64, e_valley=35.2,
         e_photo=38.56, e_slow=42.52, e_took=44.54, e_november=46.78, e_1883=48.0, e_reset=51.6, e_noon2=55.1, e_twice=56.76,
         e_zones=61.0, e_not=62.26, e_trains=64.68, e_would=66.44)
F = lambda t: math.floor(t * FPS + 0.5)
_cuts = [0, 345, 690, 1035, 1380, 1725, 2070]
_names = ['C1_estacao', 'C2_viagem', 'C3_encontro', 'C4_cascalho', 'C5_1883', 'C6_fusos']
class Shot:
    def __init__(self, name, a, b): self.name, self.a, self.b, self.t0, self.t1 = name, a, b, a / FPS, b / FPS
    @property
    def frames(self): return range(self.a, self.b)
SHOTS = [Shot(n, _cuts[i], _cuts[i + 1]) for i, n in enumerate(_names)]
BY_NAME = {s.name: s for s in SHOTS}
