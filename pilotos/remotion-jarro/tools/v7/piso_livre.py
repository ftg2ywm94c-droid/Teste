"""Máscara do PISO LIVRE da imagem aprovada do palácio (onde um pé pode apoiar no chão): exclui jarros, banco/aparador,
bloco de pedra, braseiros, escadaria e plataforma da direita. Polígono medido na grade da imagem (px da imagem 1152x2048).
Saída: public/v7/piso_livre.png (branco = chão livre)."""
import numpy as np
from PIL import Image, ImageDraw
POLI = [(560, 792), (770, 792), (790, 845), (800, 950), (880, 950), (870, 905), (1075, 1170), (1075, 1400), (1152, 1460),
        (1152, 2048), (195, 2048), (195, 1565), (228, 1485), (228, 1292), (300, 1252), (372, 1245), (390, 1135),
        (392, 1045), (318, 1042), (338, 985), (470, 905), (470, 848), (530, 800)]
def mascara():
    im = Image.new('L', (1152, 2048), 0); ImageDraw.Draw(im).polygon(POLI, fill=255); return im
if __name__ == '__main__':
    mascara().save('public/v7/piso_livre.png'); print('ok')
