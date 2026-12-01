"""Deixas de tensão do vídeo 24 (tempos em analysis/narracao/24_words.json): suspense crescendo até o encontro, depois alívio e curiosidade."""
END = 69.0
CUES = [
    ('subida', 5.4, 6.9, 0.25),                      # "And fourteen people died."
    ('pulso', 24.9, 34.4, 78, 0.14),                 # "Still time..." até o encontro: o coração acelera
    ('subida', 30.0, 34.4, 0.3),                     # "And coming the other way... another train."
    ('cluster', 40.2, 42.6, 0.2),                    # "The milkman's watch... was slow."
    ('subida', 55.0, 56.8, 0.22),                    # "noon happened twice"
]
WHOOSH_CORTES = False   # os 'planos' do 24 são lotes de render, não cortes
