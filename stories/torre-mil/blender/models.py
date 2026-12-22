"""A torre de mil metros perdeu: maquetes-herói no Blender 5.2.6 LTS (versão oficial), exportadas como .npz.

Escala das maquetes: 1 m da cena = 27,6 m reais (828 m -> 30 m). Boneco ~3,3 m.
- torre_pronta: planta em Y (três asas com recuos em espiral), base larga, coroa e ponta fina; altura 30 m.
- torre_obra: planta de três pétalas afunilando para o desenho de 1.000 m (36,2 m); construída até 16,3 m antes do
  bloco (o bloco móvel leva a 18,1 m = ~500 m). Lajes expostas no topo, núcleo de concreto, pilares.
- bloco: bloco de andares (1,8 m) com a planta da altura 16,3 m, apoiado por baixo (z 0 = face de apoio).
- portico: trilhos amarelos laterais (pórtico) na frente da torre em obra, com viga no alto; caixa da alavanca.
- alavanca: manopla da alavanca (gira na engine em torno do pino; origem = pino).
- praca_props: bases das maquetes já entram em cada torre; aqui parede baixa, degrau de madeira com corrimão, banco.
- prancheta: prancheta com papel e escada desenhada a lápis até um telhado.
- fita_caixa: caixa da fita métrica.

Convenção: X direita, Y frente (Z da engine), Z cima. Materiais (look.glsl): 170 vidro da torre pronta (faixas de
andares), 171 metal claro da ponta, 172 concreto claro, 173 borda de laje (tinta escura), 174 vidro da torre em obra,
113 amarelo das máquinas, 109 metal escuro, 112 madeira, 121 papel, 175 traço de lápis, 176 pedra da base,
177 parede de reboco, 119 manopla laranja.

Uso: cd stories/torre-mil/blender && blender -b --factory-startup --python models.py [-- torre_pronta ...]
"""

import math
import runpy
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
_argv = sys.argv
sys.argv = [_argv[0], "--", "__nenhum__"]  # carrega só os ajudantes
H = runpy.run_path(str(HERE.parent.parent / "pagou-caro" / "blender" / "models.py"), run_name="helpers")
sys.argv = _argv
OUT = HERE.parent / "assets"
OUT.mkdir(exist_ok=True)
H["export"].__globals__["OUT"] = OUT
reset, rounded_box, cylinder, boolean, export = H["reset"], H["rounded_box"], H["cylinder"], H["boolean"], H["export"]
tapered, set_mat = H["tapered"], H["set_mat"]


def stadium(L, w, n=7, a=0.0, back=0.0):
    """Contorno de uma asa: do centro (recuada `back`) até L, largura w, ponta em meio círculo. Ângulo a (rad)."""
    r = w / 2
    pts = [(-back, -r), (L - r, -r)]
    for i in range(1, n):
        t = -math.pi / 2 + math.pi * i / n
        pts.append((L - r + r * math.cos(t), r * math.sin(t)))
    pts += [(L - r, r), (-back, r)]
    c, s = math.cos(a), math.sin(a)
    return [(x * c - y * s, x * s + y * c) for x, y in pts]


def loft(name, rings, k, cap=True):
    """Malha a partir de anéis [(z, [(x, y), ...]), ...] com o mesmo número de pontos (anti-horário)."""
    V, F = [], []
    n = len(rings[0][1])
    for z, pts in rings:
        V += [(x, y, z) for x, y in pts]
    for r in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            F.append((r * n + i, r * n + j, (r + 1) * n + j, (r + 1) * n + i))
    if cap:
        F.append(tuple(range(n))[::-1])
        F.append(tuple((len(rings) - 1) * n + i for i in range(n)))
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.validate()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    set_mat(o, k)
    return o


def ring_pts(r, n=24, a0=0.0):
    return [(r * math.cos(a0 + 2 * math.pi * i / n), r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]


def plinth(R, h, k=176):
    """Base larga apoiada inteira na praça: dois degraus de pedra."""
    cylinder("base1", R, h * 0.55, (0, 0, h * 0.275), k=k, verts=48, bevel=0.04)
    cylinder("base2", R * 0.86, h * 0.45, (0, 0, h * 0.55 + h * 0.225), k=k, verts=48, bevel=0.04)


# ------------------------------------------------------------------------------------------- torre pronta (828 m)
BASE_H = 0.45  # altura das bases das maquetes


def torre_pronta():
    reset()
    plinth(6.2, BASE_H)
    z0 = BASE_H
    # corpo em Y: 27 patamares; cada asa perde comprimento num patamar diferente (recuos em espiral)
    tiers = 27
    body_top = 21.0
    dz = (body_top - z0) / tiers
    L = [5.0, 5.0, 5.0]
    w = 2.2
    for i in range(tiers):
        za, zb = z0 + i * dz, z0 + (i + 1) * dz
        j = i % 3
        if i > 0:
            L[j] = max(1.15, L[j] - 0.52)
        wi = max(1.0, w - 0.035 * i)
        for jj in range(3):
            a = math.radians(90 + 120 * jj)
            pts = stadium(L[jj], wi, a=a, back=0.3)
            pts2 = stadium(L[jj] - 0.04, wi - 0.03, a=a, back=0.3)
            loft(f"asa{i}_{jj}", [(za, pts), (zb - 0.06, pts2)], 170, cap=True)
            # friso metálico no topo de cada patamar (faixa horizontal que marca o grupo de andares)
            loft(f"friso{i}_{jj}", [(zb - 0.06, stadium(L[jj] + 0.03, wi + 0.05, a=a, back=0.3)),
                                    (zb, stadium(L[jj] + 0.03, wi + 0.05, a=a, back=0.3))], 171)
        # aletas verticais nas pontas das asas (lêem como montantes de alumínio)
    # núcleo central hexagonal que segue acima das asas
    core = [(z0, ring_pts(1.25, 6, math.radians(30))), (body_top, ring_pts(1.05, 6, math.radians(30))),
            (24.2, ring_pts(0.62, 6, math.radians(30)))]
    loft("nucleo", core, 170)
    for zz in (body_top, 22.6, 24.2):
        r = 1.05 - (zz - body_top) * 0.135 + 0.06
        loft(f"anel{zz}", [(zz - 0.05, ring_pts(r, 6, math.radians(30))), (zz + 0.05, ring_pts(r, 6, math.radians(30)))], 171)
    # ponta fina (agulha) até 30 m
    loft("agulha", [(24.2, ring_pts(0.42, 12)), (27.0, ring_pts(0.2, 12)), (29.6, ring_pts(0.06, 12)),
                    (30.0, ring_pts(0.012, 12))], 171)
    # montantes verticais nas pontas das asas do primeiro terço (detalhe de fachada)
    for jj in range(3):
        a = math.radians(90 + 120 * jj)
        for zz0, zz1, LL in ((z0, z0 + 9 * dz, 5.0),):
            x, y = (LL + 0.02) * math.cos(a), (LL + 0.02) * math.sin(a)
            rounded_box(f"aleta{jj}", (0.12, 0.12, zz1 - zz0), (x, y, (zz0 + zz1) / 2), 0.03, 1, 171)
    export("torre_pronta")


# ------------------------------------------------------------------------------------------- torre em obra (1.000 m)
DESIGN_TOP = 36.2
BUILT_TOP = 16.3      # antes do bloco
BLOCK_H = 1.8         # bloco leva a 18,1 m (~500 m)
GLASS_TOP = 13.2      # acima disso, lajes expostas


def petal_L(z):
    """Comprimento da pétala no desenho: afunila de 5,2 m na base até 0,5 m no topo de 1.000 m."""
    u = (z - BASE_H) / (DESIGN_TOP - BASE_H)
    return 5.2 * (1 - u) ** 1.15 + 0.5 * u


def petal_W(z):
    u = (z - BASE_H) / (DESIGN_TOP - BASE_H)
    return 2.5 * (1 - u) + 0.6 * u


def petals(name, za, zb, k, steps=6, grow=0.0):
    for jj in range(3):
        a = math.radians(-90 + 120 * jj)
        rings = []
        for s in range(steps + 1):
            z = za + (zb - za) * s / steps
            rings.append((z, stadium(petal_L(z) + grow, petal_W(z) + grow, a=a, back=0.2)))
        loft(f"{name}_{jj}", rings, k)


def exposed(z0, z1, prefix):
    """Andares expostos: lajes de concreto com borda marcada, pilares nas pontas e núcleo de concreto."""
    nfl = int(round((z1 - z0) / 0.45))
    loft(f"{prefix}nucleo", [(z0, ring_pts(1.0, 6, math.radians(30))), (z1 + 0.25, ring_pts(0.95, 6, math.radians(30)))], 172)
    for f in range(nfl + 1):
        z = z0 + f * (z1 - z0) / nfl
        for jj in range(3):
            a = math.radians(-90 + 120 * jj)
            L, W = petal_L(z), petal_W(z)
            loft(f"{prefix}laje{f}_{jj}", [(z - 0.07, stadium(L, W, a=a, back=0.2)), (z, stadium(L, W, a=a, back=0.2))], 173)
            loft(f"{prefix}lajet{f}_{jj}", [(z, stadium(L - 0.05, W - 0.05, a=a, back=0.2)),
                                            (z + 0.02, stadium(L - 0.05, W - 0.05, a=a, back=0.2))], 172)
        if f < nfl:
            zm = z + 0.5 * (z1 - z0) / nfl
            for jj in range(3):
                a = math.radians(-90 + 120 * jj)
                for d in (-1, 1):
                    L, W = petal_L(zm) - 0.35, petal_W(zm) / 2 - 0.25
                    x = L * math.cos(a) - d * W * math.sin(a)
                    y = L * math.sin(a) + d * W * math.cos(a)
                    rounded_box(f"{prefix}pilar{f}_{jj}_{d}", (0.14, 0.14, (z1 - z0) / nfl - 0.07), (x, y, zm), 0.02, 1, 172)


def torre_obra():
    reset()
    plinth(6.4, BASE_H)
    petals("vidro", BASE_H, GLASS_TOP, 174, steps=8)
    # frisos a cada ~10 andares (faixas horizontais que acendem em sequência na engine: material 174 + faixa)
    exposed(GLASS_TOP, BUILT_TOP, "o")
    # vergalhões espetados no topo do núcleo (obra parada esperando continuar)
    for i in range(6):
        a = math.radians(30 + 60 * i)
        cylinder(f"verg{i}", 0.025, 0.5, (0.8 * math.cos(a), 0.8 * math.sin(a), BUILT_TOP + 0.5), k=109, verts=6)
    export("torre_obra")


def bloco():
    """Bloco de andares que sobe pelo pórtico e assenta no topo (z 0 = apoio sobre o topo de 16,3 m)."""
    reset()
    z0 = BUILT_TOP
    petals("bvidro", z0, z0 + BLOCK_H * 0.55, 174, steps=2)
    exposed(z0 + BLOCK_H * 0.55, z0 + BLOCK_H, "b")
    for o in list(bpy.context.scene.objects):
        o.location.z -= z0
    export("bloco")


# ------------------------------------------------------------------------------------------- pórtico e alavanca
PORT_Y = -9.0      # frente da torre em obra: o bloco sobe aqui, livre da fachada e da base
PORT_X = 3.6       # meia distância entre os trilhos
PORT_TOP = 21.0


def portico():
    reset()
    for d in (-1, 1):
        rounded_box(f"trilho{d}", (0.32, 0.32, PORT_TOP), (d * PORT_X, PORT_Y, PORT_TOP / 2), 0.04, 1, 113)
        rounded_box(f"guia{d}", (0.08, 0.36, PORT_TOP - 0.6), (d * (PORT_X - 0.2), PORT_Y, PORT_TOP / 2), 0.02, 1, 109)
        rounded_box(f"pe{d}", (0.9, 0.9, 0.3), (d * PORT_X, PORT_Y, 0.15), 0.05, 2, 109)
        # viga do alto avançando sobre o topo da torre
        rounded_box(f"braco{d}", (0.26, 11.6, 0.32), (d * PORT_X, PORT_Y + 5.6, PORT_TOP - 0.16), 0.04, 1, 113)
    rounded_box("travessa_alta", (2 * PORT_X + 0.32, 0.3, 0.3), (0, PORT_Y, PORT_TOP - 0.15), 0.04, 1, 113)
    rounded_box("travessa_fundo", (2 * PORT_X + 0.32, 0.3, 0.3), (0, PORT_Y + 11.2, PORT_TOP - 0.15), 0.04, 1, 113)
    # caixa da alavanca na base, ao lado do trilho direito
    rounded_box("caixa_alav", (0.7, 0.55, 1.0), (PORT_X + 1.1, PORT_Y - 0.2, 0.5), 0.06, 2, 109)
    rounded_box("tampa_alav", (0.74, 0.6, 0.06), (PORT_X + 1.1, PORT_Y - 0.2, 1.03), 0.02, 1, 113)
    rounded_box("fenda", (0.08, 0.42, 0.02), (PORT_X + 1.1, PORT_Y - 0.2, 1.065), 0.005, 1, 109)
    export("portico")


def alavanca():
    """Haste + manopla; origem no pino (gira em torno de X na engine). Manopla esférica de raio 0,13 a 0,95 m."""
    reset()
    cylinder("pino", 0.07, 0.2, (0, 0, 0), rot=(0, math.pi / 2, 0), k=109, verts=12)
    cylinder("haste", 0.045, 0.85, (0, 0, 0.42), k=108, verts=10)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13, location=(0, 0, 0.95), segments=16, ring_count=10)
    set_mat(bpy.context.object, 119)
    export("alavanca")


# ------------------------------------------------------------------------------------------- praça
def praca_props():
    """Parede baixa com um degrau de madeira pregado e corrimão; banco. Origem = pé da parede no meio."""
    reset()
    rounded_box("parede", (6.0, 0.6, 1.6), (0, 0.3, 0.8), 0.05, 2, 177)
    rounded_box("capa", (6.2, 0.75, 0.12), (0, 0.3, 1.66), 0.03, 1, 176)
    # degrau de madeira pregado na parede (só um): tábua com dois suportes
    rounded_box("degrau", (1.1, 0.55, 0.1), (0.6, -0.275, 0.4), 0.015, 1, 112)
    for d in (-1, 1):
        tapered(f"mao_francesa{d}", (0.08, 0.5), (0.08, 0.06), 0.06, 0.35, (0.6 + d * 0.4, -0.25, 0), 0.01, 112)
        for e in (-1, 1):  # pregos
            cylinder(f"prego{d}{e}", 0.018, 0.012, (0.6 + d * 0.4 + e * 0.05, -0.53, 0.4), rot=(math.pi / 2, 0, 0), k=108, verts=8)
    # corrimão lateral (à esquerda do degrau), preso na parede por dois postes
    for py in (-0.9, -0.1):
        cylinder(f"poste{py}", 0.05, 1.7, (-0.25, py, 0.85), k=112, verts=10, bevel=0.01)
    cylinder("corrimao", 0.045, 1.0, (-0.25, -0.5, 1.68), rot=(math.pi / 2, 0, 0), k=112, verts=10, bevel=0.01)
    # banco de praça (madeira e pés de ferro) mais à direita
    bx = 4.6
    for i in range(3):
        rounded_box(f"assento{i}", (2.4, 0.22, 0.08), (bx, -1.6 + i * 0.25, 0.62), 0.02, 1, 112)
    for i in range(2):
        rounded_box(f"encosto{i}", (2.4, 0.07, 0.2), (bx, -1.0, 0.86 + i * 0.26), 0.02, 1, 112)
    for d in (-1, 1):
        rounded_box(f"pe_banco{d}", (0.08, 0.8, 0.6), (bx + d * 1.0, -1.35, 0.3), 0.02, 1, 109)
        rounded_box(f"pe_enc{d}", (0.08, 0.08, 0.7), (bx + d * 1.0, -1.0, 0.95), 0.02, 1, 109)
    export("praca_props")


def prancheta():
    """Prancheta 0,9 x 1,2 (escala do boneco) com papel e escada desenhada a lápis até um telhado.
    Origem no centro; papel virado para -Y."""
    reset()
    rounded_box("tabua", (0.9, 0.035, 1.2), (0, 0, 0), 0.03, 2, 112)
    rounded_box("papel", (0.78, 0.008, 1.02), (0, -0.021, -0.05), 0.002, 1, 121)
    rounded_box("clipe", (0.32, 0.05, 0.1), (0, -0.03, 0.56), 0.015, 2, 108)

    def line(name, a, b, w=0.014):
        a, b = Vector((a[0], -0.027, a[1])), Vector((b[0], -0.027, b[1]))
        d = b - a
        ob = rounded_box(name, (w, 0.003, d.length), (0, 0, 0), 0.001, 1, 175)
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
        ob.location = (a + b) / 2

    # casinha com telhado no alto, escada encostada subindo até o telhado
    line("parede_e", (0.05, -0.5), (0.05, 0.12))
    line("parede_d", (0.33, -0.5), (0.33, 0.12))
    line("telhado1", (0.0, 0.12), (0.19, 0.34))
    line("telhado2", (0.19, 0.34), (0.38, 0.12))
    line("chao", (-0.36, -0.5), (0.36, -0.5))
    line("trilho1", (-0.30, -0.5), (0.0, 0.2))
    line("trilho2", (-0.18, -0.5), (0.1, 0.17))
    for i in range(1, 8):
        u = i / 8
        a = (-0.30 + 0.30 * u, -0.5 + 0.70 * u)
        b = (-0.18 + 0.28 * u, -0.5 + 0.67 * u)
        line(f"degrau{i}", a, b, 0.011)
    export("prancheta")


def fita_caixa():
    reset()
    cylinder("caixa", 0.16, 0.12, (0, 0, 0), rot=(math.pi / 2, 0, 0), k=113, verts=24, bevel=0.02)
    cylinder("tampa", 0.07, 0.02, (0, -0.065, 0), rot=(math.pi / 2, 0, 0), k=109, verts=16)
    rounded_box("boca", (0.08, 0.1, 0.04), (0.15, 0, -0.1), 0.01, 1, 109)
    export("fita_caixa")


ONLY = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for fn in (torre_pronta, torre_obra, bloco, portico, alavanca, praca_props, prancheta, fita_caixa):
    if not ONLY or fn.__name__ in ONLY:
        fn()
