"""Legenda do vídeo 33 (pt), CLAUDE.md §6: 1 a 2 palavras por vez, branco em negrito com contorno preto, no terço inferior,
sem destaque, sem rodapé. Faixa fixa y≈1385–1500 (a câmera de f33.guardFrame guarda o personagem acima de y=1360).
Some nos cartões A/B (14,4–23,4 s) e CTA (58,5 s em diante)."""
SPOKEN = True
ONE_WORD = False
MAX_WORDS = 2
LEG_TAGS = r'\fs96'
KEYPH = []
HLW = ()
LEG_MV = [(0.0, 99.0, 420)]
LEG_HIDE = [(4.3, 5.06), (14.4, 23.4), (58.5, 99.0)]   # "Austrália" já está na etiqueta
def HUD(wt): return []
def NOTES(wt): return []      # o selo "HISTÓRIA DE FICÇÃO • FATOS REAIS" está na camada de títulos (mograph.py), uma vez só
LEG_FX = []
