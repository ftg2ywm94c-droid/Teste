"""Deixas de tensão do vídeo 35 (tempos em narracao/35_vozes/N1_palavras.json): braam no avião partindo, cluster na fuselagem abrindo,
coração quando ela acorda sozinha, subida antes da virada; silêncio na pausa de 1 s (55,69–56,7 s); nada na última frase."""
END = 1943 / 30
CUES = [
    ('braam', 1.82, 0.22),                           # "partiu o avião dela no meio"
    ('pulso', 10.67, 15.3, 96, 0.05),                # a tempestade pega o avião
    ('cluster', 13.4, 17.2, 0.08),                   # a fuselagem se abriu / sugadas pra fora
    ('braam', 14.37, 0.18),                          # "abriu"
    ('queda', 30.46, 0.2),                           # o baque no chão
    ('coracao', 31.9, 38.7, 64, 0.05),               # sozinha
    ('subida', 53.6, 55.6, 0.06),                    # "até avistar uma cabana de lenhadores"
]
WHOOSH_CORTES = False
