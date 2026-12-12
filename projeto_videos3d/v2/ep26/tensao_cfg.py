"""Deixas de tensão do vídeo 26 (tempos em analysis/narracao/26_words.json): o andar que não existe, a descida, o corredor, o interfone, os 5 segundos."""
END = 61.0
CUES = [
    ('drone', 0.0, 2.6, 0.16),                       # o gancho: a porta abre no andar que não existe
    ('subida', 11.3, 16.5, 0.22),                    # "não tem botão treze... o visor marca: treze"
    ('drone', 16.6, 30.5, 0.14),                     # o corredor
    ('pulso', 30.5, 41.6, 84, 0.13),                 # o interfone chia, a voz, o térreo acende
    ('relogio', 41.7, 51.3, 120, 0.2),               # a porta fechando: cinco segundos, A ou B
    ('drone', 51.4, 57.0, 0.12),
]
WHOOSH_CORTES = False
