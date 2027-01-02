# Tiro — a coxa (escala real, 1 unidade = 1 m). Eixo da bala = +X; a pele fica em x = 0 (virada para -X); o corte é o plano y = 0,
# virado para a câmera (-Y). Camadas em +X: epiderme, derme, gordura, músculo (fibras verticais), fêmur ao fundo.
# Reaproveita os materiais e a caixa do ombro em corte da flecha (mesma pele e camadas aprovadas).
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix
FL = '/home/user/Teste/canal/flecha/bl'; sys.path.insert(0, FL)
import ombro as O, flecha_obj as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tecidos as T
GLB = '/home/user/Teste/canal/tiro/sculta/projetil.glb'
LAY = [('Epiderme', 0.0, 0.0016), ('Derme', 0.0016, 0.0045), ('Gordura', 0.0045, 0.0200), ('Musculo', 0.0200, 0.0800), ('Osso', 0.0800, 0.1100)]
ZH = 0.07; YD = 0.05
L_B = 0.0155; R_B = 0.0045       # projétil do Sculta: 15,5 mm x 9,0 mm


def mat_cobre():
    return F.mat_aco('Cobre', rough=0.24, tint=(0.93, 0.56, 0.38))


def mat_simples(name, c, rough, sss=0.3, coat=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (0.003, 0.0008, 0.0006); b.inputs['Subsurface Scale'].default_value = 0.003
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.08
    return m


def mat_tunel():            # fibras esmagadas: vermelho-escuro úmido, coágulo e fibrina (cor fixa do túnel no vídeo inteiro)
    return T.tunel()


def mat_cicatriz():         # cicatriz: branco-perolado fibroso (cor fixa)
    return O.mat_tecido('Cicatriz', (0.74, 0.64, 0.60), (0.92, 0.86, 0.82), 0.30, 0.7, (0.004, 0.0030, 0.0025), 2200, fiber=True, wet=0.45)


def projetil(tip_x, y=0.0, z=0.0):
    """Importa o GLB do Sculta (eixo z, base em z=0) e deita no eixo +X com a ponta em tip_x."""
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=GLB)
    novos = [o for o in bpy.data.objects if o not in antes and o.type == 'MESH']
    b = novos[0]; b.name = 'Projetil'
    for o in bpy.data.objects:
        if o not in antes and o is not b and o.type != 'MESH': bpy.data.objects.remove(o)
    b.parent = None; bpy.context.view_layer.objects.active = b
    for o in bpy.context.selected_objects: o.select_set(False)
    b.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    # o glTF sai em Y-up: devolve o eixo da peça para Z pelo bbox (o lado comprido é o eixo)
    co = np.array([v.co[:] for v in b.data.vertices]); ext = co.max(0) - co.min(0); ax = int(np.argmax(ext))
    assert abs(ext[ax] - L_B) < 2e-4, ('escala do GLB', ext)
    # ponta = lado estreito do eixo comprido
    lo, hi = co[:, ax].min(), co[:, ax].max(); perto_hi = co[co[:, ax] > hi - 0.001]; perto_lo = co[co[:, ax] < lo + 0.001]
    rad = lambda P: np.linalg.norm(np.delete(P, ax, 1) - np.delete(co.mean(0), ax), axis=1).max()
    sgn = 1 if rad(perto_hi) < rad(perto_lo) else -1
    tipv = co.mean(0).copy(); tipv[ax] = hi if sgn > 0 else lo
    d = Vector((0, 0, 0)); d[ax] = sgn
    M = Matrix.Translation((tip_x, y, z)) @ d.to_track_quat('X', 'Z').to_matrix().to_4x4().inverted() @ Matrix.Translation(-Vector(tipv))
    b.data.transform(M); b.data.update()
    b.data.materials.clear(); b.data.materials.append(mat_cobre())
    for p in b.data.polygons: p.use_smooth = True
    b.modifiers.new('Suave', 'WEIGHTED_NORMAL')
    return b


def superelip(bm, A, B, e=0.6, amp=0.0):
    for v in bm.verts:
        n = v.co.normalized(); f = lambda c: math.copysign(abs(c) ** e, c)
        v.co = Vector((f(n.x) * A, f(n.y) * B, f(n.z) * B)) + n * amp * math.sin(n.x * 9 + n.z * 13)


def nariz_x(r):
    """Distância (m) da ponta até a superfície do nariz no raio r (perfil do Sculta: r = 4,5·(1-u^2,1)^0,5 em 9,3 mm)."""
    r = min(r, R_B); u = max(0.0, 1 - (r / R_B) ** 2) ** (1 / 2.1); return 0.0093 * (1 - u)


def pele_externa(dent=0.0, tip_x=None, hair=True, size=0.14, n=300):
    """Pele vista de fora (W1): placa com 2,5 mm, afundada em cone onde a ponta encosta (dent = profundidade)."""
    M = O.materiais()
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=n, y_segments=n, size=size / 2)
    for v in bm.verts:
        y, z = v.co.x, v.co.y; r = math.hypot(y, z)
        x = dent * math.exp(-(r / 0.0095) ** 2) + y * y / (2 * 0.085)       # coxa: superfície curva (raio ~8,5 cm) + cratera onde a ponta empurra
        if tip_x is not None and r < R_B: x = max(x, tip_x - nariz_x(r) + 0.00018)   # a pele fica sempre à frente do nariz (cede, não é atravessada)
        v.co = Vector((x, y, z))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.normal.x > 0: f.normal_flip()
    pe = O.mat_tecido('PeleExt', (0.50, 0.25, 0.155), (0.42, 0.20, 0.125), 0.40, 0.18, (0.004, 0.0014, 0.0009), 2600, poroso=True)
    bp_ = pe.node_tree.nodes['Principled BSDF']; bp_.inputs['Roughness'].default_value = 0.62; bp_.inputs['Specular IOR Level'].default_value = 0.22   # sem brilho de plástico no ângulo rasante
    ob = F._obj('PeleExterna', bm, [pe])
    so = ob.modifiers.new('Esp', 'SOLIDIFY'); so.thickness = 0.0025; so.offset = -1.0
    if hair:
        ps = ob.modifiers.new('Pelos', 'PARTICLE_SYSTEM').particle_system.settings
        ps.type = 'HAIR'; ps.count = 2600; ps.hair_length = 0.0022; ps.render_type = 'PATH'
        ps.root_radius = 0.00004; ps.tip_radius = 0.00001; ps.radius_scale = 1.0; ps.use_advanced_hair = True
        ps.brownian_factor = 0.0006; ps.roughness_2 = 0.0004
        mh = mat_simples('Pelo', (0.16, 0.10, 0.06), 0.4, 0.0); ob.data.materials.append(mh); ps.material = 2
    return ob


def bloco_corte(tunel_ate=None, tip_x=None, cavidade=None, cicatriz=False):
    """Coxa em corte (W2). tunel_ate: x da base da bala (o túnel vai da pele até ela); tip_x: bala dentro (encaixe do nariz);
    cavidade: (cx, rx, rr) cavidade temporária; cicatriz: casca perolada em volta da bala e túnel fechado."""
    M = T.materiais(); obs = {}
    # junção derme-epiderme ondulada (cristas epidérmicas ~1,2 mm), com as duas camadas seguindo a mesma onda
    rete = lambda z: 0.00022 * math.sin(z * 2 * math.pi / 0.0012) + 0.00008 * math.sin(z * 2 * math.pi / 0.0031 + 1.3)
    gfat = lambda z: 0.0006 * math.sin(z * 2 * math.pi / 0.011 + 0.4)          # limite derme-gordura irregular
    FX = {'Epiderme': (None, rete, 700), 'Derme': (rete, gfat, 700), 'Gordura': (gfat, None, 240)}
    for name, x0, x1 in LAY:
        f0, f1, nz = FX.get(name, (None, None, 80))
        obs[name] = O._box(name, x0, x1, -ZH, ZH, 0.0, YD, M[name], segx=6, segz=nz, fx0=f0, fx1=f1)
    cut = []
    kc = float(cicatriz)        # 0 = túnel aberto; 0..1 = cicatriz crescendo e túnel fechando; 1 = casca pronta
    if tunel_ate is not None and kc < 1.0:
        bm = bmesh.new(); L = tunel_ate + 0.01; rt = (R_B + 0.0004) * (1 - kc) + 0.0011 * kc
        bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=rt, radius2=rt, depth=L)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'Y'))
        bmesh.ops.translate(bm, verts=bm.verts, vec=(tunel_ate - L / 2 + 0.0002, 0, 0))
        c = F._obj('CortadorTunel', bm, [mat_tunel() if kc < 0.55 else mat_cicatriz()]); cut.append(c)
    if tip_x is not None and kc <= 0:        # encaixe (com a casca crescendo, o cortador da casca já envolve a bala): cópia da bala 2% maior (folga ~0,1 mm em volta; o tecido cede no formato dela)
        bb = projetil(tip_x); bb.name = 'CortadorNariz'; bb.modifiers.clear()
        c0 = Vector((tip_x - L_B / 2, 0, 0)); bb.data.transform(Matrix.Translation(c0) @ Matrix.Diagonal((1.02, 1.025, 1.025, 1)) @ Matrix.Translation(-c0))
        bb.data.materials.clear(); bb.data.materials.append(mat_tunel()); cut.append(bb)
    if cavidade:
        cx, rx, rr = cavidade
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=1.0)
        bmesh.ops.scale(bm, vec=(rx, rr, rr), verts=bm.verts); bmesh.ops.translate(bm, verts=bm.verts, vec=(cx, 0, 0))
        c = F._obj('CortadorCavidade', bm, [T.estirado()]); cut.append(c)
    for c in cut: c.hide_render = True; c.display_type = 'WIRE'
    vas, vcut = vasos()
    obs['vasos'] = vas
    if tunel_ate is not None and kc < 0.3:      # sangue saindo das pontas dos vasos que a bala cortou (gotas na parede do túnel)
        SA_, SV_ = T.sangue('SangueArterialR', (0.42, 0.012, 0.014)), T.sangue('SangueVenosoR', (0.17, 0.008, 0.028))
        for (tp, xv, rv) in (('veia', 0.0107, 0.0017), ('art', 0.0163, 0.00085), ('art', 0.0237, 0.0012), ('veia', 0.0267, 0.0015)):
            if xv > tunel_ate - 0.002: continue
            for sg in (-1, 1):
                bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1.0)
                bmesh.ops.scale(bm, vec=(rv * 1.6, rv * 1.0, 0.0016), verts=bm.verts)
                bmesh.ops.translate(bm, verts=bm.verts, vec=(xv + rv * 0.6, 0.0004, sg * (R_B + 0.0004 - 0.0006)))
                # escorre para baixo (para +x, fundo do túnel): cauda da gota
                for v in bm.verts:
                    if v.co.x > xv + rv * 0.6: v.co.x += (v.co.x - xv - rv * 0.6) * 1.2
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, -1, 0), clear_outer=True)
                bmesh.ops.holes_fill(bm, edges=bm.edges[:], sides=0)
                g_ = F._obj('GotaVaso', bm, [SA_ if tp == 'art' else SV_]); vas.append(g_)
    for name, x0, x1 in LAY:
        for c in vcut:
            md = obs[name].modifiers.new('B_' + c.name, 'BOOLEAN'); md.object = c; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    for v in vas:               # o túnel, o nariz da bala e a cavidade também cortam os vasos (a bala passa por eles)
        for c in cut:
            md = v.modifiers.new('B_' + c.name, 'BOOLEAN'); md.object = c; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.material_mode = 'TRANSFER'
    for name, x0, x1 in LAY:
        for c in cut:
            md = obs[name].modifiers.new('B_' + c.name, 'BOOLEAN'); md.object = c; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.material_mode = 'TRANSFER'
    if kc > 0 and tip_x is not None:
        cxp = tip_x - L_B / 2; ka = 0.15 + 0.85 * kc
        # casca: elipsoide oco (de fora 2,6–3,4 mm além da bala), só a metade de trás (y >= 0): o corte mostra a bala dentro dela
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=1.0)
        rng_ = np.random.default_rng(5)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'X'))   # polos no eixo Y (fora da vista): sem bico do solidify nas laterais
        superelip(bm, L_B / 2 + 0.0012 + 0.0022 * ka, R_B + 0.0009 + 0.0017 * ka)     # superfície levemente irregular (fibras assentando)
        bmesh.ops.translate(bm, verts=bm.verts, vec=(cxp, 0, 0))
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, -1, 0), clear_outer=True)
        cas = F._obj('Casca', bm, [mat_cicatriz()])
        so = cas.modifiers.new('Esp', 'SOLIDIFY'); so.thickness = 0.0013 * ka; so.offset = -1.0; so.use_rim = True
        obs['casca'] = cas
        # o tecido em volta da casca: o músculo encosta por fora dela (a casca ocupa o lugar do túnel perto da bala)
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=1.0)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'X'))
        superelip(bm, L_B / 2 + 0.0012 + 0.0022 * ka + 0.00012, R_B + 0.0009 + 0.0017 * ka + 0.00012); bmesh.ops.translate(bm, verts=bm.verts, vec=(cxp, 0, 0))
        oc = F._obj('CortadorCasca', bm, [mat_cicatriz()]); oc.hide_render = True; oc.display_type = 'WIRE'
        # linha de cicatriz onde era o túnel (fechou): faixa fina perolada da pele até a casca
        bm = bmesh.new(); L = cxp - L_B / 2
        bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.0011, radius2=0.0011, depth=L)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'Y'))
        bmesh.ops.translate(bm, verts=bm.verts, vec=(L / 2, 0, 0))
        lc = F._obj('CortadorLinha', bm, [mat_cicatriz()]); lc.hide_render = True; lc.display_type = 'WIRE'
        for v in obs['vasos']:
            for c in ((oc, lc) if kc >= 1 else (oc,)):
                md = v.modifiers.new('B_' + c.name, 'BOOLEAN'); md.object = c; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.material_mode = 'TRANSFER'
        for name, x0, x1 in LAY:
            for c in ((oc, lc) if kc >= 1 else (oc,)):
                md = obs[name].modifiers.new('B_' + c.name, 'BOOLEAN'); md.object = c; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.material_mode = 'TRANSFER'
    return obs


def _tubo(name, r, p0, p1, mats, fill, seg=40):
    """Cilindro de raio r de p0 a p1, só a metade de trás do plano do corte (y >= 0); fill: tampa a face do corte (sangue/nervo)."""
    bm = bmesh.new(); d = Vector(p1) - Vector(p0); L = d.length
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=L)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix()
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=q); bmesh.ops.translate(bm, verts=bm.verts, vec=(Vector(p0) + Vector(p1)) / 2)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, -1, 0), clear_outer=True)
    if fill: bmesh.ops.holes_fill(bm, edges=bm.edges[:], sides=0)
    return F._obj(name, bm, mats)


def vasos():
    """Veias, artérias e nervos da coxa no plano do corte. Correm ao longo da coxa (Z, na horizontal da tela) e alguns de frente
    (Y, aparecem como anéis). O túnel da bala corta os que cruzam o caminho dela. Cada um: parede translúcida + sangue dentro
    (folga de 2% do raio entre os dois) e um cortador um fio maior para abrir o canal no tecido."""
    ART, VEI, NER = T.parede('ParedeArteriaR', (0.78, 0.20, 0.17), 0.16), T.parede('ParedeVeiaR', (0.26, 0.10, 0.24), 0.10), T.nervo()
    SA, SV = T.sangue('SangueArterialR', (0.42, 0.012, 0.014)), T.sangue('SangueVenosoR', (0.17, 0.008, 0.028))
    L = [  # (tipo, raio, p0, p1, y do centro) — y > 0: o plano do corte abre o vaso ao meio, mostrando o sangue dentro
        ('veia', 0.0017, (0.0092, 0, -ZH), (0.0122, 0, ZH), 0.0009),     # veia superficial na gordura (a bala corta)
        ('art', 0.00085, (0.0178, 0, -ZH), (0.0148, 0, ZH), 0.0002),     # arteríola na gordura (a bala corta)
        ('ner', 0.0009, (0.0222, 0, -ZH), (0.0210, 0, ZH), 0.0002),      # ramo de nervo logo abaixo da fáscia (a bala corta)
        ('art', 0.0012, (0.0228, 0, -ZH), (0.0246, 0, ZH), 0.0003),      # ramo arterial do músculo (a bala corta)
        ('veia', 0.0015, (0.0262, 0, -ZH), (0.0272, 0, ZH), 0.0008),     # veia que acompanha a artéria (a bala corta)
        ('art', 0.0020, (0.0735, 0, -ZH), (0.0730, 0, ZH), 0.0005),      # feixe fundo: a bala para antes dele (passa perto)
        ('veia', 0.0024, (0.0785, 0, -ZH), (0.0790, 0, ZH), 0.0006),
        ('ner', 0.0013, (0.0760, 0, -ZH), (0.0762, 0, ZH), 0.0003),
    ]
    for (x, z, r, tp) in ((0.031, -0.012, 0.0006, 'art'), (0.034, 0.014, 0.0007, 'veia'), (0.044, -0.016, 0.0008, 'veia'), (0.049, 0.017, 0.0006, 'art'),
                          (0.058, -0.013, 0.0007, 'art'), (0.063, 0.015, 0.0008, 'veia'), (0.0125, -0.015, 0.0005, 'art'), (0.0135, 0.016, 0.0006, 'veia')):
        L.append((tp, r, (x, 0, z), (x, YD, z), None))                   # vasinhos de frente: anéis com sangue no plano do corte
    vas, cut = [], []
    for i, (tp, r, p0, p1, yc) in enumerate(L):
        off = Vector((0, yc or 0.0, 0))
        a, b = Vector(p0) + off, Vector(p1) + off
        if yc is None: a = a + Vector((0, -0.0005, 0))                   # o de frente começa um pouco antes do plano
        if tp == 'ner':
            n = _tubo('Nervo%d' % i, r, a, b, [NER], True); vas.append(n)
        else:
            w = _tubo('Parede%d' % i, r, a, b, [ART if tp == 'art' else VEI], False)
            so = w.modifiers.new('Esp', 'SOLIDIFY'); so.thickness = r * (0.22 if tp == 'art' else 0.12); so.offset = -1.0; so.use_rim = True
            s_ = _tubo('Sangue%d' % i, r * (0.76 if tp == 'art' else 0.86), a, b, [SA if tp == 'art' else SV], True)
            vas += [w, s_]
        c = _tubo('CortadorVaso%d' % i, r + 0.00012, a - (b - a).normalized() * 0.001, b + (b - a).normalized() * 0.001, [NER], True)
        c.hide_render = True; c.display_type = 'WIRE'; cut.append(c)
    return vas, cut


def luzes(center, quente=True):
    sc = bpy.context.scene; C = Vector(center)
    w = bpy.data.worlds.new('Mundo'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.40, 0.37, 0.34, 1) if quente else (0.20, 0.16, 0.14, 1); bg.inputs[1].default_value = 0.7
    def area(name, loc, size, energy, color):
        l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = energy; l.color = color
        o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = C + Vector(loc)
        o.rotation_euler = (C - o.location).to_track_quat('-Z', 'Y').to_euler(); return o
    return area


PISTOLA = '/home/user/Teste/canal/tiro/sculta/pistola.glb'
HDRI_RUA = '/tmp/claude-0/s/911050853812/scratchpad/tiro/tex/urban_street_01_2k.hdr'     # Poly Haven, CC0


def pistola():
    """Frente da pistola genérica (Sculta). Boca do cano em x = 0, eixo do cano = +X. Materiais finais aqui no Blender."""
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=PISTOLA)
    novos = [o for o in bpy.data.objects if o not in antes]
    mats = {'ferrolho': F.mat_aco('AcoOxidado', rough=0.32, tint=(0.045, 0.045, 0.05)),
            'cano': F.mat_aco('AcoCano', rough=0.22, tint=(0.42, 0.42, 0.44)),
            'guia': F.mat_aco('AcoOxidado', rough=0.32, tint=(0.045, 0.045, 0.05)),
            'armacao': mat_simples('Polimero', (0.035, 0.035, 0.038), 0.62, 0.0)}
    partes = []
    for o in novos:
        if o.type != 'MESH': continue
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
        nome = next((k for k in mats if k in o.name.lower()), None)
        o.data.materials.clear(); o.data.materials.append(mats[nome or 'armacao'])
        for p in o.data.polygons: p.use_smooth = False
        o.modifiers.new('Bisel', 'BEVEL').width = 0.0002
        partes.append(o)
    for o in novos:
        if o.type != 'MESH': bpy.data.objects.remove(o)
    # o glTF sai em Y-up: confere o eixo do cano pelo bbox (comprimento 95 mm) e a boca em x = 0
    co = np.array([(o.matrix_world @ v.co)[:] for o in partes for v in o.data.vertices])
    ext = co.max(0) - co.min(0)
    return partes, co.min(0), co.max(0)


def gas_e_clarao(x0=0.0, k=1.0):
    """Gás de saída (volume com ruído, cinza claro) e clarão curto (emissão laranja), pequenos, na boca do cano."""
    m = bpy.data.materials.new('Gas'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; N.remove(N['Principled BSDF'])
    out = N['Material Output']; v = N.new('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value = (0.82, 0.80, 0.78, 1)
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 110; nz.inputs['Detail'].default_value = 10; nz.inputs['Roughness'].default_value = 0.65
    gr = N.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    tc = N.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], gr.inputs['Vector']); nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(gr.outputs['Fac'], mu.inputs[0]); nt.links.new(nz.outputs['Fac'], mu.inputs[1])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.42; mr.inputs['To Max'].default_value = 140 * k; nt.links.new(mu.outputs[0], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], v.inputs['Density']); nt.links.new(v.outputs[0], out.inputs['Volume'])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(x0 + 0.012, 0, 0)); g = bpy.context.object; g.name = 'Gas'; g.scale = (0.026, 0.020, 0.020); g.data.materials.append(m)
    e = bpy.data.materials.new('Clarao'); e.use_nodes = True; N = e.node_tree.nodes; N.remove(N['Principled BSDF'])
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1.0, 0.55, 0.18, 1); em.inputs['Strength'].default_value = 25 * k
    e.node_tree.links.new(em.outputs[0], N['Material Output'].inputs['Surface'])
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.0045, radius2=0.0002, depth=0.010, location=(x0 + 0.004, 0, 0), rotation=(0, math.radians(90), 0))
    c = bpy.context.object; c.name = 'Clarao'; c.data.materials.append(e)
    return g, c
