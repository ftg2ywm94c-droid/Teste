"""Deixas de tensão do vídeo 32 (tempos em narracao/32_vozes/N1_palavras.json), pelo storyboard: pulso a partir de 13,7 s,
corte seco na pausa de 1 s (35,8–36,8 s), impacto em "susto" (39,0 s) e em "De novo" (42,1 s), pad grave no payoff,
silêncio a partir de 59,3 s (a voz fica sozinha na última frase)."""
END = 1851 / 30
CUES = [
    ('drone', 0.0, 4.1, 0.07),                       # "Caiu um Pix errado... custar o dobro."
    ('pulso', 13.7, 22.0, 100, 0.09),                # as mensagens chegando na rua
    ('relogio', 22.0, 28.1, 96, 0.1),                # o saldo, a mãe, ele devolve
    ('cluster', 32.3, 35.75, 0.07),                  # a sombra escolhe a sua chave -> corta seco na pausa de 1 s
    ('braam', 39.0, 0.2),                            # "susto"
    ('braam', 42.1, 0.22),                           # "De novo."
    ('coracao', 42.6, 48.0, 92, 0.1),                # o estorno oficial
    ('cluster', 48.0, 59.2, 0.08),                   # o payoff (pad grave)
]
WHOOSH_CORTES = False
