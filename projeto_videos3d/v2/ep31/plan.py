"""Vídeo 31 "O homem atingido por um raio 7 vezes" (canal E se?, pt; história real: Roy Sullivan, recorde do Guinness) na skill Xavier:
teste_xavier/src/videos/raio (RaioShort). 3D em 1080x1920 NATIVO; câmera em movimento em 99,9% dos quadros (camsim do ep31).
Os lotes abaixo seguem as 12 cenas (f31.SHOTS31). Narração: narracao/31_narracao.mp3 (= narracao/31_vozes/N1.mp3, eleven_v3, pt).
PREVIA=1: monta a prévia com os quadros da prévia 540x960 (ampliados; não é o render final)."""
import math, os
FPS = 30; END = 1842 / 30     # TOTAL31 = 1842 quadros (61,4 s)
NATIVE = os.environ.get('PREVIA') != '1'
SFX_BUS = (1.6, 2)
LIMITER = 0.8
W_TENSAO = 0.45
RENDER_RES = '1080x1920 nativo (Remotion + three.js, skill Xavier)'
F = lambda t: math.floor(t * FPS + 0.5)
_t = [0, 4.17, 6.8, 10.28, 12.6, 21.4, 27.9, 33.02, 38.47, 45.56, 52.23, 56.4]
_cuts = [F(t) for t in _t] + [1842]
_names = ['L01_gancho', 'L02_mirante', 'L03_trilha', 'L04_sete_raios', 'L05_dilema', 'L06_torre', 'L07_carro', 'L08_cabelo',
          'L09_floresta', 'L10_pescaria', 'L11_jarro', 'L12_final']
class Shot:
    def __init__(self, name, a, b): self.name, self.a, self.b, self.t0, self.t1 = name, a, b, a / FPS, b / FPS
    @property
    def frames(self): return range(self.a, self.b)
SHOTS = [Shot(n, _cuts[i], _cuts[i + 1]) for i, n in enumerate(_names)]
BY_NAME = {s.name: s for s in SHOTS}
BLUR = [(12.6, 21.3)]   # cartão A/B por cima do 3D desfocado
