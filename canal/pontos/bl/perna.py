# Pontos, mundo de fora: a perna (canela) com um corte comprido fechado por um ponto contínuo (chuleio) de fio branco.
# Unidades em cm. Eixo da perna em z (tornozelo z=0, joelho z~46, barra do short z~54). A câmera olha de -y.
# O fio é uma hélice em volta de um eixo logo abaixo da pele ao longo do corte: a parte de cima aparece, a de baixo fica dentro.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
from mathutils import Vector
BX = Vector((0.0, 0.0, 0.0))
ENTRY = Vector((0.0, 0.0, -999.0))
exec(open(os.path.join(HERE, '_base.py')).read())
V = Vector

# ================= FORMA DA PERNA =================
TH0 = -math.pi / 2 + 0.32            # direção do corte (lado da canela virado para a câmera)
Z1, Z2 = 15.0, 37.0                  # o corte vai de Z1 a Z2
def rbase(z):
    """Raio médio da perna em cm por altura: tornozelo fino, panturrilha cheia, joelho, coxa."""
    pts = [(-2, 3.4), (3, 3.3), (8, 3.6), (14, 4.4), (22, 5.4), (28, 5.6), (34, 5.2), (40, 4.8), (45, 4.9), (50, 5.6), (56, 6.6), (64, 7.4)]
    for (z0, r0), (z1, r1) in zip(pts, pts[1:]):
        if z <= z1: u = (z - z0) / (z1 - z0); u = u * u * (3 - 2 * u); return r0 + (r1 - r0) * u
    return pts[-1][1]
def radius(th, z):
    """Seção levemente elíptica: panturrilha mais cheia atrás (+y), canela mais reta na frente (-y)."""
    r = rbase(z); calf = 0.26 * math.exp(-((z - 28) / 8.0) ** 2)
    back = max(0.0, math.sin(th)); front = max(0.0, -math.sin(th))
    heads = 0.06 * math.exp(-((z - 30) / 6.0) ** 2) * (math.exp(-((th - math.pi / 2 - 0.55) / 0.45) ** 2) + 0.7 * math.exp(-((th - math.pi / 2 + 0.6) / 0.45) ** 2))
    knee = 0.09 * math.exp(-((z - 46) / 2.6) ** 2) * front ** 2 - 0.05 * math.exp(-((z - 46.5) / 3.0) ** 2) * back ** 2
    shin = 0.035 * front ** 8 * (1 - math.exp(-((z - 46) / 4) ** 2))
    return r * (1 + calf * back ** 1.5 + heads + knee + shin - 0.06 * front ** 4) * (1 + 0.04 * math.cos(2 * th))
def th_w(z): return TH0 + 0.035 * math.sin(z * 0.42) + 0.012 * (z - 26)          # linha do corte, levemente ondulada
def wfac(z):                                                                     # largura relativa do corte ao longo do comprimento
    if z <= Z1 or z >= Z2: return 0.0
    return math.sin(math.pi * (z - Z1) / (Z2 - Z1)) ** 0.55

# grade não uniforme: densa perto do corte
NT, NZ = 400, 760
s_ = np.linspace(-1, 1, NT, endpoint=False)
dth = math.pi * (0.16 * s_ + 0.84 * s_ ** 3)                                     # offset de ângulo em volta da linha do corte
zs = []
for z in np.linspace(-2, 64, 140):
    if not (Z1 - 3 < z < Z2 + 3): zs.append(z)
zs += list(np.linspace(Z1 - 3, Z2 + 3, NZ - len(zs)))
ZS = np.array(sorted(zs))
NZ = len(ZS)
TH = np.zeros((NZ, NT)); RR = np.zeros((NZ, NT))
for j, z in enumerate(ZS):
    tw = th_w(min(max(z, Z1 - 3), Z2 + 3))
    for i in range(NT):
        th = tw + dth[i]; TH[j, i] = th; RR[j, i] = radius(th, z)
U = (TH - np.array([th_w(min(max(z, Z1 - 3), Z2 + 3)) for z in ZS])[:, None]) * RR     # distância lateral ao corte (cm, sobre a pele)
WF = np.array([wfac(z) for z in ZS])[:, None] * np.ones((1, NT))
F = []
for j in range(NZ - 1):
    for i in range(NT):
        a = j * NT + i; b = j * NT + (i + 1) % NT; F.append((a, b, b + NT, a + NT))
BASEP = np.stack([RR * np.cos(TH), RR * np.sin(TH), np.broadcast_to(ZS[:, None], TH.shape)], -1)
NRM = np.stack([np.cos(TH), np.sin(TH), np.zeros_like(TH)], -1)                  # normal aproximada (para fora)

# ================= MATERIAL DA PELE DA PERNA =================
legm = bpy.data.materials['skin'].copy(); legm.name = 'legskin'; nt = legm.node_tree
nt.nodes['PADM'].inputs['From Min'].default_value = 900.0; nt.nodes['PADM'].inputs['From Max'].default_value = 901.0
for n in nt.nodes:
    if n.type == 'MAPPING' and tuple(n.inputs['Scale'].default_value) == (3.6, 3.6, 3.6): n.inputs['Scale'].default_value = (9.0, 9.0, 9.0)
bsdf = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
bsdf.inputs['Subsurface Scale'].default_value = 0.25
lnk0 = bsdf.inputs['Base Color'].links[0]; src0 = lnk0.from_socket; nt.links.remove(lnk0)
nt.links.new(mixc(nt, 0.35, src0, (0.78, 0.5, 0.36), 'MULTIPLY'), bsdf.inputs['Base Color'])
lnk = bsdf.inputs['Base Color'].links[0]; src = lnk.from_socket; nt.links.remove(lnk)
aw = nt.nodes.new('ShaderNodeAttribute'); aw.attribute_type = 'GEOMETRY'; aw.attribute_name = 'wnd'      # 1 dentro do corte
al = nt.nodes.new('ShaderNodeAttribute'); al.attribute_type = 'GEOMETRY'; al.attribute_name = 'lip'      # borda inchada e avermelhada
HEAL = value(nt, 'HEAL', 0.0)
cin = mixc(nt, HEAL, (0.36, 0.03, 0.04), (0.78, 0.42, 0.4))        # dentro do corte: vermelho-escuro -> rosa de cicatriz
cin = mixc(nt, math_(nt, 'MULTIPLY', HEAL, HEAL), cin, (0.8, 0.5, 0.45))
lipc = mixc(nt, HEAL, (0.8, 0.34, 0.32), (0.86, 0.6, 0.54))
col = mixc(nt, math_(nt, 'MULTIPLY', al.outputs['Fac'], 0.55), src, lipc)
col = mixc(nt, aw.outputs['Fac'], col, cin); nt.links.new(col, bsdf.inputs['Base Color'])
# dentro do corte: úmido (menos rugoso, mais verniz)
rl = bsdf.inputs['Roughness'].links[0]; rsrc = rl.from_socket; nt.links.remove(rl)
nt.links.new(math_(nt, 'SUBTRACT', rsrc, math_(nt, 'MULTIPLY', aw.outputs['Fac'], math_(nt, 'MULTIPLY', 0.3, math_(nt, 'SUBTRACT', 1.0, HEAL)))), bsdf.inputs['Roughness'])
nt.links.new(math_(nt, 'MULTIPLY_ADD', aw.outputs['Fac'], math_(nt, 'MULTIPLY', 0.5, math_(nt, 'SUBTRACT', 1.0, HEAL)), 0.18), bsdf.inputs['Coat Weight'])

LEG = mesh_obj('leg', BASEP.reshape(-1, 3), F, 'legskin')
for a in ('wnd', 'lip'): LEG.data.attributes.new(a, 'FLOAT', 'POINT')

def set_wound(gap, depth, heal_line=0.0, scar_w=0.0):
    """gap: meia-largura do corte aberto no meio (cm); depth: profundidade (cm). O corte afina nas pontas (wfac)."""
    w = np.maximum(gap * WF, 0.012 + scar_w * WF); d = depth * WF
    a = np.abs(U); inside = np.clip(1 - (a / w) ** 2, 0, 1)
    lip = np.exp(-((a - w) / (0.12 + 0.5 * gap)) ** 2) * (WF > 0.02) * min(1.0, gap / 0.06 + 0.25)
    disp = -d * inside + 0.06 * lip * min(1.0, gap * 4)
    P = BASEP + NRM * disp[..., None]
    LEG.data.vertices.foreach_set('co', P.reshape(-1))
    wnd = np.clip((1 - a / (w + 0.02)) * 1.5, 0, 1) * (WF > 0.01) * (1 - heal_line)
    LEG.data.attributes['wnd'].data.foreach_set('value', wnd.reshape(-1).astype(np.float32))
    LEG.data.attributes['lip'].data.foreach_set('value', (lip * (1 - heal_line)).reshape(-1).astype(np.float32))
    LEG.data.update()
set_wound(0.32, 0.45)

# pelos da canela: deitados apontando para baixo, ralos perto do corte
vg = LEG.vertex_groups.new(name='dens')
Ua = np.abs(U).reshape(-1); Zf = np.broadcast_to(ZS[:, None], U.shape).reshape(-1)
for k in range(len(Ua)):
    wgt = (0.0 if Ua[k] < 1.0 else min(1.0, (Ua[k] - 1.0) / 1.2)) * (1.0 if 2 < Zf[k] < 53 else 0.0)
    if wgt > 0: vg.add([k], wgt, 'REPLACE')
m, nt2, out = node_mat('hair'); hb = nt2.nodes.new('ShaderNodeBsdfHairPrincipled'); hb.parametrization = 'MELANIN'
hb.inputs['Melanin'].default_value = 0.62; hb.inputs['Melanin Redness'].default_value = 0.4; hb.inputs['Roughness'].default_value = 0.35; nt2.links.new(hb.outputs[0], out.inputs[0])
LEG.data.materials.append(bpy.data.materials['hair'])
LEG.modifiers.new('hair', 'PARTICLE_SYSTEM'); ps = LEG.particle_systems[0]; pst = ps.settings
pst.type = 'HAIR'; pst.count = 30000; pst.hair_length = 0.7; pst.use_advanced_hair = True; pst.normal_factor = 0.25; pst.object_align_factor = (0.0, 0.0, -0.85)
pst.factor_random = 0.35; pst.material = 2
pst.root_radius = 1.0; pst.tip_radius = 0.1; pst.radius_scale = 0.0028; pst.hair_step = 5
pst.child_type = 'INTERPOLATED'; pst.rendered_child_count = 4; pst.child_parting_factor = 0.0; pst.child_length = 0.8; pst.clump_factor = 0.0; pst.roughness_1 = 0.08; ps.vertex_group_density = 'dens'; ps.seed = 5
pst.use_hair_bspline = True

# short claro, cobrindo da coxa até a barra
SHORT_Z = 53.5
m, nt3, out = node_mat('cloth'); co3 = texco(nt3)
wv3 = nt3.nodes.new('ShaderNodeTexWave'); wv3.inputs['Scale'].default_value = 60; wv3.bands_direction = 'Z'; nt3.links.new(co3, wv3.inputs['Vector'])
b3 = P(nt3, **{'Base Color': (*L3((0.36, 0.37, 0.4)), 1), 'Roughness': 0.9, 'Sheen Weight': 0.15, 'Sheen Roughness': 0.6})
nt3.links.new(bump(nt3, wv3.outputs['Fac'], 0.15, 0.02).outputs['Normal'], b3.inputs['Normal']); nt3.links.new(noise(nt3, 3, 4).outputs['Fac'], b3.inputs['Roughness'])
nt3.links.new(b3.outputs[0], out.inputs[0])
VS = []; FS = []; nth = 96; zr = np.linspace(SHORT_Z, 70, 30)
for j, z in enumerate(zr):
    for i in range(nth):
        th = 2 * math.pi * i / nth; r = radius(th, z) * 1.22 + 0.9 + 0.35 * math.sin(th * 5 + z * 0.3) * (1 - (z - SHORT_Z) / 20)
        VS.append((r * math.cos(th), r * math.sin(th), z))
for j in range(len(zr) - 1):
    for i in range(nth): a = j * nth + i; b = j * nth + (i + 1) % nth; FS.append((a, a + nth, b + nth, b))
SHORT = mesh_obj('short', VS, FS, 'cloth'); SHORT.modifiers.new('sol', 'SOLIDIFY').thickness = 0.35

# ================= O FIO (hélice em volta do eixo abaixo do corte) =================
m, nt4, out = node_mat('thread_w')
b4 = P(nt4, **{'Base Color': (*L3((0.93, 0.93, 0.92)), 1), 'Roughness': 0.32, 'Coat Weight': 0.4, 'Coat Roughness': 0.15, 'Subsurface Weight': 0.3, 'Subsurface Radius': (1, 1, 1), 'Subsurface Scale': 0.02})
nt4.links.new(bump(nt4, noise(nt4, 30, 4).outputs['Fac'], 0.1, 0.01).outputs['Normal'], b4.inputs['Normal'])
au = nt4.nodes.new('ShaderNodeAttribute'); au.attribute_type = 'GEOMETRY'; au.attribute_name = 'u'
ag = nt4.nodes.new('ShaderNodeAttribute'); ag.attribute_type = 'OBJECT'; ag.attribute_name = 'grow'
ag0 = nt4.nodes.new('ShaderNodeAttribute'); ag0.attribute_type = 'OBJECT'; ag0.attribute_name = 'grow0'
msk = math_(nt4, 'MULTIPLY', math_(nt4, 'LESS_THAN', au.outputs['Fac'], ag.outputs['Fac']), math_(nt4, 'GREATER_THAN', au.outputs['Fac'], ag0.outputs['Fac']))
tr4 = nt4.nodes.new('ShaderNodeBsdfTransparent'); mx4 = nt4.nodes.new('ShaderNodeMixShader'); nt4.links.new(msk, mx4.inputs[0])
nt4.links.new(tr4.outputs[0], mx4.inputs[1]); nt4.links.new(b4.outputs[0], mx4.inputs[2]); nt4.links.new(mx4.outputs[0], out.inputs[0])
m, nt5, out = node_mat('needle')
b5 = P(nt5, **{'Base Color': (*L3((0.62, 0.63, 0.66)), 1), 'Metallic': 1.0, 'Roughness': 0.08, 'Anisotropic': 0.5}); nt5.links.new(b5.outputs[0], out.inputs[0])

NST = 10                                    # voltas do chuleio
ZT, ZB = Z2 - 1.6, Z1 + 1.6                 # primeira e última volta
HALF = 0.55                                 # meia-distância entre a entrada e a saída do fio na pele (cm)
def frame_at(z):
    """Ponto da pele na linha do corte, normal (para fora), lateral (em volta) e direção do corte (para baixo)."""
    th = th_w(z); r = radius(th, z)
    p = V((r * math.cos(th), r * math.sin(th), z)); n = V((math.cos(th), math.sin(th), 0))
    lat = V((-math.sin(th), math.cos(th), 0)); return p, n, lat
def helix_pts(dax, n_per=48, phi0=-0.6):
    """Hélice do fio: dax = profundidade do eixo (maior = mais apertado). Começa acima da pele no topo e desce volta por volta."""
    Rh = math.sqrt(HALF ** 2 + dax ** 2); pts = []
    tot = NST * 2 * math.pi
    for k in range(int(NST * n_per) + 1):
        ph = phi0 + tot * k / (NST * n_per)
        z = ZT - (ZT - ZB) * (ph - phi0) / tot
        p, n, lat = frame_at(z)
        c = p - n * dax
        q = c + n * (Rh * math.cos(ph)) + lat * (Rh * math.sin(ph)) + V((0, 0, -0.35 * math.sin(ph)))
        pts.append(q)
    return pts, Rh
def tube_u_geo(path, r, nseg=10):
    """Tubo ao longo do caminho com atributo 'u' (0 no início, 1 no fim) por vértice."""
    Vt = []; Ft = []; Ut = []; L = [0.0]
    for a, b in zip(path, path[1:]): L.append(L[-1] + (b - a).length)
    tot = L[-1] or 1.0; prev = None
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        if prev is None: prev = t.orthogonal().normalized()
        nn = (prev - t * prev.dot(t)).normalized(); bb = t.cross(nn); prev = nn
        for k in range(nseg):
            a = 2 * math.pi * k / nseg; Vt.append(p + (nn * math.cos(a) + bb * math.sin(a)) * r); Ut.append(L[i] / tot)
    for i in range(len(path) - 1):
        for k in range(nseg): a = i * nseg + k; b = i * nseg + (k + 1) % nseg; Ft.append((a, b, b + nseg, a + nseg))
    return Vt, Ft, Ut
def set_tube_u(ob, path, r, nseg=10):
    Vt, Ft, Ut = tube_u_geo(path, r, nseg); me = ob.data; me.clear_geometry()
    me.from_pydata([tuple(v) for v in Vt], [], Ft); me.shade_smooth()
    at = me.attributes.new('u', 'FLOAT', 'POINT'); at.data.foreach_set('value', Ut); me.update()
THREAD = mesh_obj('thread', [(0, 0, 0)], [], 'thread_w'); THREAD['grow'] = 1.01; THREAD['grow0'] = -0.01
NEEDLE = mesh_obj('needle', [(0, 0, 0)], [], 'needle')
KNOT = mesh_obj('knot', [(0, 0, 0)], [], 'thread_w'); KNOT['grow'] = 2.0; KNOT['grow0'] = -1.0
TAILT = mesh_obj('tailt', [(0, 0, 0)], [], 'thread_w'); TAILT['grow'] = 2.0; TAILT['grow0'] = -1.0
TAILB = mesh_obj('tailb', [(0, 0, 0)], [], 'thread_w'); TAILB['grow'] = 2.0; TAILB['grow0'] = -1.0
R_TH = 0.055
# tesoura (duas lâminas) e pinça, em aço, sem logo
def blade(name, sd):
    Vb = []; Fb = []; n = 30
    for i in range(n + 1):
        u = i / n; x = 0.35 - 1.5 * u; w = 0.05 + 0.2 * u ** 0.7
        for (dy, dz) in ((-0.008, -w * (0.2 if sd > 0 else 1)), (0.008, -w * (0.2 if sd > 0 else 1)), (0.008, w * (1 if sd > 0 else 0.2)), (-0.008, w * (1 if sd > 0 else 0.2))):
            Vb.append((x, dy, dz))
    for i in range(n):
        for k in range(4): a0 = i * 4 + k; a1 = i * 4 + (k + 1) % 4; Fb.append((a0, a1, a1 + 4, a0 + 4))
    Fb.append((0, 1, 2, 3)); Fb.append((n * 4 + 3, n * 4 + 2, n * 4 + 1, n * 4))
    return mesh_obj(name, Vb, Fb, 'steel', smooth=False)
SCI = bpy.data.objects.new('scissors', None); COL.objects.link(SCI); BLADES = []
for sd in (-1, 1):
    bl_ = blade('blade%d' % sd, sd); bl_.parent = SCI; BLADES.append(bl_); bl_.modifiers.new('bev', 'BEVEL').width = 0.006
SCI.scale = (2.2, 2.2, 2.2)
TWZ = bpy.data.objects.new('tweezers', None); COL.objects.link(TWZ); TWA = []
for sd in (-1, 1):
    a_ = tweezer_arm('tw%d' % sd, sd); a_.parent = TWZ; a_.modifiers.new('bev', 'BEVEL').width = 0.015; TWA.append(a_)
TWZ.scale = (1.0, 1.0, 1.0)
PULLSEG = mesh_obj('pullseg', [(0, 0, 0)], [], 'thread_w'); PULLSEG['grow'] = 2.0; PULLSEG['grow0'] = -1.0
# porta-agulha: duas hastes de aço fechadas, segurando a agulha (cenas 1 e 2)
HOLD = bpy.data.objects.new('holder', None); COL.objects.link(HOLD)
for sd in (-1, 1):
    a_ = tweezer_arm('ho%d' % sd, sd); a_.parent = HOLD; a_.modifiers.new('bev', 'BEVEL').width = 0.015; a_.scale = (1.4, 0.45, 2.2)

# ================= MUNDO: CÉU AZUL, SOL QUENTE =================
wo = bpy.data.worlds.new('w'); sc.world = wo; wo.use_nodes = True; wn = wo.node_tree; wn.nodes.clear()
wout = wn.nodes.new('ShaderNodeOutputWorld'); bgn = wn.nodes.new('ShaderNodeBackground')
tcw = wn.nodes.new('ShaderNodeTexCoord'); sepw = wn.nodes.new('ShaderNodeSeparateXYZ'); wn.links.new(tcw.outputs['Generated'], sepw.inputs[0])
grw = wn.nodes.new('ShaderNodeValToRGB'); e = grw.color_ramp.elements
e[0].position = 0.0; e[0].color = (*L3((0.72, 0.86, 0.98)), 1); e[1].position = 1.0; e[1].color = (*L3((0.2, 0.5, 0.9)), 1)
mrw = wn.nodes.new('ShaderNodeMapRange'); mrw.inputs['From Min'].default_value = -0.35; mrw.inputs['From Max'].default_value = 0.55
wn.links.new(sepw.outputs['Z'], mrw.inputs['Value']); wn.links.new(mrw.outputs['Result'], grw.inputs[0]); wn.links.new(grw.outputs['Color'], bgn.inputs['Color']); bgn.inputs['Strength'].default_value = 1.0
wn.links.new(bgn.outputs[0], wout.inputs[0]); WORLD_BG = bgn
def light(kind, name, loc, energy, size, color, target):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == 'AREA': ld.size = size
    ob = bpy.data.objects.new(name, ld); COL.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return ob
SUN = light('SUN', 'sun', (60, -40, 90), 6.0, 0, (1.0, 0.92, 0.8), (0, 0, 25)); SUN.data.angle = math.radians(2.0)
FILL = light('AREA', 'fill', (-60, -70, 20), 6000, 60, (0.9, 0.95, 1.0), (0, 0, 25))
RIM = light('AREA', 'rim', (-30, 70, 40), 14000, 40, (0.85, 0.92, 1.0), (0, 0, 25))
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COL.objects.link(CAM); sc.camera = CAM
CAM.data.sensor_fit = 'VERTICAL'; CAM.data.sensor_height = 24; CAM.data.clip_start = 0.05; CAM.data.clip_end = 2000; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 5.6
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('SPP', 16)); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 12
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
RES = os.environ.get('RES', '540x960').split('x'); sc.render.resolution_x, sc.render.resolution_y = int(RES[0]), int(RES[1]); sc.render.resolution_percentage = 100
sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', 4))
print('PERNA OK', len(BASEP.reshape(-1, 3)))
