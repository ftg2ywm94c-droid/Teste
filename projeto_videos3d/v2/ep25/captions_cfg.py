"""Legenda do vídeo 25 (pt): frases curtas no meio da tela, Poppins, amarelo nas palavras-chave. Maior que nos vídeos anteriores:
66% do tempo de exibição do canal é na TV (Studio, 01/12/2026), então a legenda precisa ser lida de longe."""
SPOKEN = True
ONE_WORD = False
LEG_TAGS = r'\fs92'
KEYPH = ['um míssil foi lançado', 'contra você', 'meia-noite', 'mais um míssil', 'um telefonema', 'armas nucleares', 'não bate', 'só cinco',
         'não mostra nada', 'você tem segundos', 'é um ataque', 'falha do sistema', 'sem ter certeza', 'enganando o satélite', 'uma bronca',
         'diário de bordo', 'em segredo', 'numa falha', 'Comenta A ou B']
HLW = ('1983', 'cinco', 'Petrov', 'Stanislav', '50%', '15')
LEG_MV = [(0.0, 99.0, 880)]
def HUD(wt): return []
def NOTES(wt): return [(0.0, 3.4, 'história de ficção · fatos reais', r'\an2')]
