"""Deixas de tensão do vídeo 29 (tempos em narracao/29_vozes/N2_palavras.json): o gancho, o prata piscando, o homem que não perguntou o nome,
o dilema A/B, as travas e a vibração, o prata colado, o retrovisor, a perseguição, a explicação, o posto (alívio) e o prata de novo no fim."""
END = 1864 / 30
CUES = [
    ('drone', 0.0, 3.4, 0.14),                       # "Seu motorista chegou. Só que você já está dentro de outro carro."
    ('drone', 3.5, 8.6, 0.08),                       # a festa, o prata pisca
    ('subida', 9.6, 12.0, 0.18),                     # "não perguntou seu nome" -> corta seco no "E agora?"
    ('relogio', 12.6, 19.2, 110, 0.18),              # o dilema A/B
    ('pulso', 22.6, 27.0, 88, 0.13),                 # as travas, a vibração, "Tô logo atrás de vocês"
    ('coracao', 27.1, 34.5, 92, 0.2),                # o prata colado, o retrovisor, "Não olha pra trás"
    ('pulso', 34.6, 42.5, 112, 0.16),                # ele acelera; "você vê"
    ('drone', 44.1, 50.8, 0.08),                     # o posto: alívio
    ('cluster', 54.9, 57.8, 0.12),                   # "Do outro lado da rua, um carro prata pisca o farol."
]
WHOOSH_CORTES = False
