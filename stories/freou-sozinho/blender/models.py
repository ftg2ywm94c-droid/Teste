"""Ele freou sozinho e passou primeiro: objetos-herói no Blender 5.2.6 LTS (versão oficial), exportados como .npz.

Reaproveita os ajudantes de modelagem de stories/pagou-caro/blender/models.py (caixas arredondadas, cilindros,
texto espelhado, rodas com banda) sem rodar os modelos de lá. Convenção: X direita, Y frente (Z da engine), Z cima;
frente dos carros em -Y. Materiais (look.glsl): 123 lataria (trocada por instância), 110 vidro, 111 farol,
140 luz de freio apagada (vira 141 acesa na engine, carro a carro), 119 seta, 109 borracha, 108 metal claro,
125 placa, 102 asfalto, 103/104 faixas, 150 calçada de pedra, 151 meio-fio, 152-156 fachadas, 157 janela, 158 toldo.

Uso: cd stories/freou-sozinho/blender && blender -b --factory-startup --python models.py [-- hatch avenue ...]
"""

import math
import runpy
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

HERE = Path(__file__).resolve().parent
_argv = sys.argv
sys.argv = [_argv[0], "--", "__nenhum__"]  # carrega só os ajudantes
H = runpy.run_path(str(HERE.parent.parent / "pagou-caro" / "blender" / "models.py"), run_name="helpers")
sys.argv = _argv
OUT = HERE.parent / "assets"
OUT.mkdir(exist_ok=True)
H["export"].__globals__["OUT"] = OUT  # exporta para os assets deste vídeo
reset, rounded_box, cylinder, boolean, export = H["reset"], H["rounded_box"], H["cylinder"], H["boolean"], H["export"]
turned, tapered, text, wheel_model, set_mat = H["turned"], H["tapered"], H["text"], H["wheel_model"], H["set_mat"]


def hatch():
    """Hatch compacto do Rafa (3,9 m): estufa alta, para-brisa amplo, traseira reta com vigia, faróis, lanternas
    de freio separadas (140), retrovisores, para-choques, janela do motorista ABERTA (lado esquerdo, x<0) para o
    personagem 2D. Rodas exportadas à parte (giram na engine): x ±0.74, y -1.22 e 1.18, raio 0,31."""
    reset()
    tapered("lataria", (1.72, 3.85), (1.62, 3.7), 0.3, 0.86, (0, 0, 0), 0.28, 123)
    tapered("capo", (1.56, 0.8), (1.46, 0.6), 0.8, 0.95, (0, -1.42, 0), 0.12, 123, shift=0.08)
    # estufa SEM vidro (como o carro da vila): o motorista aparece de todo ângulo; o vidro é sugerido por frisos
    # brancos de reflexo no para-brisa, na vigia e nas janelas. Teto apoiado nas colunas A, B e C.
    tapered("teto", (1.4, 1.58), (1.32, 1.46), 1.38, 1.49, (0, 0.74, 0), 0.06, 123)

    def glint(name, a0, a1, w=0.035):
        a0, a1 = Vector(a0), Vector(a1)
        d = a1 - a0
        ob = rounded_box(name, (w, 0.012, d.length), (0, 0, 0), 0.006, 1, 125)
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
        ob.location = (a0 + a1) / 2

    def ws(x, u):  # ponto no plano do para-brisa (u=0 base, 1 topo)
        return (x, -0.955 + u * 0.97, 0.86 + u * 0.56)

    def rw(x, u):  # ponto no plano da vigia traseira
        return (x, 1.6 - u * 0.13, 0.86 + u * 0.56)

    glint("reflexo_pb1", ws(-0.42, 0.18), ws(-0.12, 0.8))
    glint("reflexo_pb2", ws(-0.24, 0.15), ws(-0.06, 0.5), 0.022)
    glint("reflexo_pb3", ws(0.3, 0.25), ws(0.48, 0.62), 0.022)
    glint("reflexo_vigia1", rw(0.15, 0.2), rw(0.42, 0.75))
    glint("reflexo_vigia2", rw(0.32, 0.18), rw(0.48, 0.45), 0.022)
    for sx in (-1, 1):  # um friso em cada janela lateral traseira
        glint(f"reflexo_lat{sx}", (sx * 0.74, 0.75, 0.95), (sx * 0.7, 1.15, 1.3), 0.03)
    rounded_box("moldura_pb", (1.5, 0.05, 0.05), (0, -0.955, 0.87), 0.02, 1, 109)
    for sx in (-1, 1):  # colunas A, B e C
        for y0, y1, z1x in ((-0.75, -0.08, 0.68), (0.5, 0.52, 0.66), (1.58, 1.42, 0.66)):
            a0 = Vector((sx * (0.78 if y0 < 1 else 0.77), y0, 0.86))
            a1 = Vector((sx * z1x, y1, 1.42))
            d = a1 - a0
            ob = rounded_box(f"coluna{sx}{y0}", (0.07, 0.1, d.length), (0, 0, 0), 0.02, 1, 123 if y0 != 0.5 else 109)
            ob.rotation_mode = "QUATERNION"
            ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
            ob.location = (a0 + a1) / 2
        x = sx * 0.85
        rounded_box(f"friso{sx}", (0.02, 0.025, 0.56), (x, 0.5, 0.66), 0.01, 1, 109)
        rounded_box(f"saia{sx}", (0.04, 1.9, 0.12), (x, 0.0, 0.36), 0.02, 1, 109)
        rounded_box(f"macaneta{sx}", (0.04, 0.16, 0.04), (x + 0.01 * sx, 0.3, 0.8), 0.015, 1, 108)
        rounded_box(f"espelho{sx}", (0.22, 0.12, 0.15), (sx * 0.93, -0.66, 1.0), 0.05, 2, 123)
        rounded_box(f"espelho_vidro{sx}", (0.18, 0.02, 0.11), (sx * 0.95, -0.6, 1.0), 0.02, 1, 110)
        for y in (-1.22, 1.18):
            cylinder(f"caixa{sx}{y}", 0.4, 0.12, (sx * 0.81, y, 0.33), rot=(0, math.pi / 2, 0), k=109, verts=24)
        rounded_box(f"farol{sx}", (0.44, 0.07, 0.2), (sx * 0.55, -1.93, 0.8), 0.06, 2, 111)
        rounded_box(f"seta{sx}", (0.12, 0.07, 0.12), (sx * 0.8, -1.9, 0.8), 0.03, 2, 119)
        rounded_box(f"freio{sx}", (0.2, 0.07, 0.36), (sx * 0.7, 1.93, 0.92), 0.05, 2, 140)
        rounded_box(f"re{sx}", (0.2, 0.072, 0.08), (sx * 0.7, 1.935, 0.7), 0.02, 1, 125)
    rounded_box("freio_alto", (0.5, 0.05, 0.06), (0, 1.47, 1.43), 0.02, 1, 140)
    rounded_box("grade", (0.8, 0.05, 0.14), (0, -1.94, 0.62), 0.04, 2, 109)
    rounded_box("parachoque", (1.72, 0.18, 0.2), (0, -1.94, 0.42), 0.07, 2, 109)
    rounded_box("parachoque_tras", (1.72, 0.18, 0.2), (0, 1.94, 0.45), 0.07, 2, 109)
    rounded_box("placa", (0.42, 0.02, 0.12), (0, -2.04, 0.44), 0.01, 1, 125)
    rounded_box("placa_tras", (0.42, 0.02, 0.12), (0, 1.95, 0.62), 0.01, 1, 125)
    rounded_box("banco", (0.5, 0.5, 0.55), (-0.38, 0.42, 0.75), 0.1, 3, 109)  # banco visto pela janela aberta
    rounded_box("volante_coluna", (0.06, 0.4, 0.06), (-0.38, -0.32, 0.76), 0.02, 1, 109)
    cylinder("volante", 0.14, 0.04, (-0.38, -0.5, 0.82), rot=(math.pi / 2 - 0.4, 0, 0), k=109, verts=20)
    export("hatch")
    for ob in list(bpy.context.scene.objects):  # carroceria leve para longe: mesma forma, ~1/4 dos triângulos
        if ob.type == "MESH" and ob.name not in ("banco", "volante", "volante_coluna"):
            d = ob.modifiers.new("lod", "DECIMATE")
            d.ratio = 0.22
        elif ob.type == "MESH":
            bpy.data.objects.remove(ob, do_unlink=True)
    export("hatch_lo")
    reset()
    wheel_model("pneu", 0.34, 0.22)
    export("hatch_wheel")
    reset()  # roda leve para os carros de longe (o gargalo é a contagem de triângulos)
    cylinder("pneu", 0.34, 0.22, (0, 0, 0), rot=(0, math.pi / 2, 0), k=109, verts=14)
    for sx in (-1, 1):
        cylinder(f"aro{sx}", 0.21, 0.02, (sx * 0.11, 0, 0), rot=(0, math.pi / 2, 0), k=108, verts=10)
    export("hatch_wheel_lo")


def avenue():
    """Módulo de avenida de 20 m: três faixas no mesmo sentido (10,5 m), meio-fio, calçada de pedra com juntas
    irregulares dos dois lados, faixas gastas, remendos no asfalto e um poste por lado."""
    reset()
    W, L = 10.5, 20.0
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=60, size=1)
    o = bpy.context.object
    o.scale = (W, L, 1)
    bpy.ops.object.transform_apply(scale=True)
    for v in o.data.vertices:
        v.co.z = 0.02 * (1 - (2 * v.co.x / W) ** 2) + 0.004 * math.sin(1.7 * v.co.x + 0.6 * v.co.y)
    set_mat(o, 102)
    rng = np.random.default_rng(3)
    for i in range(4):  # remendos
        x, y = rng.uniform(-4.5, 4.5), rng.uniform(-9, 9)
        turned(f"remendo{i}", (rng.uniform(0.8, 1.8), rng.uniform(0.6, 1.5), 0.012), (x, y, 0.028), 0.01, 1, 105,
               (0, 0, rng.uniform(0, 3)))
    for x in (-1.75, 1.75):  # tracejadas brancas gastas
        for y in np.arange(-9, 10, 6.0):
            rounded_box(f"tr{x}{y}", (0.14, 3.0, 0.012), (x, y, 0.03), 0.005, 1, 103)
    for x in (-5.0, 5.0):  # bordas
        rounded_box(f"borda{x}", (0.14, L, 0.012), (x, 0, 0.025), 0.005, 1, 104 if x < 0 else 103)
    for sx in (-1, 1):
        rounded_box(f"meiofio{sx}", (0.28, L, 0.2), (sx * 5.39, 0, 0.1), 0.04, 2, 151)
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=8, y_subdivisions=40, size=1)
        c = bpy.context.object
        c.scale = (3.4, L, 1)
        bpy.ops.object.transform_apply(scale=True)
        c.location = (sx * 7.23, 0, 0.19)
        set_mat(c, 150)
        # poste: base, coluna, braço e luminária
        y = -4.0 if sx < 0 else 6.0
        cylinder(f"base{sx}", 0.16, 0.5, (sx * 6.0, y, 0.44), k=108, verts=12)
        cylinder(f"poste{sx}", 0.08, 6.4, (sx * 6.0, y, 3.4), k=108, verts=12, bevel=0.02)
        rounded_box(f"braco{sx}", (1.5, 0.08, 0.08), (sx * 5.3, y, 6.55), 0.03, 2, 108)
        rounded_box(f"lum{sx}", (0.6, 0.28, 0.14), (sx * 4.55, y, 6.5), 0.05, 2, 109)
        rounded_box(f"lampada{sx}", (0.5, 0.22, 0.03), (sx * 4.55, y, 6.42), 0.01, 1, 111)
    export("avenue")


def facade():
    """Fachada de prédio baixo de miniatura (8 m), comércio no térreo com toldo; cor 152 trocada por instância."""
    reset()
    rounded_box("bloco", (8.0, 6.0, 9.0), (0, 3.0, 4.5), 0.08, 2, 152)
    rounded_box("platibanda", (8.2, 6.2, 0.4), (0, 3.0, 9.1), 0.05, 2, 105)
    for fl, z in enumerate((4.4, 6.9)):
        for x in (-2.6, 0.0, 2.6):
            rounded_box(f"janela{fl}{x}", (1.3, 0.08, 1.5), (x, -0.02, z), 0.04, 2, 157)
            rounded_box(f"peitoril{fl}{x}", (1.5, 0.2, 0.1), (x, -0.08, z - 0.8), 0.03, 1, 105)
    rounded_box("vitrine", (5.6, 0.08, 2.2), (-0.6, -0.02, 1.5), 0.04, 2, 157)
    rounded_box("porta", (1.1, 0.08, 2.4), (3.1, -0.02, 1.2), 0.04, 2, 109)
    for i in range(7):
        turned(f"toldo{i}", (1.12, 1.4, 0.06), (-3.36 + i * 1.12, -0.6, 2.95), 0.02, 1, 158 if i % 2 else 125, (0.35, 0, 0))
    export("facade")


ONLY = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for fn in (hatch, avenue, facade):
    if not ONLY or fn.__name__ in ONLY:
        fn()
