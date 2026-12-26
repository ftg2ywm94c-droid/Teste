"""Candidatos de thumbnail 1080x1920 sem legenda: python thumbs.py <história> nome=t [nome=t ...]
Grava out/<nome>.png e out/<nome>-120px.png (conferência em miniatura). Rodar da raiz da engine (PYTHONPATH=$PWD)."""
import runpy, sys
from pathlib import Path
import cv2 as cv
from engine.renderer import Renderer

folder = Path(sys.argv[1]).resolve()
scene = runpy.run_path(str(folder / "scene.py"))["scene"]
r = Renderer(scene, 1080, [])                     # sem palavras = sem legenda queimada
try:
    for arg in sys.argv[2:]:
        name, t = arg.split("=")
        f = round(float(t) * scene.fps)
        im = r.draw(f)                            # mesma amostragem do render (não é o still rápido)
        cv.imwrite(str(folder / "out" / f"{name}.png"), im)
        small = cv.resize(im, (120, 213), interpolation=cv.INTER_AREA)
        cv.imwrite(str(folder / "out" / f"{name}-120px.png"), small)
        print(name, t, im.shape)
finally:
    r.ctx.release()
