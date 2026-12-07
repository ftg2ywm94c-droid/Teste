"""Deixas de tensão do vídeo 31 (tempos em narracao/31_vozes/N1_palavras.json). Suspense de tempestade: sobe no dilema,
na torre em chamas e no carro, corta seco na pausa antes da última vez e explode no raio do chapéu; some no pôr do sol."""
END = 1842 / 30
CUES = [
    ('drone', 0.0, 4.1, 0.09),                       # "Um raio caiu nele... o céu não tinha terminado."
    ('braam', 10.4, 0.14),                           # "E o raio caiu nele 7 vezes": começam os 7 raios
    ('relogio', 12.6, 21.3, 100, 0.15),              # o dilema A/B
    ('coracao', 21.4, 27.9, 96, 0.12),               # a torre pega fogo, ele desce correndo
    ('pulso', 27.9, 33.0, 104, 0.1),                 # o carro
    ('cluster', 38.5, 42.6, 0.07),                   # a floresta na tempestade
    ('subida', 42.7, 44.0, 0.16),                    # "E ele não podia parar." -> corta seco na pausa antes da reviravolta
    ('braam', 48.45, 0.24),                          # o raio no chapéu
    ('zumbido', 48.7, 1.6, 0.06),
]
WHOOSH_CORTES = False
