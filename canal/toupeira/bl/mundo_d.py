# Mundo D — terra em corte: face vertical de solo úmido (o "raio-X" do chão) com o bolsão onde a mão cava.
# A mão (em raio-X) fica deitada no bolsão, palma para a câmera, dedos para +X; as pontas das garras encostam na
# parede de escavação (degrau em x = XW). Torrõezinhos soltos descansam na rampa de baixo do bolsão.
# Executado por teste.py (SHOT=T3) depois de mundo_a.py e toupeira.py. Unidade: metro.
RD = random.Random(41)
DX = Vector((50.0, 0.0, 0.0))
for o in list(bpy.data.objects):                     # esconde o jardim e a toupeira inteira (esta cena é só o corte)
    if o.type in ('MESH', 'CURVES', 'EMPTY') and not o.name.startswith('cam'): hideo(o)
hideo(MOLE); SUN.hide_render = True
def strata_mat():
    m, nt, out = node_mat('solo_corte')
    tc = texco(nt); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc, sep.inputs[0])
    wob = noise(nt, 30.0, 6, 0.6)
    zz = math_(nt, 'ADD', sep.outputs[2], math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', wob.outputs['Fac'], 0.5), 0.012))
    col = ramp(nt, math_(nt, 'MULTIPLY', math_(nt, 'ADD', zz, 0.10), 6.0), [(0.0, (0.15, 0.10, 0.07)), (0.35, (0.21, 0.14, 0.10)), (0.55, (0.25, 0.17, 0.11)), (0.8, (0.29, 0.20, 0.13)), (1.0, (0.24, 0.17, 0.11))])
    n1 = noise(nt, 120, 8, 0.7); n2 = noise(nt, 900, 10, 0.75); n3 = noise(nt, 3000, 4, 0.6)
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 1800; vo.inputs['Randomness'].default_value = 1.0; nt.links.new(tc, vo.inputs['Vector'])
    c = mixc(nt, math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', n1.outputs['Fac'], 0.5), 0.7), col.outputs['Color'], (0.48, 0.38, 0.28))
    c = mixc(nt, math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', n2.outputs['Fac'], 0.45), 0.8), c, (0.10, 0.07, 0.05))
    c = mixc(nt, math_(nt, 'MULTIPLY', math_(nt, 'GREATER_THAN', n3.outputs['Fac'], 0.68), 0.35), c, (0.62, 0.54, 0.44))     # grãos claros (areia)
    b = P(nt, **{'Roughness': 0.85, 'Specular IOR Level': 0.35}); nt.links.new(c, b.inputs['Base Color'])
    h = math_(nt, 'ADD', math_(nt, 'MULTIPLY', n2.outputs['Fac'], 1.0), math_(nt, 'MULTIPLY', vo.outputs['Distance'], 0.6))
    bb = bump(nt, h, 0.9, 0.0006); nt.links.new(bb.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
strata_mat()
# mão em raio-X no bolsão (separada da toupeira, mesma mão)
HD = build_hand('mao_D')
set_xr(1.0); set_glow(bone=0.08, amber=0.9)
R_ = HD['root']; R_.scale = (1.45, 1.45, 1.45)
# local +Y (dedos) -> +X do mundo; local -Z (palma) -> -Y (câmera); dedos levemente para cima
fwd = Vector((1.0, 0.0, 0.12)).normalized(); zl = Vector((0, 1.0, 0)); zl = (zl - fwd * zl.dot(fwd)).normalized(); xl = fwd.cross(zl)
R_.rotation_euler = Matrix((xl, fwd, zl)).transposed().to_euler()
R_.location = DX + Vector((0.0, 0.030 * 0.55, 0.002))
bpy.context.view_layer.update()
_tipx = max((c.matrix_world @ v.co).x for c in HD['claws'] for v in c.data.vertices) - DX.x
# face em corte: campo de altura em y (para dentro da terra), bolsão aberto à esquerda da parede de escavação
XW = _tipx + 0.0012; PZ0, PZ1 = -0.019, 0.021; PD = 0.030          # parede de escavação logo à frente das garras
from mathutils import noise as _nz
def face_y(x, z):
    xw = XW + 0.004 * _nz.noise(Vector((0.3, z * 40, 1.0)))                          # parede de escavação irregular
    z0 = PZ0 + 0.005 * _nz.noise(Vector((x * 35, 0.7, 2.0))); z1 = PZ1 + 0.005 * _nz.noise(Vector((x * 30, 1.9, 3.0)))
    inx = 1.0 - sstep(xw - 0.0025, xw + 0.0010, x)
    inz = sstep(z0 - 0.007, z0 + 0.004, z) * (1.0 - sstep(z1 - 0.004, z1 + 0.007, z))
    d = PD * inx * inz
    rough = 0.0018 * _nz.noise(Vector((x * 90, z * 90, 2.0))) + 0.0007 * _nz.noise(Vector((x * 400, z * 400, 5.0)))
    return d + rough * (0.6 + 0.4 * inx * inz)
nx, nz = 320, 300; x0, x1, z0, z1 = -0.09, 0.07, -0.085, 0.075
V = []; F = []
for j in range(nz + 1):
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx; z = z0 + (z1 - z0) * j / nz; V.append(DX + Vector((x, face_y(x, z), z)))
for j in range(nz):
    for i in range(nx):
        a = j * (nx + 1) + i; F.append((a, a + 1, a + nx + 2, a + nx + 1))       # normal para -Y (para fora da terra)
WALL = mesh_obj('terra_corte', V, F, 'solo_corte')
WT0 = BVHTree.FromPolygons([v.co.copy() for v in WALL.data.vertices], [tuple(p.vertices) for p in WALL.data.polygons])
def claw_sd():
    bpy.context.view_layer.update(); m = 1.0
    for c in HD['claws']:
        Mc = c.matrix_world
        for v in c.data.vertices:
            p = Mc @ v.co; loc, nrm, _i, dd = WT0.find_nearest(p)
            m = min(m, (p - loc).dot(nrm))                                              # < 0: dentro da terra
    return m
best = 0.0
for _ in range(80):                                                                 # recua até sair da terra
    if claw_sd() > 0.0002: break
    R_.location.x -= 0.0005; best -= 0.0005
for _ in range(80):                                                                 # avança até encostar (0,3 mm)
    sd = claw_sd()
    if sd < 0.0004: break
    R_.location.x += min(0.0005, sd - 0.0002); best += min(0.0005, sd - 0.0002)
print('MAO D garra-parede: andou %.1f mm, folga final %.2f mm' % (best * 1000, claw_sd() * 1000))
# torrõezinhos na rampa de baixo do bolsão (descansam na terra: raycast de cima)
WT = BVHTree.FromPolygons([WALL.matrix_world @ v.co for v in WALL.data.vertices], [tuple(p.vertices) for p in WALL.data.polygons])
def crumb(name, p, r):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    for v in bm.verts: v.co = v.co * (0.7 + 0.6 * RD.random()); v.co.z *= 0.75
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(matget('solo_corte')); me.shade_smooth()
    o = bpy.data.objects.new(name, me); COL.objects.link(o); o.location = p; o.rotation_euler = (RD.random() * 6, RD.random() * 6, RD.random() * 6); return o
CRUMBS = []
for k in range(90):
    x = RD.uniform(-0.05, XW - 0.002); y = RD.uniform(0.004, PD * 0.95); r = RD.uniform(0.0006, 0.0022) * (0.6 + 0.8 * sstep(XW - 0.03, XW, x))
    hit = WT.ray_cast(DX + Vector((x, y, PZ0 + 0.02)), Vector((0, 0, -1)))
    if hit[0] is None or hit[1].z < 0.35: continue
    CRUMBS.append(crumb('migalha%02d' % k, hit[0] + Vector((0, 0, r * 0.55)), r))
print('MIGALHAS', len(CRUMBS))
# luz: chave quente da frente-esquerda, preenchimento frio, contorno na parede; luz própria dentro da mão
c0 = DX + Vector((0.0, PD * 0.5, 0.0))
light('AREA', 'd_key', tuple(c0 + Vector((-0.10, -0.22, 0.14))), 6, 0.20, (1.0, 0.95, 0.88), tuple(c0))
light('AREA', 'd_fill', tuple(c0 + Vector((0.12, -0.20, -0.06))), 4, 0.25, (0.85, 0.90, 1.0), tuple(c0))
light('AREA', 'd_rim', tuple(c0 + Vector((0.06, -0.04, 0.10))), 2.0, 0.08, (1.0, 0.92, 0.85), tuple(DX + Vector((XW, PD * 0.4, 0.0))))
W = R_.matrix_world
L_in = light('POINT', 'luz_dentro', tuple(W @ Vector((0, 0.005, 0.0012))), 0.06, 0, (1.0, 0.85, 0.7), (0, 0, 0)); L_in.data.shadow_soft_size = 0.002
WORLD_BG.inputs['Strength'].default_value = 0.25; sc.view_settings.exposure = -0.4      # terra úmida mais escura (cena mais escura do vídeo)
tgt = (W @ Vector((0.0, 0.010, 0.0))).lerp(DX + Vector((XW, PD * 0.5, 0.0)), 0.35)
look(tgt + Vector((-0.025, -0.300, 0.035)), tgt, 100, tgt, 11.0)
print('MUNDO D OK')
