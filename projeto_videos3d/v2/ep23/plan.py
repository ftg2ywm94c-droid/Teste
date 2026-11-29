"""Vídeo 23 "O graveto que ninguém conseguia falsificar" (ficção baseada em fatos reais; roteiros/23_bastoes.md) na skill Xavier:
teste_xavier/src/videos/bastoes (BastoesShort). 3D em 1080x1920 NATIVO, UMA câmera contínua (ESTILO §10/§11): os "planos" abaixo
são só lotes de render, não cortes. Narração: narracao/23_narracao.mp3 (= narracao/23_vozes/N3.mp3, Luciano, eleven_v3, pt)."""
import math
FPS = 30; END = 68.2          # TOTAL = 2046 quadros (f23.ts)
NATIVE = True
SFX_BUS = (1.6, 2)
LIMITER = 0.8
W_TENSAO = 0.35
RENDER_RES = '1080x1920 nativo (Remotion + three.js, skill Xavier)'
W = dict(e_moedas=1.9, e_pau=5.66, e_corte=7.74, e_racha=11.04, e_metade=13.2, e_meses=15.54, e_aqui=17.38, e_faltam=19.12,
         e_avental=24.06, e_tesouro=25.78, e_encaixou=29.12, e_outros=34.2, e_madeira=36.42, e_seiscentos=41.32, e_1826=45.28,
         e_carrocas=48.3, e_1834=50.3, e_fornalhas=53.62, e_dutos=56.04, e_noite=58.38, e_fogo=60.56, e_sistema=61.52, e_voce=65.22)
F = lambda t: math.floor(t * FPS + 0.5)
_cuts = [0, 341, 682, 1023, 1364, 1705, 2046]
_names = ['B1_moinho', 'B2_volta', 'B3_tesouro', 'B4_anos', 'B5_porao', 'B6_incendio']
class Shot:
    def __init__(self, name, a, b): self.name, self.a, self.b, self.t0, self.t1 = name, a, b, a / FPS, b / FPS
    @property
    def frames(self): return range(self.a, self.b)
SHOTS = [Shot(n, _cuts[i], _cuts[i + 1]) for i, n in enumerate(_names)]
BY_NAME = {s.name: s for s in SHOTS}
