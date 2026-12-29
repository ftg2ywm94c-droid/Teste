# Armadura — veste o personagem fixo (assets/personagem-raio-x.blend, MPFB 2) com gambeson + armadura de placas.
# Só roupa de cena: o rig, o corpo e o rosto NÃO mudam. Tudo modelado aqui no Blender (sem modelo baixado).
#   exec(open('armadura_personagem.py').read()); vestir()
# Peças (cada placa é rígida, presa a UM osso pelo modificador Armature):
#   gambeson (cópia da malha do corpo, 16 mm para fora, linho acolchoado, malha de anéis na axila)
#   peitoral+costeiro (couraça) → spine02 · espaldar + besagew → shoulder01 · braçal (rerebrace) → upperarm01 · avambraço → lowerarm01
# Construção das placas: raios medidos do eixo do osso até o gambeson (em REST), convexificados e suavizados → aço curvo liso.
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
_HERE_A = os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else '/home/user/Teste/canal/armadura/bl'
_TEX_A = os.path.join('/home/user/Teste/canal/armadura/bl', 'tex')

def _upd(): bpy.context.view_layer.update()

def _rest_coords(ob, arm):
    pp = arm.data.pose_position; arm.data.pose_position = 'REST'
    mods = [(m, m.show_viewport) for m in ob.modifiers if m.type in ('MASK', 'SUBSURF', 'NODES', 'DISPLACE')]
    for m, _ in mods: m.show_viewport = False
    _upd(); e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh()
    co = [ob.matrix_world @ v.co for v in me.vertices]; e.to_mesh_clear()
    for m, sv in mods: m.show_viewport = sv
    arm.data.pose_position = pp; _upd(); return co

# ------------------------------------------------------------------ materiais
def mat_aco(name='aco'):
    m = bpy.data.materials.new(name); nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord')
    b.inputs['Metallic'].default_value = 1.0; b.inputs['Base Color'].default_value = (0.62, 0.64, 0.67, 1)
    # riscos finos (ruído esticado numa direção) + manchas de uso → rugosidade 0,25–0,45
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (60, 60, 900); L(tc.outputs['Object'], mp.inputs['Vector'])
    rs = N.new('ShaderNodeTexNoise'); rs.inputs['Detail'].default_value = 2; L(mp.outputs['Vector'], rs.inputs['Vector'])
    rk = N.new('ShaderNodeMapRange'); rk.inputs['From Min'].default_value = 0.55; rk.inputs['From Max'].default_value = 0.75; L(rs.outputs['Fac'], rk.inputs['Value'])
    mn = N.new('ShaderNodeTexNoise'); mn.inputs['Scale'].default_value = 7; mn.inputs['Detail'].default_value = 6; L(tc.outputs['Object'], mn.inputs['Vector'])
    ro = N.new('ShaderNodeMath'); ro.operation = 'MULTIPLY_ADD'; L(mn.outputs['Fac'], ro.inputs[0]); ro.inputs[1].default_value = 0.20; ro.inputs[2].default_value = 0.24
    ro2 = N.new('ShaderNodeMath'); ro2.operation = 'MULTIPLY_ADD'; L(rk.outputs['Result'], ro2.inputs[0]); ro2.inputs[1].default_value = 0.12; L(ro.outputs[0], ro2.inputs[2])
    L(ro2.outputs[0], b.inputs['Roughness'])
    tint = N.new('ShaderNodeMix'); tint.data_type = 'RGBA'; L(mn.outputs['Fac'], tint.inputs[0])
    tint.inputs[6].default_value = (0.42, 0.44, 0.47, 1); tint.inputs[7].default_value = (0.56, 0.57, 0.60, 1); L(tint.outputs[2], b.inputs['Base Color'])
    # amassados rasos + riscos no relevo
    dn = N.new('ShaderNodeTexNoise'); dn.inputs['Scale'].default_value = 18; dn.inputs['Detail'].default_value = 3; L(tc.outputs['Object'], dn.inputs['Vector'])
    hh = N.new('ShaderNodeMath'); hh.operation = 'MULTIPLY_ADD'; L(rk.outputs['Result'], hh.inputs[0]); hh.inputs[1].default_value = -0.3; L(dn.outputs['Fac'], hh.inputs[2])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.08; bp.inputs['Distance'].default_value = 0.002; L(hh.outputs[0], bp.inputs['Height'])
    # marcas de martelo do aço forjado: covinhas rasas e irregulares (voronoi suave distorcido)
    wn = N.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 25; L(tc.outputs['Object'], wn.inputs['Vector'])
    wv = N.new('ShaderNodeMix'); wv.data_type = 'VECTOR'; wv.inputs[0].default_value = 0.012; L(tc.outputs['Object'], wv.inputs[4]); L(wn.outputs['Color'], wv.inputs[5])
    hv = N.new('ShaderNodeTexVoronoi'); hv.feature = 'SMOOTH_F1'; hv.inputs['Scale'].default_value = 55; hv.inputs['Smoothness'].default_value = 0.6; L(wv.outputs[1], hv.inputs['Vector'])
    bh = N.new('ShaderNodeBump'); bh.inputs['Strength'].default_value = 0.10; bh.inputs['Distance'].default_value = 0.0012; L(hv.outputs['Distance'], bh.inputs['Height']); L(bp.outputs['Normal'], bh.inputs['Normal'])
    tint.inputs[6].default_value = (0.36, 0.37, 0.39, 1); tint.inputs[7].default_value = (0.50, 0.51, 0.53, 1)     # aço, não cromo
    ro.inputs[2].default_value = 0.28
    L(bh.outputs['Normal'], b.inputs['Normal'])
    return m, (N, L, b, tc, tint, bh)

def mat_aco_gravado(texto_png, x0, x1, z0, z1):
    """Aço com o nome do canal gravado (gravura escura e funda) numa janela do peitoral (coordenadas de objeto, frente y<0)."""
    m, (N, L, b, tc, tint, bp) = mat_aco('aco_peitoral')
    sx = N.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sx.inputs['Vector'])
    u = N.new('ShaderNodeMapRange'); u.inputs['From Min'].default_value = x0; u.inputs['From Max'].default_value = x1; L(sx.outputs['X'], u.inputs['Value'])
    v = N.new('ShaderNodeMapRange'); v.inputs['From Min'].default_value = z0; v.inputs['From Max'].default_value = z1; L(sx.outputs['Z'], v.inputs['Value'])
    for n_ in (u, v): n_.clamp = False
    cj = N.new('ShaderNodeCombineXYZ'); L(u.outputs['Result'], cj.inputs['X']); L(v.outputs['Result'], cj.inputs['Y'])
    im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(texto_png, check_existing=True); im.image.colorspace_settings.name = 'Non-Color'
    im.extension = 'CLIP'; L(cj.outputs['Vector'], im.inputs['Vector'])
    fr = N.new('ShaderNodeMath'); fr.operation = 'LESS_THAN'; L(sx.outputs['Y'], fr.inputs[0]); fr.inputs[1].default_value = 0.0      # só na frente
    mk = N.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'; L(im.outputs['Color'], mk.inputs[0]); L(fr.outputs[0], mk.inputs[1])
    dk = N.new('ShaderNodeMix'); dk.data_type = 'RGBA'; L(mk.outputs[0], dk.inputs[0]); L(tint.outputs[2], dk.inputs[6]); dk.inputs[7].default_value = (0.05, 0.05, 0.055, 1)
    L(dk.outputs[2], b.inputs['Base Color'])
    rr = N.new('ShaderNodeMix'); rr.data_type = 'FLOAT'; L(mk.outputs[0], rr.inputs[0]); L(b.inputs['Roughness'].links[0].from_socket, rr.inputs[2]); rr.inputs[3].default_value = 0.7
    L(rr.outputs[0], b.inputs['Roughness'])
    gb = N.new('ShaderNodeBump'); gb.inputs['Strength'].default_value = 0.6; gb.inputs['Distance'].default_value = 0.0008; gb.invert = True
    L(mk.outputs[0], gb.inputs['Height']); L(bp.outputs['Normal'], gb.inputs['Normal']); L(gb.outputs['Normal'], b.inputs['Normal'])
    return m

def mat_linho():
    """Gambeson: linho bege acolchoado — costuras verticais fundas (wave) + trama fina."""
    m = bpy.data.materials.new('gambeson'); nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord')
    wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.wave_profile = 'SIN'; wv.inputs['Scale'].default_value = 9
    wv.inputs['Distortion'].default_value = 0.4; L(tc.outputs['Object'], wv.inputs['Vector'])
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; L(wv.outputs['Fac'], pw.inputs[0]); pw.inputs[1].default_value = 0.35     # costura estreita e funda, gomo largo e cheio
    tr = N.new('ShaderNodeTexNoise'); tr.inputs['Scale'].default_value = 1400; tr.inputs['Detail'].default_value = 2; L(tc.outputs['Object'], tr.inputs['Vector'])
    hh = N.new('ShaderNodeMath'); hh.operation = 'MULTIPLY_ADD'; L(tr.outputs['Fac'], hh.inputs[0]); hh.inputs[1].default_value = 0.08; L(pw.outputs[0], hh.inputs[2])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.7; bp.inputs['Distance'].default_value = 0.006; L(hh.outputs[0], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9; L(tc.outputs['Object'], nz.inputs['Vector'])
    cr = N.new('ShaderNodeMix'); cr.data_type = 'RGBA'; L(nz.outputs['Fac'], cr.inputs[0]); cr.inputs[6].default_value = (0.36, 0.30, 0.21, 1); cr.inputs[7].default_value = (0.47, 0.40, 0.29, 1)
    sh = N.new('ShaderNodeMix'); sh.data_type = 'RGBA'; sh.blend_type = 'MULTIPLY'; L(pw.outputs[0], sh.inputs[0]); L(cr.outputs[2], sh.inputs[6]); sh.inputs[7].default_value = (1, 1, 1, 1)
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L(pw.outputs[0], inv.inputs[1])
    dk = N.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; L(inv.outputs[0], dk.inputs[0]); L(cr.outputs[2], dk.inputs[6]); dk.inputs[7].default_value = (0.55, 0.50, 0.44, 1)
    L(dk.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.85; b.inputs['Sheen Weight'].default_value = 0.4
    return m

def mat_malha():
    """Malha de anéis (axila): anéis por textura (tijolo deslocado + distância ao centro) com normal e furos escuros."""
    m = bpy.data.materials.new('malha'); nt = m.node_tree; _nos_malha(nt.nodes, nt.links.new, nt.nodes['Principled BSDF']); return m
def _nos_malha(N, L, b):
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (110, 110, 110); L(tc.outputs['Object'], mp.inputs['Vector'])
    vo = N.new('ShaderNodeTexVoronoi'); vo.voronoi_dimensions = '3D'; vo.inputs['Randomness'].default_value = 0.0; L(mp.outputs['Vector'], vo.inputs['Vector'])
    ring = N.new('ShaderNodeMapRange'); ring.inputs['From Min'].default_value = 0.22; ring.inputs['From Max'].default_value = 0.42; L(vo.outputs['Distance'], ring.inputs['Value'])
    ring2 = N.new('ShaderNodeMath'); ring2.operation = 'PINGPONG'; L(ring.outputs['Result'], ring2.inputs[0]); ring2.inputs[1].default_value = 0.5
    rr = N.new('ShaderNodeMath'); rr.operation = 'MULTIPLY'; L(ring2.outputs[0], rr.inputs[0]); rr.inputs[1].default_value = 2.0
    b.inputs['Metallic'].default_value = 1.0; b.inputs['Roughness'].default_value = 0.38
    dk = N.new('ShaderNodeMix'); dk.data_type = 'RGBA'; L(rr.outputs[0], dk.inputs[0]); dk.inputs[6].default_value = (0.08, 0.08, 0.085, 1); dk.inputs[7].default_value = (0.50, 0.51, 0.53, 1)
    L(dk.outputs[2], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.9; bp.inputs['Distance'].default_value = 0.0015; L(rr.outputs[0], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
    return b

# ------------------------------------------------------------------ casca de aço em volta de um eixo
def casca(name, p0, p1, bvh, u_ref, osso, arm, folga=0.006, n_ang=128, dz=0.008, manter=None, esp=0.0025, conv=6, liso=6, rmin=0.03, borda=0.0028, R_in=None, extra=0.0, rmax=None):
    """Tubo ao longo de p0→p1. Raio(t, θ) = última superfície do alvo na direção θ + folga, convexificado em θ e suavizado.
    manter(t, θ) → False remove a face (cava do braço, decote). Rígida ao `osso`."""
    a = (p1 - p0); Ltot = a.length; a.normalize(); u = (u_ref - a * u_ref.dot(a)).normalized(); v = a.cross(u)
    nT = max(2, int(Ltot / dz) + 1); ts = [i / (nT - 1) for i in range(nT)]; ths = [2 * math.pi * j / n_ang for j in range(n_ang)]
    R = np.full((nT, n_ang), np.nan)
    if R_in is not None: R = R_in.copy(); bvh = None
    for i, t in enumerate(ts if bvh is not None else []):
        o = p0 + (p1 - p0) * t
        for j, th in enumerate(ths):
            d = u * math.cos(th) + v * math.sin(th); far = None; p = o
            for _ in range(10):
                h = bvh.ray_cast(p, d, 1.0)
                if h[0] is None: break
                fd_ = (h[0] - o).dot(d)
                if rmax is not None and fd_ > rmax: break
                far = fd_; p = h[0] + d * 0.001
            if far is not None: R[i, j] = far + folga
    # buracos (sem acerto) → vizinhos
    for _ in range(40):
        bad = np.isnan(R)
        if not bad.any(): break
        Rp = np.where(bad, 0, R); W = (~bad).astype(float)
        S = sum(np.roll(Rp, s, 1) for s in (-1, 1)) + np.vstack([Rp[:1], Rp[:-1]]) + np.vstack([Rp[1:], Rp[-1:]])
        C = sum(np.roll(W, s, 1) for s in (-1, 1)) + np.vstack([W[:1], W[:-1]]) + np.vstack([W[1:], W[-1:]])
        R = np.where(bad & (C > 0), S / np.maximum(C, 1), R)
    R = np.nan_to_num(R, nan=rmin); R = np.maximum(R, rmin); R0 = R.copy()
    for _ in range(conv):                                                     # convexifica: nunca côncavo entre vizinhos (em θ e no eixo)
        for st in (1, 2, 4):
            R = np.maximum(R, (np.roll(R, st, 1) + np.roll(R, -st, 1)) / 2)
        if nT > 4: R[1:-1] = np.maximum(R[1:-1], (R[:-2] + R[2:]) / 2)
    for _ in range(liso):                                                     # suaviza sem ficar menor que o medido
        Rs = (np.roll(R, 1, 1) + np.roll(R, -1, 1) + 2 * R) / 4
        Rs = (np.vstack([Rs[:1], Rs[:-1]]) + np.vstack([Rs[1:], Rs[-1:]]) + 2 * Rs) / 4
        R = np.maximum(Rs, R0)
    global _ULTIMO_R; _ULTIMO_R = R.copy(); R = R + extra
    bm = bmesh.new(); VV = [[None] * n_ang for _ in range(nT)]
    for i, t in enumerate(ts):
        o = p0 + (p1 - p0) * t
        for j, th in enumerate(ths): VV[i][j] = bm.verts.new(o + (u * math.cos(th) + v * math.sin(th)) * R[i, j])
    for i in range(nT - 1):
        for j in range(n_ang):
            jn = (j + 1) % n_ang; tm = (ts[i] + ts[i + 1]) / 2; thm = (ths[j] + (ths[j] + 2 * math.pi / n_ang)) / 2
            if manter and not manter(tm, thm % (2 * math.pi)): continue
            f = bm.faces.new((VV[i][j], VV[i][jn], VV[i + 1][jn], VV[i + 1][j])); f.smooth = True
    bmesh.ops.delete(bm, geom=[x for x in bm.verts if not x.link_faces], context='VERTS')
    for _ in range(14):
        nov = {}
        for x in bm.verts:
            if not x.is_boundary: continue
            nb = [e.other_vert(x) for e in x.link_edges if e.is_boundary]
            if len(nb) == 2: nov[x] = x.co * 0.5 + (nb[0].co + nb[1].co) * 0.25
        for x, c in nov.items(): x.co = c
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # normais para fora do eixo
    for f in bm.faces:
        c = f.calc_center_median(); t = (c - p0).dot(a); radial = c - (p0 + a * t)
        if f.normal.dot(radial) < 0: f.normal_flip()
    # borda virada: tubo redondo no contorno, por fora da chapa (como a borda enrolada do aço)
    loops = []; usadas = set()
    bnd = [e for e in bm.edges if e.is_boundary]
    for e0 in bnd:
        if e0 in usadas: continue
        cad = [e0.verts[0], e0.verts[1]]; usadas.add(e0)
        while True:
            v = cad[-1]; nx = [e for e in v.link_edges if e.is_boundary and e not in usadas]
            if not nx: break
            e = nx[0]; usadas.add(e); w_ = e.other_vert(v)
            if w_ == cad[0]: break
            cad.append(w_)
        if len(cad) > 4: loops.append([(x.co.copy(), x.normal.copy()) for x in cad])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if borda and loops:
        cu = bpy.data.curves.new(name + '_borda', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = borda; cu.bevel_resolution = 3; cu.use_fill_caps = True
        for lp in loops:
            sp = cu.splines.new('POLY'); sp.points.add(len(lp) - 1); sp.use_cyclic_u = True
            for k, (co, nn) in enumerate(lp):
                q = co + nn * (esp * 0.5 + borda * 0.55); sp.points[k].co = (q.x, q.y, q.z, 1)
            sp.use_smooth = True
        cob = bpy.data.objects.new(name + '_borda', cu); bpy.context.scene.collection.objects.link(cob)
        dg0 = bpy.context.evaluated_depsgraph_get(); mb = bpy.data.meshes.new_from_object(cob.evaluated_get(dg0)); bpy.data.objects.remove(cob); bpy.data.curves.remove(cu)
        for pl in mb.polygons: pl.use_smooth = True
        rb = bpy.data.objects.new(name + '_borda', mb); bpy.context.scene.collection.objects.link(rb)
        vgb = rb.vertex_groups.new(name=osso); vgb.add(list(range(len(mb.vertices))), 1.0, 'REPLACE')
        amb = rb.modifiers.new('Armature', 'ARMATURE'); amb.object = arm; ob['borda'] = rb.name
    sd = ob.modifiers.new('espessura', 'SOLIDIFY'); sd.thickness = esp; sd.offset = 1.0; sd.use_rim = True; sd.use_even_offset = True
    bv = ob.modifiers.new('borda', 'BEVEL'); bv.width = 0.0012; bv.segments = 2; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(50)
    ss = ob.modifiers.new('liso', 'SUBSURF'); ss.levels = 1; ss.render_levels = 2
    vg = ob.vertex_groups.new(name=osso); vg.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
    am = ob.modifiers.new('Armature', 'ARMATURE'); am.object = arm
    while ob.modifiers.find('Armature') > 0: bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_move_up(modifier='Armature')
    return ob

def _texto_png(path):
    from PIL import Image, ImageDraw, ImageFont
    W_, H_ = 1600, 520; im = Image.new('L', (W_, H_), 0); d = ImageDraw.Draw(im)
    fb = None
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(f): fb = f; break
    F1 = ImageFont.truetype(fb, 300) if fb else ImageFont.load_default(); F2 = ImageFont.truetype(fb, 150) if fb else F1
    d.text((40, 0), 'Raio X', font=F1, fill=255); d.text((560, 320), 'Curioso', font=F2, fill=255)
    os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path)

# ------------------------------------------------------------------ vestir
def vestir(arm=None, body=None, gravar_nome=True):
    sc = bpy.context.scene
    arm = arm or bpy.data.objects['Raio_rig']; body = body or bpy.data.objects['Raio_body']
    def rh(b): return arm.matrix_world @ arm.data.bones[b].head_local
    def rt(b): return arm.matrix_world @ arm.data.bones[b].tail_local
    REST = _rest_coords(body, arm)
    gi = {g.name: g.index for g in body.vertex_groups}
    def grp(k): return {gi[n] for n in gi if n.startswith(k)}
    G_MAO = grp('finger') | grp('wrist') | grp('metacarpal') | grp('hand')
    G_CAB = {gi[n] for n in gi if any(n.startswith(k) for k in ('head', 'neck', 'jaw', 'eye', 'levator', 'ears', 'lips', 'tongue', 'oris', 'orbicularis', 'temporalis', 'risorius', 'special', 'helper', 'joint', 'JointCubes', 'HelperGeometry'))}
    G_BRACO = grp('upperarm') | grp('lowerarm') | grp('shoulder')
    G_PERNA = grp('upperleg') | grp('lowerleg') | grp('foot') | grp('toe')
    Z_HIP = (rh('upperleg01.L').z + rh('upperleg01.R').z) / 2; Z_BAIXO = Z_HIP - 0.24; Z_PESC = rh('neck01').z - 0.015
    def w_of(v): return {g.group: g.weight for g in v.groups}
    def no_gamb(v, enc=0.0):
        co = REST[v.index]; w = w_of(v)
        if not (Z_BAIXO + enc < co.z < Z_PESC - enc): return False
        if sum(w.get(k, 0) for k in G_MAO) > 0.02 or sum(w.get(k, 0) for k in G_CAB) > 0.02: return False
        if enc > 0 and sum(w.get(k, 0) for k in G_MAO) > 0.0: return False
        if enc == 0 and gi.get('body') is not None and w.get(gi['body'], 0) < 0.5: return False
        return True
    # roupa casual: some de cima (fica só a calça abaixo do gambeson) e sapato fica
    suit = bpy.data.objects.get('Human.male_casualsuit06')
    if suit:
        SR = _rest_coords(suit, arm); vgs = suit.vertex_groups.new(name='sob_gambeson')
        vgs.add([i for i, c in enumerate(SR) if c.z > Z_BAIXO + 0.07], 1.0, 'REPLACE')
        mk = suit.modifiers.new('sob_gambeson', 'MASK'); mk.vertex_group = 'sob_gambeson'; mk.invert_vertex_group = True
    # gambeson = cópia da região do corpo (mesmo rig e pesos), 16 mm para fora, com espessura
    gb = body.copy(); gb.data = body.data.copy(); gb.name = 'gambeson'; sc.collection.objects.link(gb)
    for c in [c for c in gb.children]: pass
    bm = bmesh.new(); bm.from_mesh(gb.data); bm.verts.ensure_lookup_table()
    keep = {v.index for v in gb.data.vertices if no_gamb(v)}
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context='VERTS'); bm.to_mesh(gb.data); bm.free()
    if gb.data.shape_keys:
        for kb in list(gb.data.shape_keys.key_blocks)[1:]:
            if kb.name.startswith('!ex-'): kb.value = 0.0
    for m in list(gb.modifiers):
        if m.type not in ('ARMATURE', 'SUBSURF'): gb.modifiers.remove(m)
    vgf = gb.vertex_groups.new(name='folga_w')                               # em cima do ombro (sob o espaldar) o acolchoado fica comprimido
    for vv in gb.data.vertices:
        c = gb.matrix_world @ vv.co; w_ = 1.0
        for s_ in ('L', 'R'):
            q = rh('upperarm01.' + s_); d_ = c - q
            if d_.z > -0.05 and abs(c.x) > 0.13:
                w_ = min(w_, 1.0 - 0.45 * min(1.0, max(0.0, (d_.z + 0.05) / 0.04)) * min(1.0, max(0.0, (0.16 - d_.length) / 0.04)))
        vgf.add([vv.index], w_, 'REPLACE')
    dsp = gb.modifiers.new('folga', 'DISPLACE'); dsp.strength = 0.016; dsp.mid_level = 0.0; dsp.vertex_group = 'folga_w'
    sol = gb.modifiers.new('espessura', 'SOLIDIFY'); sol.thickness = 0.004; sol.offset = -1.0
    bpy.context.view_layer.objects.active = gb
    for nm in ('folga', 'espessura'):
        while gb.modifiers.find(nm) > gb.modifiers.find('Subdivision') if gb.modifiers.find('Subdivision') >= 0 else False: bpy.ops.object.modifier_move_up(modifier=nm)
    M_LIN, M_MAL = mat_linho(), mat_malha()
    nt = M_LIN.node_tree; out = nt.nodes['Material Output']; bl_ = nt.nodes['Principled BSDF']
    bm_ = _nos_malha(nt.nodes, nt.links.new, nt.nodes.new('ShaderNodeBsdfPrincipled'))
    atn = nt.nodes.new('ShaderNodeAttribute'); atn.attribute_name = 'malha'
    ms = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(atn.outputs['Fac'], ms.inputs[0]); nt.links.new(bl_.outputs[0], ms.inputs[1])
    nt.links.new(bm_.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs['Surface'])
    gb.data.materials.clear(); gb.data.materials.append(M_LIN)
    # corpo some por baixo do gambeson (como as roupas do MPFB), por dentro da borda
    dg_ = body.vertex_groups.new(name='Delete.gambeson')
    for v in body.data.vertices:
        if no_gamb(v, enc=0.006): dg_.add([v.index], 1.0, 'REPLACE')
    mk = body.modifiers.new('Delete.gambeson', 'MASK'); mk.vertex_group = 'Delete.gambeson'; mk.invert_vertex_group = True
    _upd()
    # ---- alvo das placas: CORPO em REST, separado por grupo de ossos (o braço em A não entra no tronco); folga soma gambeson
    BV = [REST[i] for i in range(len(REST))]; BFACES = [tuple(p.vertices) for p in body.data.polygons]
    PV = body.data.vertices
    def peso(i, G): return sum(g.weight for g in PV[i].groups if g.group in G)
    G_TRONCO = {gi[n] for n in gi if n.startswith(('spine', 'pelvis', 'breast', 'clavicle', 'body', 'root'))}
    G_UA = {s_: {gi[n] for n in gi if n.startswith(('upperarm', 'shoulder')) and n.endswith(s_)} for s_ in ('L', 'R')}
    G_LA = {s_: {gi[n] for n in gi if n.startswith('lowerarm') and n.endswith(s_)} for s_ in ('L', 'R')}
    def bvh_g(cond):
        ok = [cond(i) for i in range(len(BV))]; return BVHTree.FromPolygons(BV, [f for f in BFACES if all(ok[i] for i in f)])
    G_BR_ALL = G_UA['L'] | G_UA['R'] | G_LA['L'] | G_LA['R'] | G_MAO
    # tronco: a superfície de FORA do gambeson (já com a folga de 16 mm), só a parte do tronco (pesos do próprio gambeson)
    pp_ = arm.data.pose_position; arm.data.pose_position = 'REST'
    _ms = [(m, m.show_viewport) for m in gb.modifiers if m.type in ('SUBSURF', 'SOLIDIFY')]
    for m, _ in _ms: m.show_viewport = False
    _upd(); _e = gb.evaluated_get(bpy.context.evaluated_depsgraph_get()); _m = _e.to_mesh()
    GV = [gb.matrix_world @ x.co for x in _m.vertices]; GF = [tuple(pl.vertices) for pl in _m.polygons]; _e.to_mesh_clear()
    for m, sv in _ms: m.show_viewport = sv
    arm.data.pose_position = pp_; _upd()
    gbi = {g.index: g.name for g in gb.vertex_groups}
    def gpeso(i, nomes): return sum(g.weight for g in gb.data.vertices[i].groups if gbi[g.group].startswith(nomes))
    okg = [gpeso(i, ('upperarm', 'lowerarm', 'shoulder', 'finger', 'wrist', 'metacarpal', 'hand')) < 0.05 for i in range(len(GV))]
    BT = BVHTree.FromPolygons(GV, [f for f in GF if all(okg[i] for i in f)])
    axL, axR = rh('upperarm01.L'), rh('upperarm01.R')
    at = gb.data.attributes.new('malha', 'FLOAT', 'POINT')                     # malha de anéis na axila: peso suave por vértice (REST)
    for i, c in enumerate(GV):
        w_ = 0.0
        for ax_ in (axL, axR):
            d_ = c - ax_; r_ = math.sqrt(d_.x ** 2 * 0.6 + d_.y ** 2 + (max(d_.z, 0) * 3) ** 2 + min(d_.z, 0) ** 2 * 0.5)
            w_ = max(w_, min(1.0, max(0.0, (0.15 - r_) / 0.03)))
        at.data[i].value = w_
    vgt = gb.vertex_groups.new(name='sob_couraca')                            # só a região da axila é mantida por dentro da couraça
    vgt.add([i for i in range(len(GV)) if min((GV[i] - axL).length, (GV[i] - axR).length) < 0.17 and gpeso(i, ('upperarm', 'shoulder')) < 0.6], 1.0, 'REPLACE')
    GAMB = 0.016 + 0.004                                                     # folga + espessura do gambeson
    ombroL = rh('upperarm01.L')
    z_bx, z_tp = Z_HIP + 0.02, rh('neck01').z - 0.075
    zc_cava = ombroL.z - 0.06
    def manter_couraça(t, th):
        z = z_bx + (z_tp - z_bx) * t; sn = math.sin(th)
        dlado = min(abs(th), abs(th - 2 * math.pi), abs(th - math.pi))          # θ≈0 e θ≈π são os lados (±x)
        if ((z - zc_cava) / 0.19) ** 2 + (dlado / 0.80) ** 2 < 1: return False  # cava do braço
        return True
    yc = rh('spine02').y
    cou = casca('couraca', Vector((0, yc, z_bx)), Vector((0, yc, z_tp)), BT, Vector((1, 0, 0)), 'spine02', arm, folga=0.004 + 0.008, n_ang=160, manter=manter_couraça, conv=40, liso=30)
    pecas = [cou]
    prox = casca('_couraca_proxy', Vector((0, yc, z_bx)), Vector((0, yc, z_tp + 0.04)), BT, Vector((1, 0, 0)), 'spine02', arm, folga=0.004 + 0.008, n_ang=160, conv=40, liso=30, borda=0)
    for m_ in list(prox.modifiers):
        if m_.type != 'ARMATURE': prox.modifiers.remove(m_)
    prox.hide_render = True; prox.visible_camera = prox.visible_shadow = prox.visible_diffuse = prox.visible_glossy = prox.visible_transmission = False
    for alvo_, off_ in ((prox, 0.004),):    # couraça sem cava (invisível): o gambeson da axila nunca sai por fora da superfície da couraça
        sw = gb.modifiers.new('dentro_' + alvo_.name, 'SHRINKWRAP'); sw.target = alvo_; sw.wrap_method = 'NEAREST_SURFACEPOINT'
        sw.wrap_mode = 'INSIDE'; sw.offset = off_; sw.vertex_group = 'sob_couraca'
        bpy.context.view_layer.objects.active = gb
        while gb.modifiers.find(sw.name) > gb.modifiers.find('espessura'): bpy.ops.object.modifier_move_up(modifier=sw.name)
    zf0, zf1 = z_bx - 0.155, z_bx + 0.025; DZF = 0.005
    nf = int(round((zf1 - zf0) / DZF)) + 1; zf1 = zf0 + DZF * (nf - 1)
    tmp = casca('_fralda', Vector((0, yc, zf0)), Vector((0, yc, zf1)), BT, Vector((1, 0, 0)), 'spine04', arm, folga=0.004 + 0.008, n_ang=160, dz=DZF, conv=40, liso=30, borda=0)
    RF = _ULTIMO_R.copy(); bpy.data.objects.remove(tmp)
    for k in range(3):
        zt = zf1 - 0.055 * k; zb = zt - 0.07
        i0 = int(round((zb - zf0) / DZF)); i1 = int(round((zt - zf0) / DZF))
        lam = casca('fralda%d' % k, Vector((0, yc, zf0 + DZF * i0)), Vector((0, yc, zf0 + DZF * i1)), None, Vector((1, 0, 0)), 'spine04', arm,
                    n_ang=160, dz=DZF, conv=0, liso=0, R_in=RF[i0:i1 + 1], extra=0.0085 * (k + 1))
        pecas.append(lam)
    # braço: espaldar (ombro), braçal e avambraço, dos dois lados
    for s in ('L', 'R'):
        sg = 1 if s == 'L' else -1
        ua0, ua1 = rh('upperarm01.' + s), rt('upperarm02.' + s) if ('upperarm02.' + s) in arm.data.bones else rt('upperarm01.' + s)
        la0, la1 = rh('lowerarm01.' + s), rt('lowerarm02.' + s) if ('lowerarm02.' + s) in arm.data.bones else rt('lowerarm01.' + s)
        BA = bvh_g(lambda i, s=s: peso(i, G_UA[s]) > 0.5); BF = bvh_g(lambda i, s=s: peso(i, G_LA[s]) > 0.5)
        up = Vector((0, 0, 1))
        bra = casca('bracal.' + s, ua0 + (ua1 - ua0) * 0.56, ua0 + (ua1 - ua0) * 0.92, BA, up, 'upperarm01.' + s, arm, folga=GAMB + 0.011, n_ang=96, conv=6, liso=6)
        ava = casca('avambraco.' + s, la0 + (la1 - la0) * 0.14, la0 + (la1 - la0) * 0.86, BF, up, 'lowerarm01.' + s, arm, folga=GAMB + 0.006, n_ang=96, conv=6, liso=6)
        # espaldar: cúpula por cima do ombro (só a metade de cima/fora), por fora da couraça e do braçal
        sh0 = rh('shoulder01.' + s) + Vector((sg * 0.03, 0, 0)); sh1 = ua0 + (ua1 - ua0) * 0.34
        def manter_esp(t, th):  # θ medido a partir de "cima" (u = +z); fica a parte de cima e de fora
            return math.cos(th) > -0.35
        _upd(); pp_ = arm.data.pose_position; arm.data.pose_position = 'REST'; _upd(); dg1 = bpy.context.evaluated_depsgraph_get()
        SV, SF = [], []
        for ob_ in [cou] + ([bpy.data.objects[cou['borda']]] if 'borda' in cou else []):
            e_ = ob_.evaluated_get(dg1); m_ = e_.to_mesh(); k0 = len(SV)
            SV += [ob_.matrix_world @ x.co for x in m_.vertices]; SF += [tuple(k0 + q for q in pl.vertices) for pl in m_.polygons]; e_.to_mesh_clear()
        arm.data.pose_position = pp_; _upd()
        okb = [peso(i_, G_UA[s] | {gi['clavicle.' + s]}) > 0.3 for i_ in range(len(BV))]
        k0 = len(SV); SV += BV; SF += [tuple(k0 + q for q in f) for f in BFACES if all(okb[q] for q in f)]
        BS = BVHTree.FromPolygons(SV, SF)          # espaldar mede por cima da couraça E do braço
        tmp_ = casca('_esp_med.' + s, sh0, sh1, BS, up, 'shoulder01.' + s, arm, folga=0.022, n_ang=96, conv=8, liso=8, borda=0)
        R0 = _ULTIMO_R.copy(); bpy.data.objects.remove(tmp_)
        tt = np.linspace(0, 1, R0.shape[0])[:, None]; R0 = R0 + 0.012 * tt ** 2          # a borda de baixo abre em sino (como o espaldar real)
        esp_ = casca('espaldar.' + s, sh0, sh1, None, up, 'shoulder01.' + s, arm, n_ang=96, manter=manter_esp, conv=0, liso=0, R_in=R0)
        pe = casca('_espaldar_proxy.' + s, sh0, sh1, None, up, 'shoulder01.' + s, arm, n_ang=96, conv=0, liso=0, borda=0, R_in=R0, extra=-0.004)   # mesma forma do espaldar, só 4 mm para dentro
        for m_ in list(pe.modifiers):
            if m_.type != 'ARMATURE': pe.modifiers.remove(m_)
        pe.hide_render = True; pe.visible_camera = pe.visible_shadow = pe.visible_diffuse = pe.visible_glossy = pe.visible_transmission = False
        vge = gb.vertex_groups.new(name='sob_espaldar.' + s); q_ = rh('upperarm01.' + s)
        vge.add([vv.index for vv in gb.data.vertices if ((gb.matrix_world @ vv.co) - q_).length < 0.16], 1.0, 'REPLACE')
        sw = gb.modifiers.new('dentro_esp.' + s, 'SHRINKWRAP'); sw.target = pe; sw.wrap_method = 'NEAREST_SURFACEPOINT'
        sw.wrap_mode = 'INSIDE'; sw.offset = 0.004; sw.vertex_group = vge.name
        bpy.context.view_layer.objects.active = gb
        while gb.modifiers.find(sw.name) > gb.modifiers.find('espessura'): bpy.ops.object.modifier_move_up(modifier=sw.name)
        pecas += [bra, ava, esp_]
    M_ACO = mat_aco()[0]
    for p in pecas[1:]: p.data.materials.append(M_ACO)
    bordas = [bpy.data.objects[p['borda']] for p in pecas if 'borda' in p]
    for b_ in bordas: b_.data.materials.append(M_ACO)
    if gravar_nome:
        png = os.path.join(_TEX_A, 'nome_peitoral.png')
        if not os.path.exists(png): _texto_png(png)
        cou.data.materials.append(mat_aco_gravado(png, -0.15, -0.01, rh('spine01').z + 0.02, rh('spine01').z + 0.065))
    else: cou.data.materials.append(M_ACO)
    _upd()
    return dict(gambeson=gb, couraca=cou, pecas=pecas, bordas=bordas, aco=M_ACO)

def _rest_coords_full(ob, arm):
    """Malha avaliada em REST com displace/solidify (sem subdivisão): vértices + faces em coordenadas do mundo."""
    pp = arm.data.pose_position; arm.data.pose_position = 'REST'
    mods = [(m, m.show_viewport) for m in ob.modifiers if m.type in ('SUBSURF',)]
    for m, _ in mods: m.show_viewport = False
    _upd(); e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh()
    V = [ob.matrix_world @ v.co for v in me.vertices]; F = [tuple(p.vertices) for p in me.polygons]; e.to_mesh_clear()
    for m, sv in mods: m.show_viewport = sv
    arm.data.pose_position = pp; _upd(); return V, F
