"""O jarro vazio derrubou o rival: modelos-herói no Blender 5.2.6 LTS (versão oficial), exportados como .npz.

Escala da engine: boneco ~3,3 m. Convenção: X direita, Y frente (Z da engine), Z cima. Coordenadas do mundo
(salão, terra, muralha) ou locais com origem no apoio (jarro, pedestal, props).

Mapa: salão de pedra sem teto (sol dourado entra por cima) x -9..9, y -8..4; janela em arco no fundo (x -2..2);
pedestal no centro (0, -0,7); laje articulada atrás (x 0,2..1,7, y -4,2..-2,6) com dobradiça no lado de trás;
terra solta do lado direito da laje (x 1,75..3,6); trilhos da grade de madeira (x 0..7,8). Sob o piso, a terra em
corte (frente aberta em y 4): túnel x -1,5..15,5 e adega x 15,5..23,5. Muralha com 12 postos subindo o morro atrás.

Materiais (look.glsl): 200 barro do jarro (símbolos, rachaduras e poeira pintados), 201 interior escuro do jarro,
202 parede de pedra, 203 piso de pedra, 204 pedra clara (pedestal, laje, mesinha), 205 terra em camadas,
206 terra solta, 112 madeira, 208 vidro, 209 água, 210 chama de lamparina, 109 metal escuro, 212 bronze do sino,
213 corda, 214 tecido magenta, 215 retrato, 216 pedra da muralha, 217 morro.

Uso: cd stories/jarro-vazio/blender && blender -b --factory-startup --python models.py [-- jarro ...]
"""

import math
import runpy
import sys
from pathlib import Path

import bpy
import bmesh  # noqa: F401
from mathutils import Vector  # noqa: F401

HERE = Path(__file__).resolve().parent
_argv = sys.argv
sys.argv = [_argv[0], "--", "__nenhum__"]
H = runpy.run_path(str(HERE.parent.parent / "pagou-caro" / "blender" / "models.py"), run_name="helpers")
sys.argv = _argv
OUT = HERE.parent / "assets"
OUT.mkdir(exist_ok=True)
H["export"].__globals__["OUT"] = OUT
reset, rounded_box, cylinder, boolean, export, set_mat = (H[k] for k in ("reset", "rounded_box", "cylinder", "boolean", "export", "set_mat"))


def mesh(name, V, F, k):
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    set_mat(o, k)
    return o


def lathe(name, prof, k, n=48, loc=(0, 0, 0), close_axis=True):
    """Superfície de revolução do perfil [(r, z), ...] em volta de Z."""
    V, F = [], []
    m = len(prof)
    for i in range(n):
        a = 2 * math.pi * i / n
        V += [(loc[0] + r * math.cos(a), loc[1] + r * math.sin(a), loc[2] + z) for r, z in prof]
    for i in range(n):
        j = (i + 1) % n
        for s in range(m - 1):
            F.append((i * m + s, j * m + s, j * m + s + 1, i * m + s + 1))
    return mesh(name, V, F, k)


def tube(name, pts, r, k, ring=10):
    """Tubo ao longo de uma polilinha (alças, corda)."""
    V, F = [], []
    for i, p in enumerate(pts):
        a = Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])
        t = a.normalized()
        u = t.cross(Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))).normalized()
        v = t.cross(u)
        for j in range(ring):
            th = 2 * math.pi * j / ring
            V.append(tuple(Vector(p) + r * (math.cos(th) * u + math.sin(th) * v)))
    for i in range(len(pts) - 1):
        for j in range(ring):
            jj = (j + 1) % ring
            F.append((i * ring + j, i * ring + jj, (i + 1) * ring + jj, (i + 1) * ring + j))
    o = mesh(name, V, F, k)
    return o


def box(name, x0, x1, y0, y1, z0, z1, k, bevel=0.0):
    o = rounded_box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), bevel, 3, k)
    if not bevel:
        o.modifiers.clear()
    return o


def apply_all():
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and o.modifiers:
            bpy.context.view_layer.objects.active = o
            for md in list(o.modifiers):
                bpy.ops.object.modifier_apply(modifier=md.name)


# ------------------------------------------------------------------------------------------------- jarro
def jarro():
    """Jarro de barro oco: base plana (r 0,36), corpo largo (r 0,64), gargalo estreito, boca r 0,22 com lábio;
    duas alças na frente/atrás (Y), longe do lado de Rafael (-X). Altura 1,50; origem = centro da base."""
    reset()
    out = [(0.0, 0.0), (0.34, 0.0), (0.38, 0.015), (0.40, 0.05), (0.47, 0.16), (0.56, 0.32), (0.62, 0.50),
           (0.64, 0.66), (0.61, 0.84), (0.53, 1.00), (0.40, 1.13), (0.28, 1.23), (0.205, 1.31), (0.20, 1.38),
           (0.225, 1.44), (0.255, 1.47), (0.26, 1.50)]
    inn = [(0.215, 1.50), (0.205, 1.47), (0.165, 1.40), (0.16, 1.31), (0.24, 1.21), (0.36, 1.11), (0.48, 0.98),
           (0.56, 0.82), (0.585, 0.66), (0.56, 0.48), (0.49, 0.30), (0.38, 0.16), (0.22, 0.09), (0.0, 0.08)]
    lathe("jarro_fora", out, 200, 64)
    lathe("jarro_dentro", inn, 201, 64)
    for s in (-1, 1):   # alças: do ombro ao gargalo, arco para fora
        pts = []
        for i in range(13):
            u = i / 12
            a = math.pi * u
            r = 0.48 + 0.16 * math.sin(a) - 0.24 * u
            z = 1.04 + 0.30 * u + 0.10 * math.sin(a)
            pts.append((0.0, s * r, z))
        tube(f"alca{s}", pts, 0.042, 200, 12)
    export("jarro")


def pedestal():
    """Pedestal baixo de pedra maciça 1,6 x 1,6, topo a 0,72 m; origem = centro no chão."""
    reset()
    box("plinto", -0.85, 0.85, -0.85, 0.85, 0.0, 0.12, 204, 0.03)
    box("corpo", -0.72, 0.72, -0.72, 0.72, 0.12, 0.60, 204, 0.04)
    box("tampa", -0.80, 0.80, -0.80, 0.80, 0.60, 0.72, 204, 0.03)
    export("pedestal")


def laje():
    """Laje articulada 1,5 x 1,6 x 0,25; origem = dobradiça (meio do lado de trás, topo). Engine gira em X."""
    reset()
    box("laje", -0.75, 0.75, 0.0, 1.6, -0.25, 0.0, 204, 0.03)
    for x in (-0.45, 0.45):
        cylinder(f"dob{x}", 0.07, 0.28, (x, 0.0, -0.05), (0, math.pi / 2, 0), 109, 16)
    cylinder("argola", 0.09, 0.03, (0.0, 1.35, 0.005), (0, 0, 0), 109, 16)
    export("laje")


def terra_solta():
    """Remendo de terra solta (x 1,75..3,6 · y -4,2..-2,6 no mundo), origem no centro, topo levemente abaulado."""
    reset()
    V, F = [], []
    nx, ny = 10, 9
    for i in range(nx + 1):
        for j in range(ny + 1):
            x, y = -0.925 + 1.85 * i / nx, -0.8 + 1.6 * j / ny
            e = (1 - (2 * i / nx - 1) ** 2) * (1 - (2 * j / ny - 1) ** 2)
            V.append((x, y, 0.035 * e + 0.012 * math.sin(7 * x + 3 * y)))
    for i in range(nx):
        for j in range(ny):
            a = i * (ny + 1) + j
            F.append((a, a + ny + 1, a + ny + 2, a + 1))
    o = mesh("terra", V, F, 206)
    s = o.modifiers.new("sol", "SOLIDIFY")
    s.thickness = 0.4
    export("terra_solta")


# ------------------------------------------------------------------------------------------------- salão
def salao():
    reset()
    # piso (laje de 0,5) com o buraco da laje + terra solta
    piso = box("piso", -9.0, 9.0, -8.0, 4.0, -0.5, 0.0, 203)
    boolean(piso, box("furo", 0.2, 3.6, -4.2, -2.6, -1.0, 0.5, 203))
    boolean(piso, box("rasgo", 1.02, 1.28, -2.62, -2.28, -0.42, 0.5, 203))   # rasgo do fulcro da alavanca
    # trilhos embutidos da grade (topo rente ao piso), atravessando o buraco como vigas
    for y in (-4.15, -2.65):
        box(f"trilho{y}", 0.0, 7.8, y - 0.05, y + 0.05, -0.09, 0.0, 109)
    # paredes (8 m) com janela em arco no fundo
    fundo = box("fundo", -9.6, 9.6, -8.6, -8.0, 0.0, 8.0, 202)
    c1 = box("vao", -2.0, 2.0, -9.0, -7.6, 1.4, 4.6, 202)
    c2 = cylinder("arco", 2.0, 1.4, (0, -8.3, 4.6), (math.pi / 2, 0, 0), 202, 48)
    boolean(fundo, c1)
    boolean(fundo, c2)
    box("peitoril", -2.25, 2.25, -8.75, -7.85, 1.25, 1.45, 204, 0.03)
    for i, a in enumerate([math.pi * t / 16 for t in range(17)]):   # aduelas do arco (pedra clara)
        x, z = 2.18 * math.cos(a), 4.6 + 2.18 * math.sin(a)
        o = box(f"aduela{i}", -0.14, 0.14, -8.7, -7.9, -0.2, 0.2, 204, 0.02)
        o.location = (x, 0, z)
        o.rotation_euler = (0, -a, 0)
    box("esq", -9.6, -9.0, -8.6, 4.0, 0.0, 8.0, 202)
    box("dir", 9.0, 9.6, -8.6, 4.0, 0.0, 8.0, 202)
    # rodapé e cornija
    box("rodape_f", -9.0, 9.0, -8.0, -7.88, 0.0, 0.35, 204, 0.02)
    box("rodape_e", -9.0, -8.88, -8.0, 4.0, 0.0, 0.35, 204, 0.02)
    box("rodape_d", 8.88, 9.0, -8.0, 4.0, 0.0, 0.35, 204, 0.02)
    box("corn_f", -9.7, 9.7, -8.75, -7.85, 7.75, 8.1, 204, 0.03)
    box("corn_e", -9.75, -8.85, -8.75, 4.0, 7.75, 8.1, 204, 0.03)
    box("corn_d", 8.85, 9.75, -8.75, 4.0, 7.75, 8.1, 204, 0.03)
    # pilastras no fundo
    for x in (-6.0, -3.4, 3.4, 8.2):
        box(f"pil{x}", x - 0.35, x + 0.35, -8.0, -7.7, 0.0, 7.75, 204, 0.03)
    # lamparinas de parede (suporte de metal, cuia de bronze, chama)
    for (x, y, nx, ny) in ((4.7, -7.95, 0, 1), (6.9, -7.95, 0, 1), (-8.95, -2.0, 1, 0), (8.95, -2.0, -1, 0), (-8.95, 1.8, 1, 0)):
        bx, by = x + 0.35 * nx, y + 0.35 * ny
        tube(f"sup{x}{y}", [(x, y, 3.3), (x + 0.2 * nx, y + 0.2 * ny, 3.35), (bx, by, 3.55)], 0.03, 109, 8)
        lathe(f"cuia{x}{y}", [(0.0, 0.0), (0.12, 0.02), (0.18, 0.10), (0.2, 0.16)], 212, 20, (bx, by, 3.5))
        lathe(f"chama{x}{y}", [(0.0, 0.0), (0.08, 0.06), (0.07, 0.16), (0.03, 0.27), (0.0, 0.32)], 210, 16, (bx, by, 3.62))
    # sino e cordas no fundo à esquerda da janela (perto de onde o Prefeito ouve pela parede)
    SX, GX = -5.3, -4.45
    tube("braco_sino", [(SX, -7.95, 6.2), (SX, -7.3, 6.25), (SX, -7.0, 6.1)], 0.05, 109, 8)
    lathe("sino", [(0.0, -0.02), (0.30, 0.0), (0.33, 0.06), (0.27, 0.18), (0.22, 0.45), (0.20, 0.62), (0.12, 0.70), (0.0, 0.72)], 212, 40, (SX, -7.0, 5.15))
    cylinder("badalo", 0.06, 0.4, (SX, -7.0, 5.15), (0, 0, 0), 109, 12)
    tube("corda_sino", [(SX, -7.0, 5.0), (SX, -7.02, 3.0), (SX, -7.05, 1.75)], 0.035, 213, 8)
    lathe("pega_sino", [(0.0, 0.0), (0.07, 0.02), (0.08, 0.16), (0.0, 0.2)], 112, 12, (SX, -7.05, 1.57))
    cylinder("roldana", 0.22, 0.12, (GX, -7.8, 6.0), (math.pi / 2, 0, 0), 109, 20)
    tube("corda_grade", [(GX, -7.68, 5.8), (GX, -7.6, 3.0), (GX, -7.55, 1.75)], 0.035, 213, 8)
    lathe("pega_grade", [(0.0, 0.0), (0.07, 0.02), (0.08, 0.16), (0.0, 0.2)], 112, 12, (GX, -7.55, 1.57))
    tube("corda_alto", [(GX, -7.8, 6.22), (2.0, -7.85, 7.4), (7.9, -7.85, 7.4), (7.9, -7.8, 0.3)], 0.03, 213, 8)
    cylinder("roldana2", 0.18, 0.1, (7.9, -7.8, 7.4), (math.pi / 2, 0, 0), 109, 20)
    # fulcro da alavanca na frente da laje (bloco de pedra com pino de ferro)
    for x in (1.04, 1.26):   # mancais de ferro do pino, dentro do rasgo (pino a 5 cm abaixo do piso)
        box(f"mancal{x}", x - 0.02, x + 0.02, -2.52, -2.38, -0.40, -0.02, 109)
    export("salao")


def terra():
    """Terra em corte sob o salão e à direita dele, com o túnel e a adega abertos na frente (y 4)."""
    reset()
    t = box("terra", -9.0, 24.0, -8.0, 4.0, -6.5, -0.5, 205)
    boolean(t, rounded_box("tunel", (17.0, 10.0, 4.5), (7.0, 0.0, -2.75), 0.6, 4, 205))
    boolean(t, rounded_box("adega", (8.0, 10.6, 4.6), (19.6, -0.2, -2.8), 0.45, 4, 205))
    box("chao_fora", 9.6, 24.0, -8.6, 4.0, -0.5, 0.0, 205)
    # montinhos de terra no túnel (o grande recebe o Rival)
    for (x, y, r, h) in ((2.7, -3.4, 0.80, 0.62), (-0.9, -1.0, 0.7, 0.45), (5.9, -1.6, 0.8, 0.55), (9.5, -3.0, 0.9, 0.5), (12.6, -0.4, 0.6, 0.35)):
        # perfil de monte de terra fofa: base larga, sobe em curva e arredonda no topo (o Rival senta no alto)
        prof = [(r * (1 - i / 10), h * (1 - (1 - i / 10) ** 1.6)) for i in range(11)]
        prof = [(0.0 if p[0] < 1e-3 else p[0], p[1]) for p in prof]
        lathe(f"monte{x}", [(r * 1.05, -0.05)] + prof, 206, 28, (x, y, -5.0))
    # escoras de madeira no túnel
    for x in (-0.6, 4.2, 8.6, 13.0):
        box(f"esc_e{x}", x - 0.12, x + 0.12, -4.9, -4.66, -5.0, -0.5, 112, 0.02)
        box(f"esc_t{x}", x - 0.14, x + 0.14, -4.9, 3.8, -0.78, -0.54, 112, 0.02)
    export("terra")


def adega():
    """Adega do Rival na outra ponta do túnel: barris, escada para o alçapão, capa magenta no cabide, retrato."""
    reset()
    for i, (x, y) in enumerate(((17.0, -4.2), (18.7, -4.2), (20.4, -4.3), (17.8, -2.4))):
        prof = [(0.0, 0.0), (0.62, 0.0), (0.72, 0.4), (0.78, 0.8), (0.72, 1.2), (0.62, 1.6), (0.0, 1.6)]
        lathe(f"barril{i}", prof, 112, 32, (x, y, -5.0))
        for z in (0.18, 0.62, 0.98, 1.42):
            r = 0.64 + 0.14 * math.sin(math.pi * z / 1.6)
            lathe(f"aro{i}{z}", [(r, 0.0), (r + 0.02, 0.0), (r + 0.02, 0.07), (r, 0.07)], 109, 32, (x, y, -5.0 + z))
    # escada encostada na parede do fundo até o alçapão
    for s in (-0.38, 0.38):
        tube(f"banzo{s}", [(22.0 + s, -4.55, -5.0), (22.0 + s, -5.2, -0.8)], 0.06, 112, 8)
    for i in range(1, 9):
        z = -5.0 + 0.48 * i
        y = -4.55 - 0.65 * (z + 5.0) / 4.2
        tube(f"degrau{i}", [(21.6, y, z), (22.4, y, z)], 0.045, 112, 8)
    box("alcapao", 21.3, 22.7, -5.6, -4.2, -0.62, -0.5, 112, 0.02)
    # cabide e capa magenta
    tube("cabide", [(15.95, -3.0, -1.6), (16.3, -3.0, -1.6)], 0.04, 109, 8)
    V, F = [], []
    for i in range(9):
        z = -1.65 - 2.0 * i / 8
        w = 0.35 + 0.35 * i / 8
        for j in range(7):
            y = -3.0 + w * (j / 3 - 1)
            V.append((16.32 + 0.06 * math.sin(j * 1.3 + i * 0.6) + 0.03 * i / 8, y, z))
    for i in range(8):
        for j in range(6):
            a = i * 7 + j
            F.append((a, a + 1, a + 8, a + 7))
    o = mesh("capa", V, F, 214)
    o.modifiers.new("s", "SOLIDIFY").thickness = 0.04
    # retrato do Rival na parede do fundo: moldura dourada + tela pintada (look.glsl)
    box("moldura", 18.0, 20.4, -5.5, -5.38, -3.9, -1.0, 212, 0.03)
    box("tela", 18.2, 20.2, -5.4, -5.3, -3.7, -1.2, 215)
    export("adega")


def props():
    """Mesinha de pedra + tigela com água, taça do Rival, copo do Prefeito, cadeira, grade, alavanca, pá."""
    reset()
    box("pe", -0.22, 0.22, -0.22, 0.22, 0.0, 1.0, 204, 0.03)
    box("tampo", -0.55, 0.55, -0.5, 0.5, 1.0, 1.14, 204, 0.03)
    box("base", -0.4, 0.4, -0.4, 0.4, 0.0, 0.1, 204, 0.03)
    export("mesinha")
    reset()
    lathe("tigela_f", [(0.0, 0.0), (0.16, 0.0), (0.24, 0.05), (0.32, 0.16), (0.34, 0.22)], 200, 40)
    lathe("tigela_d", [(0.30, 0.22), (0.28, 0.16), (0.2, 0.07), (0.0, 0.05)], 201, 40)
    lathe("borda", [(0.30, 0.22), (0.34, 0.22)], 200, 40)
    export("tigela")
    reset()
    lathe("agua", [(0.0, 0.0), (0.285, 0.0)], 209, 48)
    export("agua")
    reset()   # taça: pé, haste, cálice (origem = base do pé)
    lathe("taca", [(0.0, 0.0), (0.12, 0.0), (0.12, 0.015), (0.03, 0.04), (0.022, 0.18), (0.05, 0.22), (0.11, 0.28),
                   (0.13, 0.36), (0.125, 0.42), (0.115, 0.42), (0.118, 0.36), (0.10, 0.29), (0.0, 0.25)], 208, 32)
    lathe("vinho", [(0.0, 0.0), (0.10, 0.0)], 214, 24, (0, 0, 0.33))
    export("taca")
    reset()   # copo de vidro (origem = centro da borda; boca para -Z local = encosta na parede)
    lathe("copo", [(0.13, 0.0), (0.14, 0.0), (0.12, 0.30), (0.0, 0.30), (0.0, 0.29), (0.11, 0.29), (0.125, 0.0)], 208, 32)
    export("copo")
    reset()   # cadeira de madeira baixa e funda o bastante p/ o Prefeito: assento a 0,62 (+almofada 0,70), encosto atrás
    # origem = borda da frente do assento no chão; o assento vai para -Y (0,52 de fundo), frente +Y
    box("assento", -0.72, 0.72, -0.52, 0.0, 0.52, 0.62, 112, 0.03)
    for x in (-0.62, 0.62):
        for y in (-0.44, -0.08):
            box(f"perna{x}{y}", x - 0.07, x + 0.07, y - 0.07, y + 0.07, 0.0, 0.52, 112, 0.02)
    box("encosto", -0.72, 0.72, -0.64, -0.52, 0.52, 2.2, 112, 0.03)
    box("almofada", -0.62, 0.62, -0.5, -0.02, 0.62, 0.70, 214, 0.035)
    export("cadeira")
    reset()   # grade de madeira 3,6 x 1,7 (origem no centro, na base)
    for i in range(7):
        x = -1.8 + 3.6 * i / 6
        box(f"gx{i}", x - 0.06, x + 0.06, -0.85, 0.85, 0.0, 0.12, 112, 0.015)
    for j in range(4):
        y = -0.85 + 1.7 * j / 3
        box(f"gy{j}", -1.8, 1.8, y - 0.05, y + 0.05, 0.06, 0.16, 112, 0.015)
    for y in (-0.75, 0.75):
        for x in (-1.6, 1.6):
            cylinder(f"roda{x}{y}", 0.06, 0.05, (x, y, 0.03), (math.pi / 2, 0, 0), 109, 12)
    export("grade")
    reset()   # alavanca de madeira: origem = pino do fulcro; braço curto 0,42 para -Y (vai sob a laje), longo 1,8 para +Y
    tube("braco", [(0, -0.42, 0), (0, 1.8, 0)], 0.055, 112, 12)
    box("cunha", -0.07, 0.07, -0.46, -0.30, -0.04, 0.02, 109, 0.01)
    cylinder("pino", 0.07, 0.5, (0, 0, 0), (0, math.pi / 2, 0), 109, 16)
    lathe("manopla", [(0.0, 0.0), (0.08, 0.0), (0.09, 0.2), (0.0, 0.24)], 109, 14, (0, 1.75, 0)) if False else None
    export("alavanca")
    reset()   # pá (origem = ponta da lâmina, cabo ao longo de +Z)
    V = [(-0.17, 0, 0.02), (0.17, 0, 0.02), (0.18, 0, 0.34), (0.08, 0, 0.42), (-0.08, 0, 0.42), (-0.18, 0, 0.34)]
    o = mesh("lamina", V, [(0, 1, 2, 3, 4, 5)], 109)
    o.modifiers.new("s", "SOLIDIFY").thickness = 0.03
    tube("cabo", [(0, 0, 0.4), (0, 0, 1.9)], 0.04, 112, 8)
    tube("pega", [(-0.12, 0, 1.9), (0.12, 0, 1.9)], 0.035, 112, 8)
    export("pa")


def muralha():
    """Muralha atravessando o horizonte atrás do palácio (y -45), sobre uma crista baixa, com 12 postos e lamparinas
    acesas, uma em cada posto (vista pela janela em arco)."""
    reset()
    V, F = [], []
    n = 40
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = -120 + 240 * i / n, -12 - 110 * j / n
            z = 3.2 * math.exp(-((y + 45) / 9) ** 2) + 9 * max(0.0, (-60 - y) / 60) + 0.6 * math.sin(x * 0.11) - 0.3
            V.append((x, y, z))
    for i in range(n):
        for j in range(n):
            a = i * (n + 1) + j
            F.append((a, a + 1, a + n + 2, a + n + 1))
    mesh("morro", V, F, 217)

    def hz(x):
        return 3.2 + 0.6 * math.sin(x * 0.11) - 0.3
    xs = [-13.0 + 1.0 * i for i in range(27)]
    for x0, x1 in zip(xs[:-1], xs[1:]):
        o = box("trecho", -0.55, 0.55, -0.8, 0.8, -1.0, 3.4, 216)
        mx = (x0 + x1) / 2
        o.location = (mx, -45.0, hz(mx))
        box(f"ameia{mx}", mx - 0.22, mx + 0.22, -45.6, -44.4, hz(mx) + 3.4, hz(mx) + 4.0, 216)
    for i in range(12):
        x = -10.45 + 1.9 * i
        z = hz(x)
        box(f"posto{i}", x - 0.62, x + 0.62, -45.9, -44.1, z - 1.0, z + 5.0, 216, 0.06)
        box(f"teto{i}", x - 0.78, x + 0.78, -46.05, -43.95, z + 5.0, z + 5.25, 216, 0.04)
        lathe(f"luz{i}", [(0.0, 0.0), (0.42, 0.25), (0.36, 0.8), (0.0, 1.05)], 210, 12, (x, -43.9, z + 3.6))
    export("muralha")


ALL = {"jarro": jarro, "pedestal": pedestal, "laje": laje, "terra_solta": terra_solta, "salao": salao, "terra": terra,
       "adega": adega, "props": props, "muralha": muralha}
if __name__ == "__main__":
    pick = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(ALL)
    for k in pick:
        if k in ALL:
            ALL[k]()
