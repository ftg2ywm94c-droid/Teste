"""Deixas de tensão do vídeo 34 (tempos em narracao/34_vozes/N1_palavras.json): leve e brincalhão no começo (sem drone pesado),
pulso quando o encarregado cobra, relógio nos dias passando, silêncio na pausa de 1 s (33,64–34,68 s: só cigarra),
cluster na rachadura, braam em "rachadura", nada na última frase."""
END = 1821 / 30
CUES = [
    ('pulso', 19.24, 23.2, 92, 0.06),                # "se atrasar a entrega, o desconto sai do seu bolso"
    ('relogio', 23.2, 33.5, 88, 0.06),               # dia 3 -> dia 7
    ('subida', 35.0, 37.25, 0.07),                   # "a parede bonita começou a falar"
    ('cluster', 37.3, 43.1, 0.08),                   # os estalos e a rachadura descendo
    ('braam', 39.6, 0.2),                            # "rachadura"
]
WHOOSH_CORTES = False
