"""Texturas PBR 2k (CC0, Poly Haven) para os cenários do Blender 5.2: cor, normal (OpenGL) e rugosidade.
Para as que levam a cor do projeto por cima (paredes pintadas, asfalto, calçada), gera também <nome>_alb_2k.jpg: a textura sem cor,
com média clara (0,9), para multiplicar pela cor do material sem escurecer o tom saturado da referência.
  python3 shorts/espinho/blender/baixar_texturas.py      →  public/tex/ph2k/
"""
import json, os, urllib.request
UA = {"User-Agent": "Mozilla/5.0 (cenarios-blender)"}
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA)).read()
from PIL import Image, ImageOps, ImageStat

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "public", "tex", "ph2k"))
os.makedirs(OUT, exist_ok=True)
ASSETS = ["asphalt_02", "concrete_pavement", "smooth_concrete_floor", "white_plaster_rough_01", "painted_plaster_wall", "red_brick_03", "granite_tile",
          "metal_plate", "wood_floor", "fabric_leather_02", "concrete_wall_008", "gravel_road", "sparse_grass", "rusty_metal_02", "plastered_wall_02"]
TINT = ["asphalt_02", "concrete_pavement", "smooth_concrete_floor", "white_plaster_rough_01", "painted_plaster_wall", "concrete_wall_008", "plastered_wall_02", "gravel_road", "sparse_grass", "wood_floor"]
for a in ASSETS:
    d = json.loads(get(f"https://api.polyhaven.com/files/{a}"))
    for k in ("Diffuse", "nor_gl", "Rough"):
        u = d[k]["2k"]["jpg"]["url"]; p = os.path.join(OUT, os.path.basename(u))
        if not os.path.exists(p): open(p, "wb").write(get(u))
    if a in TINT:
        g = ImageOps.grayscale(Image.open(os.path.join(OUT, f"{a}_diff_2k.jpg")))
        m = ImageStat.Stat(g).mean[0] / 255
        # contraste suave (detalhe sem manchas fortes) e média 0,9
        g = g.point(lambda v: max(0, min(255, int((0.9 + (v / 255 - m) * 0.8) * 255))))
        g.convert("RGB").save(os.path.join(OUT, f"{a}_alb_2k.jpg"), quality=92)
    print("ok", a)
