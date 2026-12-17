"""Deixas de tensão da calibração C1 (tempos em narracao/C1_vozes/N1_palavras.json): coração dentro do carro no primeiro dia,
subida enquanto os colegas esperam a batida, corte seco na pausa de 1 s (51,23–52,23 s); um braam leve em "Ela nunca veio"; nada no fim."""
END = 1820 / 30
CUES = [
    ('coracao', 23.4, 28.6, 92, 0.05),               # a ponta a um palmo do coração
    ('subida', 49.5, 51.2, 0.06),                    # os colegas esperaram a primeira batida
    ('braam', 52.25, 0.14),                          # "Ela nunca veio"
]
WHOOSH_CORTES = False
