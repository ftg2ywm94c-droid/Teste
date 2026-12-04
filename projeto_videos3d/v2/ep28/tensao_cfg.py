"""Deixas de tensão do vídeo 28 (tempos em analysis/narracao/28_words.json): o reator queimando, o medo da explosão de vapor,
o porão alagado e escuro, a escolha, os três na água, as válvulas, a verdade sobre os três."""
END = 59.5
CUES = [
    ('drone', 0.0, 5.4, 0.16),                       # o gancho: o reator queimando, a piscina
    ('drone', 5.6, 10.0, 0.1),                       # Chernobyl, maio de 1986
    ('subida', 10.1, 15.6, 0.2),                     # o medo: a explosão de vapor
    ('pulso', 15.8, 24.4, 84, 0.13),                 # as válvulas lá embaixo, o porão alagado, escuro total
    ('relogio', 24.6, 31.8, 116, 0.2),               # voluntários; A ou B
    ('pulso', 31.9, 44.2, 92, 0.15),                 # os três na água, a lanterna, o cano, abriram
    ('drone', 44.3, 54.3, 0.12),                     # a internet mente; a verdade
    ('drone', 54.4, 57.7, 0.12),
]
WHOOSH_CORTES = False
