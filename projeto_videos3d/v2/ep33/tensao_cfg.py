"""Deixas de tensão do vídeo 33 (tempos em narracao/33_vozes/N1_palavras.json): drone no gancho, pulso no congresso,
relógio no dilema, coração no gole e no enjoo, cluster na visão do estômago, corte seco na pausa de 1 s (48,3–49,3 s),
braam em "Recusaram" e em "Nobel", silêncio na última frase."""
END = 1869 / 30
CUES = [
    ('drone', 0.0, 4.27, 0.07),                      # o copo borbulhando
    ('pulso', 4.27, 14.4, 96, 0.07),                 # o congresso
    ('braam', 12.64, 0.18),                          # "Recusaram."
    ('relogio', 14.4, 23.4, 92, 0.08),               # o dilema
    ('coracao', 23.5, 34.25, 88, 0.1),               # o gole, o hálito, o enjoo
    ('cluster', 39.0, 45.7, 0.07),                   # a visão do estômago
    ('subida', 46.5, 48.25, 0.08),                   # sobe até a pausa de 1 s -> corta seco
    ('braam', 55.18, 0.2),                           # "Nobel."
]
WHOOSH_CORTES = False
