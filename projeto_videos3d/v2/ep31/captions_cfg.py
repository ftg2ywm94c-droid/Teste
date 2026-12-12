"""Legenda do vídeo 31 (pt), CLAUDE.md §6: 1 a 2 palavras por vez (3 só quando são curtas), branco em negrito com contorno preto,
no terço inferior, sem destaque em amarelo, sem texto de rodapé. Some nos cartões A/B (12,6–21,3 s) e CTA (57,9 s em diante)."""
SPOKEN = True
ONE_WORD = False
MAX_WORDS = 2
LEG_TAGS = r'\fs96'
KEYPH = []
HLW = ()
LEG_MV = [(0.0, 99.0, 420)]   # faixa fixa: caixa da legenda de y≈1385 a 1500; a câmera (f31.guardFrame) mantém o guarda acima de y=1360
LEG_HIDE = [(12.6, 21.3), (57.9, 99.0)]
def HUD(wt): return []
def NOTES(wt): return []      # o selo "HISTÓRIA DE FICÇÃO • FATOS REAIS" está na camada de títulos (mograph.py), uma vez só
LEG_FX = []
BLOCKS = '''Um raio | caiu nele. | Ele sobreviveu. | Mas o céu | não tinha | terminado. |
Roy Sullivan | era guarda | de um parque | nas montanhas. | O trabalho | dele | era andar | na mata, | no sol | e na chuva. | E o raio | caiu nele | 7 vezes. |
E se | fosse você? | A: | você sai | na tempestade. | B: | você fica | em casa. | Sair é | arriscar | a vida. | Ficar é | abandonar | o parque. |
Uma vez, | ele se escondeu | numa torre. | O raio | incendiou | a torre. | Ele correu | para fora — | e o raio | pegou ele | na perna. |
Depois, | o raio | pegou ele | dentro | do carro. | Apagou ele. | Queimou | as sobrancelhas | e o relógio. | E o cabelo | dele | pegou fogo. |
Ele passou | a andar | com uma lata | d'água. | O raio | parecia | seguir ele. |
Você vê: | o raio | não escolhe. | Quem trabalha | na mata, | no meio | da tempestade, | vira alvo. | E ele | não podia | parar. |
Aí veio | a última vez. | Ele estava | pescando. | O raio caiu | na cabeça | dele | e desceu | pelo peito. | E ele | sobreviveu. | O raio | nunca | matou ele. |
Até hoje, | o recorde | é só dele. | Sobreviveu | a todas. | E você, | sairia | na tempestade? | Comenta | A ou B.'''
