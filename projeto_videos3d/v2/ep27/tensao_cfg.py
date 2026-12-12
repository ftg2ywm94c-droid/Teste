"""Deixas de tensão do vídeo 27 (tempos em analysis/narracao/27_words.json): a ordem do GPS, a seta que insiste, a placa e a
estradinha, o sinal que some, o carro parado que acende os faróis, a escolha."""
END = 59.0
CUES = [
    ('drone', 0.0, 3.6, 0.16),                       # o gancho: "vire à direita, onde não tem rua"
    ('drone', 4.0, 12.1, 0.1),                       # a estrada, sozinho
    ('subida', 12.1, 21.1, 0.2),                     # a seta muda e insiste; você passa reto
    ('pulso', 21.8, 33.3, 84, 0.13),                 # recalcula, a placa, a estradinha, o sinal some, o rádio chia
    ('relogio', 33.3, 42.2, 116, 0.2),               # o carro parado, os faróis acendem, "vire agora"
    ('drone', 42.3, 49.0, 0.14),                     # A ou B
    ('drone', 49.0, 54.6, 0.1),
]
WHOOSH_CORTES = False
