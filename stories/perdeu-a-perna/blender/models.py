"""Perdeu a perna e voltou aos tubarões: objetos-herói no Blender 5.2.6 LTS (versão oficial), exportados como .npz.

Reaproveita os ajudantes de stories/pagou-caro/blender/models.py. Convenção: X direita, Y comprimento (frente em -Y,
vira -Z na engine), Z cima. Materiais (look.glsl): 170 pele do tubarão (dorso cinza-azulado / barriga clara pela
coordenada local), 171 olho, 172 brilho do olho, 173 lábio/brânquias, 174 sugestão de dentes, 180-183 prancha,
185 ouro do troféu, 186 base escura.

Uso: cd stories/perdeu-a-perna/blender && blender -b --factory-startup --python models.py [-- shark board trophy ...]
"""

import math
import runpy
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector, noise

HERE = Path(__file__).resolve().parent
_argv = sys.argv
sys.argv = [_argv[0], "--", "__nenhum__"]
H = runpy.run_path(str(HERE.parent.parent / "pagou-caro" / "blender" / "models.py"), run_name="helpers")
sys.argv = _argv
OUT = HERE.parent / "assets"
OUT.mkdir(exist_ok=True)
H["export"].__globals__["OUT"] = OUT
reset, rounded_box, cylinder, export, set_mat, turned = (H["reset"], H["rounded_box"], H["cylinder"], H["export"],
                                                         H["set_mat"], H["turned"])


def loft(name, rings, k, closed_ends=True):
    """Malha por anéis: rings = [(y, cx, cz, w, h, n_pts)], seções elípticas em XZ ao longo de Y."""
    bm = bmesh.new()
    n = 24
    prev = None
    first = last = None
    for y, cz, w, h in rings:
        a = np.linspace(0, 2 * math.pi, n, endpoint=False)
        ring = [bm.verts.new((w * math.sin(t), y, cz + h * math.cos(t) * (1 - 0.18 * (math.cos(t) < 0)))) for t in a]
        if prev:
            for i in range(n):
                bm.faces.new((prev[i], prev[(i + 1) % n], ring[(i + 1) % n], ring[i]))
        else:
            first = ring
        prev = ring
    last = prev
    if closed_ends:
        for ring, rev in ((first, True), (last, False)):
            c = bm.verts.new(sum((v.co for v in ring), Vector()) / len(ring))
            for i in range(n):
                f = (ring[i], ring[(i + 1) % n], c)
                bm.faces.new(f[::-1] if rev else f)
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    sub = o.modifiers.new("liso", "SUBSURF")
    sub.levels = 1
    set_mat(o, k)
    return o


def fin(name, pts_yz, x, thick, k, tilt_y=0.0, roll=0.0, flip=1):
    """Nadadeira: polígono no plano YZ (ou girado), engrossado e arredondado."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([Vector((0, y, z)) for y, z in pts_yz], [], [tuple(range(len(pts_yz)))])
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    s = o.modifiers.new("esp", "SOLIDIFY")
    s.thickness, s.offset = thick, 0
    b = o.modifiers.new("bev", "BEVEL")
    b.width, b.segments, b.limit_method = thick * 0.45, 2, "NONE"
    o.rotation_euler = (0, roll, tilt_y)
    o.location = (x, 0, 0)
    set_mat(o, k)
    return o


def shark():
    """Tubarão-branco (4,2 m no modelo; a engine escala). Fusiforme, focinho cônico, boca FECHADA com a linha de
    dentes só sugerida, olhos escuros, 5 fendas branquiais, dorsal triangular, peitorais longas, segunda dorsal,
    pélvicas, anal e cauda heterocerca (lobo de cima maior). Frente em -Y; a cauda é dobrada na engine."""
    reset()
    rings = [(-2.12, -0.02, 0.02, 0.02), (-2.0, -0.03, 0.13, 0.11), (-1.8, -0.03, 0.25, 0.22), (-1.5, -0.02, 0.36, 0.34),
             (-1.1, 0.0, 0.45, 0.45), (-0.6, 0.02, 0.5, 0.53), (-0.1, 0.02, 0.49, 0.52), (0.4, 0.02, 0.42, 0.44),
             (0.9, 0.03, 0.31, 0.32), (1.3, 0.04, 0.19, 0.2), (1.6, 0.05, 0.11, 0.13), (1.8, 0.06, 0.09, 0.11),
             (1.92, 0.07, 0.07, 0.1)]
    loft("corpo", rings, 170)
    for sx in (-1, 1):  # quilhas do pedúnculo
        rounded_box(f"quilha{sx}", (0.06, 0.45, 0.04), (sx * 0.11, 1.72, 0.06), 0.015, 1, 170)
    fin("dorsal", [(-0.42, 0.42), (0.32, 0.4), (0.12, 0.62), (0.02, 1.22)], 0, 0.07, 170)
    fin("dorsal2", [(1.25, 0.18), (1.42, 0.17), (1.36, 0.36)], 0, 0.03, 170)
    fin("anal", [(1.3, -0.14), (1.47, -0.13), (1.42, -0.3)], 0, 0.03, 170)
    fin("caudal", [(1.82, 0.12), (2.62, 1.12), (2.4, 0.62), (2.2, 0.08), (2.44, -0.62), (1.82, -0.06)], 0, 0.07, 170)
    for sx in (-1, 1):
        pec = fin(f"peitoral{sx}", [(-0.72, 0.0), (-0.34, 0.0), (0.12, -0.08), (0.0, -0.14)], 0, 0.06, 170)
        pec.data.vertices[2].co = Vector((0, 0.12, -0.08))
        # deita a nadadeira para fora e para baixo (a partir da lateral do corpo)
        pec.rotation_euler = (0, sx * (math.pi / 2 - 0.55), 0)
        pec.location = (sx * 0.38, 0, -0.22)
        pec.scale = (1, 1, 1)
        me = pec.data
        for v in me.vertices:  # estica a ponta para fora (envergadura ~1,0)
            v.co.z *= 7.0
        pel = fin(f"pelvica{sx}", [(0.55, 0.0), (0.75, 0.0), (0.82, -0.05)], 0, 0.03, 170)
        pel.rotation_euler = (0, sx * (math.pi / 2 - 0.4), 0)
        pel.location = (sx * 0.2, 0, -0.32)
        for v in pel.data.vertices:
            v.co.z *= 4.0
        # olho escuro com brilho
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.045, location=(sx * 0.255, -1.62, 0.06), segments=16, ring_count=8)
        set_mat(bpy.context.object, 171)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.014, location=(sx * 0.29, -1.645, 0.085), segments=8, ring_count=4)
        set_mat(bpy.context.object, 172)
        # fendas branquiais
        for j in range(5):
            y = -1.05 + 0.085 * j
            turned(f"branquia{sx}{j}", (0.012, 0.018, 0.3 - 0.02 * j), (sx * (0.448 + 0.005 * j), y, -0.02), 0.006, 1, 173,
                   (0.12, 0, 0))
        # lábio fechado: linha escura pela lateral da boca, de baixo do focinho até atrás do olho
        a0, a1 = Vector((sx * 0.05, -1.9, -0.16)), Vector((sx * 0.3, -1.42, -0.2))
        d = a1 - a0
        lip = rounded_box(f"labio{sx}", (0.022, 0.02, d.length), (0, 0, 0), 0.008, 1, 173)
        lip.rotation_mode = "QUATERNION"
        lip.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
        lip.location = (a0 + a1) / 2
        for j in range(6):  # dentes só sugeridos: pontinhos claros rentes ao lábio, boca fechada
            p = a0 + d * (0.12 + 0.14 * j) + Vector((sx * 0.012, 0, 0.018))
            bpy.ops.mesh.primitive_cone_add(radius1=0.012, depth=0.022, location=p, vertices=6)
            set_mat(bpy.context.object, 174)
    export("shark")


def board():
    """Prancha de surfe (2,1 m no modelo; a engine escala): contorno arredondado (bico e rabeta), borda grossa e
    arredondada, deck com faixa antiderrapante áspera no centro (181), listras pintadas (182), quilhas (183)."""
    reset()
    L, W = 2.1, 0.56
    ys = np.linspace(-L / 2, L / 2, 15)
    rings = []
    for y in ys:
        u = (y + L / 2) / L
        w = W / 2 * (math.sin(math.pi * u) ** 0.6) * (1 - 0.25 * max(0, u - 0.8) / 0.2)
        rings.append((y, 0.0, max(w, 0.02), 0.035))
    loft("casco", rings, 180)
    bpy.data.objects["casco"].scale = (1, 1, 1)
    for y0, k in ((-0.55, 182), (-0.45, 182)):
        rounded_box(f"listra{y0}", (0.42, 0.04, 0.006), (0, y0, 0.034), 0.002, 1, k)
    rounded_box("listra_long", (0.03, 1.5, 0.006), (0, 0.0, 0.035), 0.002, 1, 182)
    rounded_box("antiderrapante", (0.36, 0.5, 0.008), (0, 0.42, 0.036), 0.004, 1, 181)
    for x, y in ((0, 0.92), (-0.13, 0.8), (0.13, 0.8)):
        turned(f"quilha{x}", (0.012, 0.11, 0.12), (x, y, -0.07), 0.005, 1, 183, (0.25, 0, 0))
    export("board")


def trophy():
    """Troféu dourado contável: taça com alças, haste, nó, base escura em degraus (altura 1,0 no modelo)."""
    reset()
    bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=0.12, location=(0, 0, 0.06), vertices=24)
    set_mat(bpy.context.object, 186)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.16, depth=0.08, location=(0, 0, 0.16), vertices=24)
    set_mat(bpy.context.object, 186)
    rounded_box("placa", (0.14, 0.012, 0.05), (0, -0.163, 0.16), 0.004, 1, 185)
    cylinder("haste", 0.035, 0.3, (0, 0, 0.35), k=185, verts=12)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.065, location=(0, 0, 0.42), segments=16, ring_count=8)
    set_mat(bpy.context.object, 185)
    me_r = [0.05, 0.1, 0.16, 0.2, 0.22, 0.23]
    me_z = [0.5, 0.56, 0.66, 0.78, 0.9, 0.98]
    rings = [(z, 0.0, r, r) for z, r in zip(me_z, me_r)]
    o = loft("taca", rings, 185)
    o.rotation_euler = (math.pi / 2, 0, 0)  # anéis ao longo de Z (y do loft vira z)
    o.location = (0, 0, 0)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.08, minor_radius=0.017, location=(sx * 0.24, 0, 0.8),
                                         rotation=(math.pi / 2, 0, 0), major_segments=16, minor_segments=6)
        set_mat(bpy.context.object, 185)
    export("trophy")


def heightfield(name, xs, ys, Hf, k):
    """Malha de relevo a partir de uma função de altura Hf(x, y) -> z (grade xs × ys), com saia até z = -3."""
    bm = bmesh.new()
    nx, ny = len(xs), len(ys)
    vs = [[bm.verts.new((x, y, Hf(x, y))) for x in xs] for y in ys]
    for j in range(ny - 1):
        for i in range(nx - 1):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    for p in me.polygons:
        if p.normal.z < 0:
            p.flip()
    set_mat(o, k)
    return o


def ridged(x, y, s, seed=0.0):
    return noise.ridged_multi_fractal(Vector((x * s + seed, y * s - seed, 0.37 * seed)), 0.9, 2.1, 5, 0.0, 2.0,
                                      noise_basis="PERLIN_NEW")


def headland():
    """Promontório de mata atlântica fechando a baía (metros reais da engine): ~70 m × 45 m, até ~30 m de altura.
    A face voltada para o mar (-Y no modelo) cai em falésia de rocha; o topo é arredondado (mata, k196)."""
    reset()
    xs = np.linspace(-35, 35, 96)
    ys = np.linspace(-22, 22, 64)

    def Hf(x, y):
        r = math.sqrt((x / 33) ** 2 + (y / 21) ** 2)
        mound = max(0.0, 1 - r ** 2.2) ** 0.7
        cliff = 1 / (1 + math.exp(-(y + 14) * 0.9))  # degrau íngreme na borda do mar
        h = 30 * mound * (0.55 + 0.45 * cliff) + 4.5 * (ridged(x, y, 0.07, 3.1) - 0.6) * mound
        return h - 3.0

    heightfield("promontorio", xs, ys, Hf, 196)
    export("headland", smooth_angle=55)


def mountain_range():
    """Serra ao fundo: 520 m de largura, picos de 45 a 110 m com cristas e vales (ruído ridged), profundidade 80 m."""
    reset()
    xs = np.linspace(-260, 260, 300)
    ys = np.linspace(-40, 40, 34)

    def Hf(x, y):
        prof = 55 + 25 * math.sin(x * 0.011 + 0.6) + 15 * math.sin(x * 0.031 + 1.7) + 8 * math.sin(x * 0.073)
        fall = max(0.0, 1 - (abs(y + 6 * math.sin(x * 0.02)) / 40) ** 1.4)
        rid = ridged(x, y, 0.018, 7.7)
        fine = ridged(x, y, 0.07, 2.3)
        return prof * fall * (0.55 + 0.35 * rid) + 9 * (fine - 0.7) * fall - 4

    heightfield("serra", xs, ys, Hf, 197)
    export("range", smooth_angle=50)


def rocks():
    """Três pedras de costão (granito arredondado pelo mar), base achatada; ~1 m no modelo."""
    for v, (sx, sy, sz, seed) in enumerate(((1.0, 0.8, 0.62, 1.3), (1.2, 0.9, 0.5, 4.2), (0.8, 0.75, 0.8, 8.9))):
        reset()
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=0.5)
        o = bpy.context.object
        for vt in o.data.vertices:
            c = vt.co.copy()
            d = 1 + 0.22 * noise.noise(c * 2.2 + Vector((seed, 0, 0))) + 0.07 * noise.noise(c * 7 + Vector((0, seed, 0)))
            c = c * d
            c.x *= sx
            c.y *= sy
            c.z *= sz
            c.z = max(c.z, -0.12)  # base plana (assenta na areia/água)
            vt.co = c
        set_mat(o, 193)
        export(f"rock{v}", smooth_angle=35)


def grass():
    """Tufo de capim de restinga: 16 folhas finas curvadas, ~0,6 m."""
    reset()
    bm = bmesh.new()
    rng = np.random.default_rng(3)
    for i in range(16):
        a = rng.uniform(0, 2 * math.pi)
        lean = rng.uniform(0.15, 0.6)
        hgt = rng.uniform(0.35, 0.65)
        w = 0.022
        d = Vector((math.cos(a), math.sin(a), 0))
        side = Vector((-d.y, d.x, 0))
        base = d * rng.uniform(0, 0.06)
        prev = None
        for s_ in range(5):
            u = s_ / 4
            c = base + d * (lean * hgt * u * u) + Vector((0, 0, hgt * u))
            ww = w * (1 - u) + 0.002
            pair = (bm.verts.new(c - side * ww), bm.verts.new(c + side * ww))
            if prev:
                bm.faces.new((prev[0], prev[1], pair[1], pair[0]))
            prev = pair
    me = bpy.data.meshes.new("tufo")
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("tufo", me)
    bpy.context.scene.collection.objects.link(o)
    set_mat(o, 198)
    export("grass", smooth_angle=80)


def hospital():
    """Clínica na encosta atrás da praia, na escala da engine (boneco ~3,3 m): prédio branco de um andar com o QUARTO
    voltado para a baía. A janela do quarto é um VÃO aberto (4,4 × 2,8 m, peitoril a 1,4 m), por onde a câmera entra.
    Quarto 9 × 8 × 5,5 m: piso de ladrilho (203), paredes verde-claro (204), rodapé e caixilho (206), cama hospitalar
    com cabeceira levantada, lençol (208), cobertor (209) e travesseiro, suporte de soro, criado-mudo. Fora: paredes
    brancas (205), platibanda, cruz vermelha (32 na engine? não: 207 metal + 214 vermelho), calçada (203).
    Frente (janela) em -Y no Blender = -Z na engine. Origem: centro do piso do quarto."""
    reset()
    W, D, Hh, t = 9.0, 8.0, 5.5, 0.35
    rounded_box("piso", (W + 2 * t, D + 2 * t, 0.3), (0, 0, -0.15), 0.02, 1, 203)
    rounded_box("teto", (W + 2 * t + 0.6, D + 2 * t + 0.6, 0.4), (0, 0, Hh + 0.2), 0.03, 1, 205)
    rounded_box("platibanda", (W + 2 * t + 0.8, 0.3, 0.7), (0, -(D / 2 + t + 0.3), Hh + 0.55), 0.03, 1, 206)
    # paredes: fundo, laterais e a frente com o vão da janela
    rounded_box("fundo", (W + 2 * t, t, Hh), (0, D / 2 + t / 2, Hh / 2), 0.01, 1, 204)
    for sx in (-1, 1):
        rounded_box(f"lado{sx}", (t, D, Hh), (sx * (W / 2 + t / 2), 0, Hh / 2), 0.01, 1, 204)
    ww, wh, sill = 4.4, 2.8, 1.4
    yf = -(D / 2 + t / 2)
    side = (W - ww) / 2
    for sx in (-1, 1):
        rounded_box(f"frente{sx}", (side, t, Hh), (sx * (ww / 2 + side / 2), yf, Hh / 2), 0.01, 1, 204)
    rounded_box("peitoril_parede", (ww, t, sill), (0, yf, sill / 2), 0.01, 1, 204)
    rounded_box("verga", (ww, t, Hh - sill - wh), (0, yf, sill + wh + (Hh - sill - wh) / 2), 0.01, 1, 204)
    # caixilho e peitoril saliente (sem vidro: vão aberto)
    rounded_box("peitoril", (ww + 0.4, t + 0.3, 0.12), (0, yf - 0.05, sill - 0.04), 0.03, 2, 206)
    for sx in (-1, 1):
        rounded_box(f"batente{sx}", (0.14, t + 0.1, wh), (sx * (ww / 2 + 0.07), yf, sill + wh / 2), 0.02, 1, 206)
    rounded_box("batente_alto", (ww + 0.28, t + 0.1, 0.14), (0, yf, sill + wh + 0.07), 0.02, 1, 206)
    # revestimento externo branco (casca fina por fora das paredes internas)
    o = 0.04
    rounded_box("ext_fundo", (W + 2 * t + 2 * o, o, Hh), (0, D / 2 + t + o / 2, Hh / 2), 0.0, 1, 205)
    for sx in (-1, 1):
        rounded_box(f"ext_lado{sx}", (o, D + 2 * t, Hh), (sx * (W / 2 + t + o / 2), 0, Hh / 2), 0.0, 1, 205)
        rounded_box(f"ext_frente{sx}", (side + t, o, Hh), (sx * (ww / 2 + (side + t) / 2), yf - t / 2 - o / 2, Hh / 2), 0.0, 1, 205)
    rounded_box("ext_peit", (ww, o, sill - 0.1), (0, yf - t / 2 - o / 2, (sill - 0.1) / 2), 0.0, 1, 205)
    rounded_box("ext_verga", (ww, o, Hh - sill - wh - 0.14), (0, yf - t / 2 - o / 2, Hh - (Hh - sill - wh - 0.14) / 2), 0.0, 1, 205)
    # cruz vermelha na fachada (lado direito da janela)
    for sz in ((1.4, 0.45), (0.45, 1.4)):
        rounded_box(f"cruz{sz[0]}", (sz[0], 0.08, sz[1]), (W / 2 - 1.1, yf - t / 2 - 0.08, Hh - 1.4), 0.03, 2, 214)
    rounded_box("calcada", (W + 6, 3.0, 0.25), (0, yf - 1.8, 0.125 - 0.3), 0.04, 1, 203)
    # rodapé interno
    rounded_box("rodape_f", (W, 0.06, 0.25), (0, D / 2 - 0.03, 0.125), 0.01, 1, 206)
    # cama: estrado metálico, colchão, cabeceira levantada, lençol, cobertor sobre as pernas, travesseiro
    bx, by = 1.0, 1.0           # centro da cama (cabeceira encostada no fundo, pés para a janela)
    L, B = 4.2, 2.0
    top = 1.15
    for cx in (-1, 1):
        for cy in (-1, 1):
            cylinder(f"pe{cx}{cy}", 0.06, top - 0.35, (bx + cx * (B / 2 - 0.1), by + cy * (L / 2 - 0.15), (top - 0.35) / 2), k=207, verts=12)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=(bx + cx * (B / 2 - 0.1), by + cy * (L / 2 - 0.15), 0.09), segments=12, ring_count=6)
            set_mat(bpy.context.object, 186)
    rounded_box("estrado", (B, L, 0.16), (bx, by, top - 0.33), 0.03, 2, 207)
    rounded_box("colchao_pes", (B - 0.1, L * 0.55, 0.22), (bx, by - L * 0.2, top - 0.14), 0.08, 3, 208)
    back = rounded_box("encosto", (B - 0.1, L * 0.45, 0.22), (0, 0, 0), 0.08, 3, 208)
    ang = math.radians(52)
    back.rotation_euler = (ang, 0, 0)
    hinge_y = by + L * 0.075
    back.location = (bx, hinge_y + math.cos(ang) * L * 0.225, top - 0.14 + math.sin(ang) * L * 0.225)
    pil = rounded_box("travesseiro", (B * 0.7, 0.5, 0.9), (0, 0, 0), 0.2, 4, 208)
    pil.rotation_euler = (ang, 0, 0)
    pil.location = (bx, hinge_y + math.cos(ang) * L * 0.40 - 0.12, top - 0.14 + math.sin(ang) * L * 0.40 + 0.15)
    rounded_box("grade_cab", (B + 0.1, 0.1, 1.5), (bx, by + L / 2, top + 0.2), 0.04, 2, 207)
    rounded_box("grade_pes", (B + 0.1, 0.1, 0.9), (bx, by - L / 2, top - 0.1), 0.04, 2, 207)
    # cobertor: cobre o colchão dos pés (pernas do Rafael por baixo), cai pelas laterais
    rounded_box("cobertor", (B + 0.12, L * 0.52, 0.5), (bx, by - L * 0.21, top + 0.08), 0.18, 4, 209)
    # suporte de soro e criado-mudo
    cylinder("soro_haste", 0.035, 3.6, (bx - 1.7, by + 1.2, 1.8), k=207, verts=10)
    rounded_box("soro_base", (0.7, 0.7, 0.06), (bx - 1.7, by + 1.2, 0.03), 0.02, 1, 207)
    rounded_box("soro_bolsa", (0.32, 0.12, 0.5), (bx - 1.7, by + 1.2, 3.25), 0.05, 2, 215)
    rounded_box("criado", (1.0, 0.9, 1.3), (bx + 1.9, by + 1.4, 0.65), 0.05, 2, 210)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.14, depth=0.4, location=(bx + 1.9, by + 1.4, 1.5), vertices=16)
    set_mat(bpy.context.object, 215)
    export("hospital")


def bench():
    """Banco de madeira dos troféus (escala da engine): 5,2 m, tampo a 1,2 m, ripas e pés robustos."""
    reset()
    for i in range(4):
        rounded_box(f"ripa{i}", (5.2, 0.24, 0.1), (0, -0.39 + 0.26 * i, 1.15), 0.025, 2, 210)
    for sx in (-1, 1):
        for x0 in (2.2, 0.0) if sx > 0 else (2.2,):
            rounded_box(f"pe{sx}{x0}", (0.2, 0.95, 1.1), (sx * x0, 0, 0.55), 0.03, 2, 210)
    rounded_box("travessa", (4.6, 0.12, 0.16), (0, 0, 0.35), 0.03, 1, 210)
    export("bench")


def hose_table():
    """Mesa de praia da bióloga (escala da engine): tampo 3,4 × 1,7 m a 1,45 m; torneira num poste com a mangueira
    enrolada no gancho; balde azul ao lado. O trecho de mangueira que ela segura é feito na cena (segue as mãos)."""
    reset()
    rounded_box("tampo", (3.4, 1.7, 0.12), (0, 0, 1.39), 0.03, 2, 210)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cylinder(f"pe{sx}{sy}", 0.07, 1.33, (sx * 1.5, sy * 0.7, 0.665), k=210, verts=10)
    # poste da torneira (à esquerda da mesa)
    rounded_box("poste", (0.3, 0.3, 2.6), (-2.6, 0.2, 1.3), 0.03, 2, 205)
    cylinder("cano", 0.06, 0.4, (-2.6, -0.05, 2.0), (math.pi / 2, 0, 0), k=207, verts=12)
    cylinder("registro", 0.05, 0.18, (-2.6, -0.22, 2.12), k=214, verts=10)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.32, minor_radius=0.06, location=(-2.6, -0.3, 1.45),
                                     rotation=(math.pi / 2, 0, 0), major_segments=24, minor_segments=8)
    set_mat(bpy.context.object, 211)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.26, minor_radius=0.06, location=(-2.6, -0.42, 1.45),
                                     rotation=(math.pi / 2, 0, 0), major_segments=24, minor_segments=8)
    set_mat(bpy.context.object, 211)
    # balde
    bpy.ops.mesh.primitive_cone_add(radius1=0.36, radius2=0.46, depth=0.75, location=(2.5, -0.3, 0.375), vertices=24)
    set_mat(bpy.context.object, 212)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.46, minor_radius=0.035, location=(2.5, -0.3, 0.75), major_segments=24, minor_segments=6)
    set_mat(bpy.context.object, 212)
    export("hose_table")


def bodyboard():
    """Bodyboard (prancha de surfe de corpo), escala do modelo como a prancha: 1,05 × 0,55 × 0,06 m."""
    reset()
    bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=0.06, location=(0, 0, 0), vertices=32)
    o = bpy.context.object
    o.scale = (0.55, 1.05, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    for v in o.data.vertices:  # rabeta reta: achata a ponta de trás
        if v.co.y > 0.42:
            v.co.y = 0.42 + (v.co.y - 0.42) * 0.25
    b = o.modifiers.new("bev", "BEVEL")
    b.width, b.segments, b.limit_method = 0.025, 3, "NONE"
    set_mat(o, 184)
    rounded_box("faixa", (0.5, 0.06, 0.004), (0, -0.25, 0.031), 0.002, 1, 182)
    export("bodyboard")


def crutch():
    """Muleta canadense (escala da engine, 2,3 m): haste de alumínio, empunhadura e braçadeira; ponteira de borracha."""
    reset()
    cylinder("haste", 0.045, 1.5, (0, 0, 0.75), k=207, verts=12)
    cylinder("haste2", 0.04, 0.7, (0, 0.05, 1.85), (-0.15, 0, 0), k=207, verts=12)
    cylinder("pega", 0.055, 0.34, (0, -0.15, 1.5), (math.pi / 2, 0, 0), k=186, verts=12)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.15, depth=0.16, location=(0, 0.1, 2.2), vertices=20, end_fill_type="NOTHING")
    o = bpy.context.object
    s = o.modifiers.new("esp", "SOLIDIFY")
    s.thickness = 0.03
    set_mat(o, 186)
    cylinder("ponteira", 0.07, 0.12, (0, 0, 0.06), k=186, verts=12)
    export("crutch")


ONLY = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for fn in (shark, board, trophy, headland, mountain_range, rocks, grass, hospital, bench, hose_table, bodyboard, crutch):
    if not ONLY or fn.__name__ in ONLY:
        fn()
