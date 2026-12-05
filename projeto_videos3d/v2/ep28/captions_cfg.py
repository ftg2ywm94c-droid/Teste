"""Legenda do vídeo 28 (pt): frases curtas no meio da tela, Poppins, amarelo nas palavras-chave, grande (66% do tempo do canal é na TV)."""
SPOKEN = True
ONE_WORD = False
LEG_TAGS = r'\fs92'
KEYPH = ['ainda está queimando', 'uma piscina', 'explosão de vapor', 'abrir as válvulas', 'porão alagado', 'Água radioativa', 'escuro total',
         'voluntários', 'levanta a mão', 'Três homens', 'água no joelho', 'num cano', 'Eles abriram', 'Mentira', 'eu não sou herói', 'Comenta A ou B']
HLW = ('Chernobyl', 'Ananenko', 'Bespalov', 'Baranov')
LEG_MV = [(14.6, 16.5, 1180), (26.6, 37.0, 1180), (40.2, 42.7, 1180), (44.3, 44.95, 1180), (0.0, 99.0, 640)]   # abaixo do rosto; acima da cabeça nos cartões A/B e closes
LEG_HIDE = [(56.3, 99.0)]   # o cartão final já diz "COMENTA A OU B"
def HUD(wt): return []
def NOTES(wt): return [(0.0, 3.4, 'história de ficção · fatos reais', r'\an2')]
