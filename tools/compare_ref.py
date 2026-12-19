"""Comparação lado a lado: referência (linha de cima) x nosso vídeo (linha de baixo) nos tempos pedidos.
Uso: python compare_ref.py <referencia.mp4> <nosso.mp4> <saida.jpg> <t1> <t2> ...
     um tempo "48.5:34.6" compara o 48,5 s da referência com o 34,6 s do nosso (planos equivalentes).
"""
import sys

import cv2 as cv
import numpy as np

ref, ours, out = sys.argv[1:4]
pairs = [tuple(float(y) for y in x.split(":")) if ":" in x else (float(x), float(x)) for x in sys.argv[4:]]
H = 640


def grab(path, t):
    c = cv.VideoCapture(path)
    fps = c.get(cv.CAP_PROP_FPS) or 30
    n = int(c.get(cv.CAP_PROP_FRAME_COUNT))
    c.set(cv.CAP_PROP_POS_FRAMES, min(int(round(t * fps)), n - 1))
    ok, im = c.read()
    if not ok:
        im = np.zeros((H, H * 9 // 16, 3), np.uint8)
    return cv.resize(im, (H * im.shape[1] // im.shape[0], H), interpolation=cv.INTER_AREA)


def label(im, text):
    for col, w in (((0, 0, 0), 5), ((255, 255, 255), 2)):
        cv.putText(im, text, (10, 30), cv.FONT_HERSHEY_SIMPLEX, 0.75, col, w, cv.LINE_AA)
    return im


rows = []
for i, (name, path) in enumerate((("REFERENCIA", ref), ("E SE? rascunho", ours))):
    rows.append(np.hstack([label(grab(path, p[i]), f"{name} {p[i]:g}s") for p in pairs]))
img = np.vstack(rows)
cv.putText(img, "NAO POSTAR - calibracao privada", (10, img.shape[0] - 14), cv.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2,
           cv.LINE_AA)
cv.imwrite(out, img, [cv.IMWRITE_JPEG_QUALITY, 88])
print(out, img.shape)
