"""Legenda do vídeo 29 (pt), CLAUDE.md v2 §6: 1 a 2 palavras por vez, branco em negrito com contorno preto, no terço inferior,
sem destaque em amarelo, sem texto de rodapé. Some nos cartões A/B (12,0–19,3 s) e CTA (57,9 s em diante), que já mostram o texto."""
SPOKEN = True
ONE_WORD = False
MAX_WORDS = 2
LEG_TAGS = r'\fs96'
KEYPH = []
HLW = ()
LEG_MV = [(27.14, 30.4, 1420), (34.3, 36.2, 1420), (43.0, 46.9, 1420)]   # pente fino no MP4: acima dos faróis estourados do prata e do asfalto claro, no céu escuro
LEG_HIDE = [(12.0, 19.3), (57.9, 99.0)]
def HUD(wt): return []
def NOTES(wt): return []      # o selo "HISTÓRIA DE FICÇÃO" está na camada de títulos (mograph.py), uma vez só
LEG_FX = [(43.0, 52.9, r'\bord10\shad6\4c&H000000&\4a&H20&')]   # pente fino no MP4: chão branco do posto e "Desce"; contorno grosso + sombra escura
