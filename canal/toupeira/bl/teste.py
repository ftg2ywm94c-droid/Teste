# Quadros de teste da toupeira. Uso: SHOT=T1|T2|T3 SPP=32 RES=540x960 blender -b -P teste.py -- <saida_dir>
#   T1 = gancho (toupeira saindo do montinho, mãos de fora)          — cena 1
#   T2 = mão em raio-X: ossos marfim + osso falciforme âmbar aceso    — cena 1/2/3 (frame-herói, thumb-1)
#   T3 = mão em raio-X escorada na parede de terra em corte           — cena 7/8 (cena mais escura, thumb-2/3)
import bpy, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'base.py')).read())
SHOT = os.environ.get('SHOT', 'T1')
exec(open(os.path.join(HERE, 'mundo_a.py')).read())
exec(open(os.path.join(HERE, 'toupeira.py')).read())
OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/tp'
os.makedirs(OUT, exist_ok=True)
# toupeira saindo do montinho: frente erguida 22°, de frente para a câmera-esquerda; traseiro dentro da terra
MOLE.rotation_euler = (0, math.radians(-10), math.radians(214))
MOLE.location = (0.0, 0.02, MH + 0.004)
def aim_hand(h, palm_to, fing, mirror):
    # orienta a mão no mundo: palma (local -Z) virada para palm_to, dedos (local +Y) para fing
    bpy.context.view_layer.update(); r = h['root']; s_ = abs(r.scale.y)
    zl = (-Vector(palm_to)).normalized(); y = Vector(fing); y = (y - zl * y.dot(zl)).normalized(); x = y.cross(zl)
    Rm = Matrix((x, y, zl)).transposed().to_4x4(); Rm.translation = r.matrix_world.translation
    r.matrix_world = Rm @ Matrix.Diagonal((-s_ if mirror else s_, s_, s_, 1.0))
bpy.context.view_layer.update()
_MW = MOLE.matrix_world.to_3x3(); _f = (_MW @ Vector((1, 0, 0))).normalized(); _l = (_MW @ Vector((0, 1, 0))).normalized()
def hand_gap():
    bpy.context.view_layer.update(); worst = 1.0
    for h in HANDS.values():
        sk = h['skin']; mw = sk.matrix_world
        for v in list(sk.data.vertices)[::7]:
            p = mw @ v.co; worst = min(worst, p.z - max(mound_h(p.x, p.y), ground_h(p.x, p.y)))
    return worst
for _ in range(3):
    g = hand_gap(); MOLE.location.z -= g - 0.0004                                  # palma da mão encostada na terra (0,4 mm)
print('MAO-TERRA folga mm', round(hand_gap() * 1000, 2))
bpy.context.view_layer.update()
hr = HANDS['L']; HR_W = hr['root'].matrix_world                                 # mão do lado da câmera
palm = HR_W @ Vector((0.0, 0.006, 0.0))
head = MOLE.matrix_world @ Vector((0.060, 0, 0.004))
if SHOT == 'T1':
    mid = palm.lerp(head, 0.55) + Vector((0, 0, 0.004))
    pn = (HR_W.to_3x3() @ Vector((0, 0, -1))).normalized()                      # palma da mão de perto
    vd = (pn * 0.55 + _l * 0.45); vd.z = 0.22; vd.normalize()
    look(mid + vd * 0.23, mid + Vector((0, 0, -0.008)), 50, mid, 6.3)
    sd_ = vd.cross(Vector((0, 0, 1))).normalized()
    light('AREA', 'key', tuple(mid + vd * 0.30 + sd_ * 0.18 + Vector((0, 0, 0.28))), 16, 0.4, (1.0, 0.97, 0.92), tuple(mid))
    light('AREA', 'fill', tuple(mid + vd * 0.30 - sd_ * 0.25 + Vector((0, 0, 0.05))), 6, 0.5, (0.92, 0.95, 1.0), tuple(mid))
    light('AREA', 'rim', tuple(mid - vd * 0.25 + Vector((0, 0, 0.18))), 10, 0.25, (0.95, 0.97, 1.0), tuple(mid))
elif SHOT == 'T2':
    set_xr(1.0); set_glow(bone=0.08, amber=0.9)
    tgt = HR_W @ Vector((-0.002, 0.011, 0.0))
    pn = (HR_W.to_3x3() @ Vector((0, 0, -1))).normalized()
    nrm = (pn * 0.7 + _l * 0.3); nrm.z = max(nrm.z, 0.25); nrm.normalize()          # mesma direção do T1, sem descer para dentro do montinho
    look(tgt + nrm * 0.24, tgt, 100, tgt, 11.0)
    light('AREA', 'key', tuple(tgt + nrm * 0.12 + Vector((-0.05, 0, 0.12))), 4.0, 0.12, (1.0, 0.97, 0.92), tuple(tgt))
    light('AREA', 'rim', tuple(tgt - nrm * 0.06 + Vector((0.05, 0.03, 0.06))), 2.5, 0.08, (1.0, 0.92, 0.85), tuple(tgt))
    L_in = light('POINT', 'luz_dentro', tuple(HR_W @ Vector((0, 0.005, 0.0012))), 0.06, 0, (1.0, 0.85, 0.7), (0, 0, 0)); L_in.data.shadow_soft_size = 0.002
elif SHOT == 'T3':
    exec(open(os.path.join(HERE, 'mundo_d.py')).read())
# ---- teste de contato (ferramenta oficial)
exec(open(os.path.join(HERE, '..', '..', '..', 'tools', 'check_contact.py')).read())
CK = ContactCheck(fps=30, tol_mm=0.3, unit_mm=1000.0)
if SHOT in ('T1', 'T2'):
    for s, h in HANDS.items():
        CK.pair('mao_%s pele x terra' % s, h['skin'], [MOUNDO], mode='normal')
        for c in h['claws']: CK.pair('%s x terra' % c.name, c, [MOUNDO], mode='normal')
    CK.camera(CAM, [MOUNDO, MOLE, GROUND] + [h['skin'] for h in HANDS.values()])
else:
    CK.pair('mao pele x terra', HD['skin'], [WALL], mode='normal')
    for c in HD['claws']: CK.pair('%s x terra' % c.name, c, [WALL], mode='normal')
    CK.camera(CAM, [WALL, HD['skin']])
sc.frame_set(1); bpy.context.view_layer.update(); CK.frame(1)
CK.report(os.path.join(OUT, 'contato_%s.md' % SHOT), title='Teste de contato — toupeira %s' % SHOT)
# ossos dentro da pele (mão R / mão D)
def bones_inside(h):
    dg = bpy.context.evaluated_depsgraph_get(); sk = h['skin']; e = sk.evaluated_get(dg); m = e.to_mesh(); M = sk.matrix_world
    tree = BVHTree.FromPolygons([M @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear()
    out = 0; tot = 0; worst = 0.0
    for b in h['bones'] + [h['falc']]:
        Mb = b.matrix_world
        for v in list(b.data.vertices)[::3]:
            p = Mb @ v.co; loc, nrm, _, d = tree.find_nearest(p); tot += 1
            if not _inside_ray(tree, p): out += 1; worst = max(worst, d)          # paridade (vale para a mão espelhada)
    return out, tot, worst
if SHOT in ('T1', 'T2'):
    _MT = BVHTree.FromPolygons([MOUNDO.matrix_world @ v.co for v in MOUNDO.data.vertices], [tuple(p.vertices) for p in MOUNDO.data.polygons])
    for cl in CLODS:                                                                  # assenta quem ficou no ar (borda do montinho)
        Mc = cl.matrix_world; low = min((Mc @ v.co for v in cl.data.vertices), key=lambda q: q.z)
        h = _MT.ray_cast(low + Vector((0, 0, 0.05)), Vector((0, 0, -1)))
        if h[0] is not None and low.z - h[0].z > 0.0002: cl.location.z -= low.z - h[0].z + 0.0002
    bpy.context.view_layer.update()
    flo = 0; worst_f = 0.0
    for cl in CLODS:
        Mc = cl.matrix_world; low = min((Mc @ v.co for v in cl.data.vertices), key=lambda q: q.z)
        h = _MT.ray_cast(low + Vector((0, 0, 0.05)), Vector((0, 0, -1)))
        if h[0] is not None and low.z - h[0].z > 0.0003: flo += 1; worst_f = max(worst_f, low.z - h[0].z)
    with open(os.path.join(OUT, 'contato_%s.md' % SHOT), 'a') as f:
        f.write('\n- Torrões flutuando (> 0,3 mm acima da terra): %d de %d (pior %.2f mm).\n' % (flo, len(CLODS), worst_f * 1000))
    print('TORROES FLUTUANDO', flo, len(CLODS), round(worst_f * 1000, 2))
o_, t_, w_ = bones_inside(HD if SHOT == 'T3' else HANDS['L'])
with open(os.path.join(OUT, 'contato_%s.md' % SHOT), 'a') as f:
    f.write('\n- Ossos dentro da pele da mão: %d de %d pontos fora (pior %.2f mm).\n' % (o_, t_, w_ * 1000))
print('OSSOS FORA', o_, t_, round(w_ * 1000, 2))
if os.environ.get('NORENDER'): raise SystemExit
sc.render.filepath = os.path.join(OUT, '%s.png' % SHOT)
bpy.ops.render.render(write_still=True)
print('TESTE OK', SHOT)
