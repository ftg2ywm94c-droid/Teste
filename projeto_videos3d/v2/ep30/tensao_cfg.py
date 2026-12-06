"""Deixas de tensão do vídeo 30 (tempos em narracao/30_vozes/N1_palavras.json). É uma história de teimosia e espanto, não de terror:
pouca tensão, que sobe no dilema, no riso dos vizinhos e antes da reviravolta, e some no palácio pronto."""
END = 1890 / 30
CUES = [
    ('drone', 0.0, 3.4, 0.08),                       # "Ele tropeçou numa pedra. E decidiu construir um castelo."
    ('relogio', 12.6, 19.5, 100, 0.16),              # o dilema A/B
    ('pulso', 24.8, 28.3, 92, 0.1),                  # "velho louco enchendo o jardim de pedras"
    ('subida', 43.9, 45.9, 0.16),                    # "sem manual... na rua." -> corta seco na pausa antes da reviravolta
    ('braam', 46.9, 0.22),                           # "Anos depois": o palácio pronto
    ('cluster', 56.1, 57.4, 0.08),                   # "Não deixaram."
]
WHOOSH_CORTES = False
