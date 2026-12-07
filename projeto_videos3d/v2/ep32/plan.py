"""Vídeo 32 "O Pix que voltou duas vezes" (canal E se?, pt; ficção) na skill Xavier: teste_xavier/src/videos/pix (PixShort).
3D em 1080x1920 NATIVO. Os lotes seguem os planos de f32.SHOTS32. Narração: narracao/32_narracao.mp3 (= 32_vozes/N1.mp3, eleven_v3, pt).
PREVIA=1: monta a prévia com os quadros da prévia 540x960 (ampliados; não é o render final)."""
import math, os
FPS = 30; END = 1851 / 30     # TOTAL32 = 1851 quadros (61,7 s)
NATIVE = os.environ.get('PREVIA') != '1'
SFX_BUS = (1.6, 2)
LIMITER = 0.8
W_TENSAO = 0.45
RENDER_RES = '1080x1920 nativo (Remotion + three.js, skill Xavier)'
F = lambda t: math.floor(t * FPS + 0.5)
_t = [0, 4.1, 6.4, 9.55, 10.75, 13.7, 16.15, 19.6, 21.95, 25.3, 28.05, 32.3, 36.55, 39.4, 42.6, 48.0, 51.4, 55.7]
_cuts = [F(t) for t in _t] + [1851]
_names = ['L01_notificacao', 'L02_acorda', 'L03_saldo', 'L04_rosto', 'L05_mensagem', 'L06_rua', 'L07_chave_irmao', 'L08_de_novo',
          'L09_faixa_mae', 'L10_devolve', 'L11_dorme', 'L12_sombra', 'L13_susto', 'L14_debito', 'L15_contestacao', 'L16_duas_vezes',
          'L17_botao', 'L18_final']
class Shot:
    def __init__(self, name, a, b): self.name, self.a, self.b, self.t0, self.t1 = name, a, b, a / FPS, b / FPS
    @property
    def frames(self): return range(self.a, self.b)
SHOTS = [Shot(n, _cuts[i], _cuts[i + 1]) for i, n in enumerate(_names)]
BY_NAME = {s.name: s for s in SHOTS}
BLUR = []
