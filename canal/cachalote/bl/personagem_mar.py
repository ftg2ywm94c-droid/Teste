# Cachalote — quadros de teste do personagem fixo na situação (nadando no mar, antes da boca fechar).
# Personagem fixo assets/personagem-raio-x.blend (MPFB 2, aprovado): só pose, expressão e roupa de banho (calção feito da própria malha do corpo).
#   blender -b -P personagem_mar.py -- <saida_dir> <nado|rosto|mao_aberta|mao_fechada> [spp] [res_scale]
import bpy, bmesh, sys, os, math, json
import numpy as np
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
OUT, SHOT = argv[0], argv[1]; SPP = int(argv[2]) if len(argv) > 2 else 32; RS = float(argv[3]) if len(argv) > 3 else 0.5
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath='/home/user/Teste/assets/personagem-raio-x.blend')
sys.path.insert(0, '/home/user/Teste/.claude/skills/zack-history-short/scripts'); import doc_pose as D
sc = bpy.context.scene; arm = bpy.data.objects['Raio_rig']; body = bpy.data.objects['Raio_body']; P = arm.pose.bones
def upd(): bpy.context.view_layer.update()
def W(b, tail=False): upd(); pb = P[b]; return arm.matrix_world @ (pb.tail if tail else pb.head)

# ---------------- roupa de banho: tira camiseta/calça e sapato; calção de banho feito da própria malha do corpo
# (cópia da região do quadril, empurrada 5 mm para fora, com o mesmo rig e os mesmos pesos — variação de roupa sem mudar o rig)
import bmesh
for n in ('Human.male_casualsuit06', 'Human.shoes05'): bpy.data.objects[n].hide_render = True; bpy.data.objects[n].hide_viewport = True
for m in body.modifiers:
    if m.name.startswith('Delete.'): m.show_render = m.show_viewport = False
def rest_head(b): return arm.matrix_world @ arm.data.bones[b].head_local
Z_HIP = (rest_head('upperleg01.L').z + rest_head('upperleg01.R').z) / 2; Z_BELT = rest_head('spine04').z + 0.025; Z_CUT = Z_HIP - 0.19   # cintura: no MPFB a spine01 é a do peito
gi = {g.name: g.index for g in body.vertex_groups}; braco = {gi[n] for n in gi if any(k in n for k in ('arm', 'wrist', 'finger', 'metacarpal', 'hand'))}
# coordenadas de repouso de verdade (com as shape keys de proporção do MPFB), lidas da malha avaliada com o rig em REST
_pp = arm.data.pose_position; arm.data.pose_position = 'REST'
_mods = [(m, m.show_viewport) for m in body.modifiers if m.type in ('MASK', 'SUBSURF', 'NODES')]
for m, _ in _mods: m.show_viewport = False
upd(); _e = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); _me = _e.to_mesh()
assert len(_me.vertices) == len(body.data.vertices)
REST = [body.matrix_world @ v.co for v in _me.vertices]; _e.to_mesh_clear()
for m, sv in _mods: m.show_viewport = sv
arm.data.pose_position = _pp; upd()
def regiao(v, enc=0.0):
    co = REST[v.index]
    if not (Z_CUT + enc < co.z < Z_BELT - enc): return False
    w = {g.group: g.weight for g in v.groups}
    if w.get(gi['body'], 0) < 0.5 or sum(w.get(k, 0) for k in braco) > 0.05: return False
    return True
cal = body.copy(); cal.data = body.data.copy(); cal.name = 'calcao'; sc.collection.objects.link(cal)
bm = bmesh.new(); bm.from_mesh(cal.data); bm.verts.ensure_lookup_table()
keep = {v.index for v in cal.data.vertices if regiao(v)}
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context='VERTS'); bm.to_mesh(cal.data); bm.free()
for m in list(cal.modifiers):
    if m.type not in ('ARMATURE', 'SUBSURF'): cal.modifiers.remove(m)
dsp = cal.modifiers.new('folga', 'DISPLACE'); dsp.strength = 0.005; dsp.mid_level = 0.0
while cal.modifiers.find('folga') > cal.modifiers.find('Subdivision'): bpy.context.view_layer.objects.active = cal; bpy.ops.object.modifier_move_up(modifier='folga')
mc = bpy.data.materials.new('calcao'); ntc = mc.node_tree; Nc = ntc.nodes; bc = Nc['Principled BSDF']
bc.inputs['Base Color'].default_value = (0.03, 0.09, 0.22, 1); bc.inputs['Roughness'].default_value = 0.55; bc.inputs['Coat Weight'].default_value = 0.4; bc.inputs['Coat Roughness'].default_value = 0.1
tw = Nc.new('ShaderNodeTexNoise'); tw.inputs['Scale'].default_value = 900; bp_ = Nc.new('ShaderNodeBump'); bp_.inputs['Strength'].default_value = 0.15
ntc.links.new(tw.outputs['Fac'], bp_.inputs['Height']); ntc.links.new(bp_.outputs['Normal'], bc.inputs['Normal'])
cal.data.materials.clear(); cal.data.materials.append(mc)
# o corpo some por baixo do calção (como as roupas do MPFB fazem), um pouco para dentro da borda: nada atravessa o tecido
dg_ = body.vertex_groups.new(name='Delete.calcao')
for v in body.data.vertices:
    if regiao(v, enc=0.012): dg_.add([v.index], 1.0, 'REPLACE')
mk = body.modifiers.new('Delete.calcao', 'MASK'); mk.vertex_group = 'Delete.calcao'; mk.invert_vertex_group = True
# pele molhada: verniz fino por cima (gotas/filme d'água)
skin = body.material_slots[0].material; bs = [n for n in skin.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
bs.inputs['Coat Weight'].default_value = 0.55; bs.inputs['Coat Roughness'].default_value = 0.06; bs.inputs['Coat IOR'].default_value = 1.33

# ---------------- rosto: susto (sobrancelhas sobem, olhos arregalados, boca abrindo)
FACE = {'browInnerUp': 1.3, 'browOuterUpLeft': 0.9, 'browOuterUpRight': 0.9, 'eyeWideLeft': 1.2, 'eyeWideRight': 1.2, 'jawOpen': 0.55,
        'mouthStretchLeft': 0.45, 'mouthStretchRight': 0.45, 'mouthLowerDownLeft': 0.5, 'mouthLowerDownRight': 0.5, 'mouthUpperUpLeft': 0.25, 'mouthUpperUpRight': 0.25}
for ob in [o for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys]:
    for kb in ob.data.shape_keys.key_blocks:
        if kb.name.startswith('!ex-'): kb.value = FACE.get(kb.name[4:], 0.0)
nd = skin.node_tree.nodes
if 'wrinkle_fore' in nd: nd['wrinkle_fore'].outputs[0].default_value = 0.9

# ---------------- pose: boiando na vertical (pernadas), braços abertos com as palmas na superfície
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
def nrm(*v): return Vector(v).normalized()
D.rot_world(arm, P['spine02'], Vector((1, 0, 0)), -4); D.rot_world(arm, P['neck01'], Vector((1, 0, 0)), -8)     # peito um pouco para trás, queixo para cima
D.rot_world(arm, P['head'], Vector((1, 0, 0)), -6); D.rot_world(arm, P['head'], Vector((0, 0, 1)), 10)          # olha para a câmera/para o lado da boca
for s, sg in (('L', 1), ('R', -1)):
    D.aim(arm, P['upperarm01.' + s], nrm(0.86 * sg, -0.30, -0.40)); D.aim(arm, P['upperarm02.' + s], nrm(0.86 * sg, -0.30, -0.40))
    D.aim(arm, P['lowerarm01.' + s], nrm(0.55 * sg, -0.80, 0.0))
for s, sg, a in (('L', 1, (0.10, -0.40, -0.91)), ('R', -1, (0.10, 0.18, -0.98))):                        # pernadas alternadas
    D.aim(arm, P['upperleg01.' + s], nrm(a[0] * sg, a[1], a[2])); D.aim(arm, P['upperleg02.' + s], nrm(a[0] * sg, a[1], a[2]))
D.aim(arm, P['lowerleg01.L'], nrm(0.04, 0.30, -0.95)); D.aim(arm, P['lowerleg01.R'], nrm(-0.04, 0.55, -0.83))
upd()
def palm_n(s):                                                                # normal do lado da palma
    a_, b_, c_ = W('finger2-1.' + s), W('finger5-1.' + s), W('wrist.' + s); n = (b_ - c_).cross(a_ - c_).normalized()
    return n if s == 'R' else -n
for s in ('L', 'R'):                                                          # palma virada para baixo (apoia na água)
    la = P['lowerarm02.' + s]; la.rotation_mode = 'XYZ'
    best = min(range(-180, 180, 5), key=lambda a: (setattr(la, 'rotation_euler', (0, math.radians(a), 0)), upd(), -palm_n(s).dot(Vector((0, 0, -1))))[2])
    la.rotation_euler = (0, math.radians(best), 0)
FECHADA = SHOT == 'mao_fechada'
OPEN = {'1': (0, 8, 6), '2': (4, 6, 4), '3': (4, 6, 4), '4': (5, 7, 5), '5': (6, 8, 6)}
FIST = {'1': (18, 30, 28), '2': (62, 80, 42), '3': (66, 82, 44), '4': (68, 84, 46), '5': (70, 86, 48)}
for s in ('L', 'R'):
    curls = FIST if (FECHADA and s == 'R') else OPEN
    for f, angs in curls.items():
        for j, a in zip((1, 2, 3), angs):
            pb = P.get('finger%s-%d.%s' % (f, j, s))
            if pb: pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(a), 0, math.radians((0 if FECHADA and s == 'R' else 4) * (int(f) - 3) * (1 if j == 1 else 0)))
upd(); bpy.ops.object.mode_set(mode='OBJECT')

# ---------------- mar: Ocean + espessura (volume fechado) + absorção verde-azulada; reflexo planar no topo (rugosidade 0,02)
NIVEL = (W('upperarm01.L').z + W('upperarm01.R').z) / 2 - 0.05               # água logo abaixo dos ombros (só cabeça e ombros para fora)
bpy.ops.object.mode_set(mode='POSE')
for s, sg in (('L', 1), ('R', -1)):                                           # antebraço sobe até a palma ficar 2 cm dentro d'água
    lo, hi = -0.6, 0.9
    for _ in range(22):
        el = (lo + hi) / 2; D.aim(arm, P['lowerarm01.' + s], nrm(0.55 * sg, -0.80, el)); upd()
        pz = (W('wrist.' + s) + W('finger3-1.' + s)).z / 2
        if pz < NIVEL - 0.02: lo = el
        else: hi = el
bpy.ops.object.mode_set(mode='OBJECT')
palm_z = sum((W('wrist.' + s) + W('finger3-1.' + s)).z / 2 for s in ('L', 'R')) / 2                                                        # palmas 1,2 cm abaixo da superfície (apoiadas, não flutuando)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, NIVEL)); sea = bpy.context.object; sea.name = 'mar'
oc = sea.modifiers.new('ondas', 'OCEAN'); oc.geometry_mode = 'GENERATE'; oc.size = 1.0; oc.spatial_size = 40; oc.resolution = 16
oc.wave_scale = 0.16; oc.choppiness = 0.8; oc.wind_velocity = 5.5; oc.random_seed = 4; oc.use_normals = True
oc.use_foam = True; oc.foam_layer_name = 'espuma_oc'; oc.foam_coverage = 0.25; oc.wave_alignment = 0.3   # marola de mar aberto com cristas
so = sea.modifiers.new('fundo', 'SOLIDIFY'); so.thickness = 3.0; so.offset = -1.0
mw = bpy.data.materials.new('agua'); nt = mw.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
b.inputs['Base Color'].default_value = (0.75, 0.92, 0.95, 1); b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['IOR'].default_value = 1.333
b.inputs['Roughness'].default_value = 0.03
_tc = N.new('ShaderNodeTexCoord')
_nz = N.new('ShaderNodeTexNoise'); _nz.inputs['Scale'].default_value = 32; _nz.inputs['Detail'].default_value = 6; L(_tc.outputs['Object'], _nz.inputs['Vector'])
_nz2 = N.new('ShaderNodeTexNoise'); _nz2.inputs['Scale'].default_value = 7; _nz2.inputs['Detail'].default_value = 4; _nz2.inputs['Distortion'].default_value = 0.6; L(_tc.outputs['Object'], _nz2.inputs['Vector'])
# esteira: anéis de marola saindo do corpo (atributo 'perto' = distância até o corpo/cachalote, do Geometry Nodes)
_pa = N.new('ShaderNodeAttribute'); _pa.attribute_name = 'perto'
_rk = N.new('ShaderNodeMath'); _rk.operation = 'MULTIPLY'; L(_pa.outputs['Fac'], _rk.inputs[0]); _rk.inputs[1].default_value = 38.0
_rs = N.new('ShaderNodeMath'); _rs.operation = 'SINE'; L(_rk.outputs[0], _rs.inputs[0])
_rf = N.new('ShaderNodeMapRange'); _rf.inputs['From Min'].default_value = 0.05; _rf.inputs['From Max'].default_value = 1.6; _rf.inputs['To Min'].default_value = 1.0; _rf.inputs['To Max'].default_value = 0.0; L(_pa.outputs['Fac'], _rf.inputs['Value'])
_ra = N.new('ShaderNodeMath'); _ra.operation = 'MULTIPLY'; L(_rs.outputs[0], _ra.inputs[0]); L(_rf.outputs['Result'], _ra.inputs[1])
_h1 = N.new('ShaderNodeMath'); _h1.operation = 'MULTIPLY_ADD'; L(_nz2.outputs['Fac'], _h1.inputs[0]); _h1.inputs[1].default_value = 2.5; L(_nz.outputs['Fac'], _h1.inputs[2])
_h2 = N.new('ShaderNodeMath'); _h2.operation = 'MULTIPLY_ADD'; L(_ra.outputs[0], _h2.inputs[0]); _h2.inputs[1].default_value = 0.35; L(_h1.outputs[0], _h2.inputs[2])
_bw = N.new('ShaderNodeBump'); _bw.inputs['Strength'].default_value = 0.30; _bw.inputs['Distance'].default_value = 0.02; L(_h2.outputs[0], _bw.inputs['Height']); L(_bw.outputs['Normal'], b.inputs['Normal'])
va = N.new('ShaderNodeVolumeAbsorption'); va.inputs['Color'].default_value = (0.07, 0.36, 0.52, 1); va.inputs['Density'].default_value = 3.0      # mar aberto azul-profundo: o corpo some em ~0,6 m
vs = N.new('ShaderNodeVolumeScatter'); vs.inputs['Color'].default_value = (0.12, 0.48, 0.62, 1); vs.inputs['Density'].default_value = 0.9
# espuma: cristas (Ocean) + espuma rendada colada onde o corpo/cachalote cruza a água
_fo = N.new('ShaderNodeAttribute'); _fo.attribute_name = 'espuma_oc'
_fd = N.new('ShaderNodeTexNoise'); _fd.inputs['Scale'].default_value = 9; _fd.inputs['Detail'].default_value = 3; L(_tc.outputs['Object'], _fd.inputs['Vector'])
_fdv = N.new('ShaderNodeVectorMath'); _fdv.operation = 'MULTIPLY_ADD'; L(_fd.outputs['Color'], _fdv.inputs[0]); _fdv.inputs[1].default_value = (0.08, 0.08, 0.08); L(_tc.outputs['Object'], _fdv.inputs[2])
_fv = N.new('ShaderNodeTexVoronoi'); _fv.feature = 'F1'; _fv.inputs['Scale'].default_value = 180; _fv.inputs['Randomness'].default_value = 1.0; L(_fdv.outputs['Vector'], _fv.inputs['Vector'])   # bolhas pequenas e tortas
_fl0 = N.new('ShaderNodeMapRange'); _fl0.inputs['From Min'].default_value = 0.18; _fl0.inputs['From Max'].default_value = 0.42; _fl0.inputs['To Min'].default_value = 1.0; _fl0.inputs['To Max'].default_value = 0.0; L(_fv.outputs['Distance'], _fl0.inputs['Value'])
_fmk = N.new('ShaderNodeTexNoise'); _fmk.inputs['Scale'].default_value = 14; _fmk.inputs['Detail'].default_value = 6; L(_tc.outputs['Object'], _fmk.inputs['Vector'])
_fmr = N.new('ShaderNodeMapRange'); _fmr.inputs['From Min'].default_value = 0.50; _fmr.inputs['From Max'].default_value = 0.66; L(_fmk.outputs['Fac'], _fmr.inputs['Value'])   # manchas (rendado, não rede)
_fsol = N.new('ShaderNodeMapRange'); _fsol.inputs['From Min'].default_value = 0.58; _fsol.inputs['From Max'].default_value = 0.70; L(_fmk.outputs['Fac'], _fsol.inputs['Value'])   # miolo das manchas: espuma cheia
_fl1 = N.new('ShaderNodeMath'); _fl1.operation = 'MULTIPLY'; L(_fl0.outputs['Result'], _fl1.inputs[0]); L(_fmr.outputs['Result'], _fl1.inputs[1])
_fl = N.new('ShaderNodeMath'); _fl.operation = 'MAXIMUM'; L(_fl1.outputs[0], _fl.inputs[0]); L(_fsol.outputs['Result'], _fl.inputs[1])
_fp = N.new('ShaderNodeMapRange'); _fp.inputs['From Min'].default_value = 0.01; _fp.inputs['From Max'].default_value = 0.16; _fp.inputs['To Min'].default_value = 1.0; _fp.inputs['To Max'].default_value = 0.0; L(_pa.outputs['Fac'], _fp.inputs['Value'])
_fc = N.new('ShaderNodeMapRange'); _fc.inputs['From Min'].default_value = 0.75; _fc.inputs['From Max'].default_value = 1.0; L(_fo.outputs['Fac'], _fc.inputs['Value'])
_fm = N.new('ShaderNodeMath'); _fm.operation = 'MAXIMUM'; L(_fp.outputs['Result'], _fm.inputs[0]); L(_fc.outputs['Result'], _fm.inputs[1])
_fr = N.new('ShaderNodeMath'); _fr.operation = 'MULTIPLY'; L(_fm.outputs[0], _fr.inputs[0]); L(_fl.outputs[0], _fr.inputs[1])
_fx = N.new('ShaderNodeMath'); _fx.operation = 'MULTIPLY'; _fx.use_clamp = True; L(_fr.outputs[0], _fx.inputs[0]); _fx.inputs[1].default_value = 0.85
_fb = N.new('ShaderNodeBsdfPrincipled'); _fb.inputs['Base Color'].default_value = (0.88, 0.92, 0.93, 1); _fb.inputs['Roughness'].default_value = 0.6
_fb.inputs['Subsurface Weight'].default_value = 0.3
_ms = N.new('ShaderNodeMixShader'); L(_fx.outputs[0], _ms.inputs[0]); L(b.outputs[0], _ms.inputs[1]); L(_fb.outputs[0], _ms.inputs[2]); L(_ms.outputs[0], N['Material Output'].inputs['Surface'])
ad = N.new('ShaderNodeAddShader'); L(va.outputs[0], ad.inputs[0]); L(vs.outputs[0], ad.inputs[1]); L(ad.outputs[0], N['Material Output'].inputs['Volume'])
sea.data.materials.append(mw)
# espuma clara em volta do corpo, só onde o corpo cruza a superfície (instâncias de gotas ficam para o beat 1 animado)

# ---------------- cachalote (beat 1): de lado (como caça), a boca abre na horizontal e o personagem fica no vão entre a cabeça e a mandíbula
WH = None
if SHOT.startswith('boca'):
    from mathutils import Matrix
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cachalote_modelo.py')).read())
    JAW = float(os.environ.get('JAW', 24)); XS = 3.9                                   # o personagem fica a 3,2 m da dobradiça
    _h0 = W('spine03'); _zc = -1.47 - ((XS - HINGE_X) * math.tan(math.radians(JAW))) / 2   # meio do vão, no eixo local z
    def _Mw(xs, dy, yaw=0.0): return Matrix.Translation((_h0.x, _h0.y, NIVEL - 0.05)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(-7), 4, 'Y') @ Matrix.Translation((-xs, -_zc + dy, 0)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
    WH = build_whale(_Mw(XS, 0.0), JAW)
    # busca a posição do personagem no vão com a MAIOR folga até cabeça, mandíbula e dentes (nada encosta no beat 1)
    from mathutils.bvhtree import BVHTree
    _dg = bpy.context.evaluated_depsgraph_get(); _eb = body.evaluated_get(_dg); _mb = _eb.to_mesh(); _VB = [body.matrix_world @ v.co for v in _mb.vertices][::6]; _eb.to_mesh_clear()
    _loc = []
    for o in [WH['corpo'], WH['mandibula']] + WH['dentes'] + WH['extras']:
        e = o.evaluated_get(_dg); m = e.to_mesh(); _loc.append((o, [v.co.copy() for v in m.vertices], [p.vertices[:] for p in m.polygons])); e.to_mesh_clear()
    def _folga(xs, dy, yaw):
        WH['root'].matrix_world = _Mw(xs, dy, yaw); upd(); best = 1e9
        for o, V, F in _loc:
            M = o.matrix_world; bv = BVHTree.FromPolygons([M @ v for v in V], F)
            for v in _VB:
                r_ = bv.find_nearest(v, 2.0)
                if r_[0] is not None: best = min(best, r_[3])
        return best
    _cands = [(_folga(xs, dy, yw), xs, dy, yw) for yw in (-30, -15, 0, 15, 30) for xs in (2.6, 3.0, 3.4, 3.8) for dy in (-0.6, -0.4, -0.2, 0.0, 0.2, 0.4)]
    _ok = [c for c in _cands if c[0] >= 0.12]; _f, XS, _dy, _yw = min(_ok, key=lambda c: (c[1], -c[0])) if _ok else max(_cands)   # o mais fundo na boca com folga >= 12 cm
    print('BUSCA folga %.0f mm em XS=%.1f dy=%.1f yaw=%d' % (_f * 1000, XS, _dy, _yw))
    WH['root'].matrix_world = _Mw(XS, _dy, _yw); upd()

# ---------------- céu e sol
world = bpy.data.worlds.new('Ceu'); sc.world = world; wn = world.node_tree.nodes; wl = world.node_tree.links.new
sk = wn.new('ShaderNodeTexSky')
try: sk.sky_type = 'MULTIPLE_SCATTERING'
except Exception:
    try: sk.sky_type = 'NISHITA'
    except Exception: pass
try: sk.sun_elevation = math.radians(38); sk.sun_rotation = math.radians(200); sk.sun_disc = False   # o sol é só a lâmpada Sol (sem luz dobrada)
except Exception: pass
wl(sk.outputs[0], wn['Background'].inputs[0]); wn['Background'].inputs[1].default_value = 0.10
sun_d = bpy.data.lights.new('Sol', 'SUN'); sun_d.energy = 3.2; sun_d.angle = math.radians(3.0); sun_d.color = (1.0, 0.96, 0.9)
sun = bpy.data.objects.new('Sol', sun_d); sc.collection.objects.link(sun); sun.rotation_euler = (math.radians(50), 0, math.radians(55))   # sol por trás da câmera: rosto iluminado, reflexo do sol fora do quadro
fl = bpy.data.lights.new('Fill', 'AREA'); fl.size = 3; fl.energy = 110; fl.color = (0.85, 0.92, 1.0)
flo = bpy.data.objects.new('Fill', fl); sc.collection.objects.link(flo); flo.visible_glossy = False

# ---------------- menisco: fina borda de água/espuma onde a pele cruza a superfície (corpo e braços) — sem fresta escura
def menisco(obs, z, nome='menisco'):
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new()
    for o in obs:
        e = o.evaluated_get(dg); m = e.to_mesh(); tmp = bmesh.new(); tmp.from_mesh(m); e.to_mesh_clear()
        tmp.transform(o.matrix_world)
        r_ = bmesh.ops.bisect_plane(tmp, geom=tmp.verts[:] + tmp.edges[:] + tmp.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1))
        cut = [g for g in r_['geom_cut'] if isinstance(g, bmesh.types.BMEdge)]
        vm = {}
        for ed in cut:
            vv = []
            for v in ed.verts:
                k = tuple(round(c, 5) for c in v.co)
                if k not in vm: vm[k] = bm.verts.new(v.co)
                vv.append(vm[k])
            if vv[0] is not vv[1]:
                try: bm.edges.new(vv)
                except ValueError: pass
        tmp.free()
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(nome, me); sc.collection.objects.link(ob)
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.convert(target='CURVE'); ob.data.bevel_depth = 0.007; ob.data.bevel_resolution = 2
    mm = bpy.data.materials.new('menisco'); b_ = mm.node_tree.nodes['Principled BSDF']; b_.inputs['Base Color'].default_value = (0.85, 0.93, 0.97, 1)
    b_.inputs['Transmission Weight'].default_value = 0.55; b_.inputs['Roughness'].default_value = 0.15; b_.inputs['IOR'].default_value = 1.33
    ob.data.materials.append(mm); return ob
MEN = menisco([body, cal], NIVEL + 0.004) if os.environ.get('MENISCO') else None   # testado: o anel fica acima da água nas cavas das ondas; desligado

# ---------------- esteira: atributo 'perto' no mar = distância até o que cruza a superfície (corpo, calção, cachalote)
def esteira(objs):
    ng = bpy.data.node_groups.new('esteira', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    n = ng.nodes; l = ng.links.new; gi_ = n.new('NodeGroupInput'); go_ = n.new('NodeGroupOutput'); jn = n.new('GeometryNodeJoinGeometry')
    for o in objs:
        oi = n.new('GeometryNodeObjectInfo'); oi.transform_space = 'RELATIVE'; oi.inputs['Object'].default_value = o; l(oi.outputs['Geometry'], jn.inputs['Geometry'])
    pr = n.new('GeometryNodeProximity'); l(jn.outputs['Geometry'], pr.inputs[0])
    st = n.new('GeometryNodeStoreNamedAttribute'); st.data_type = 'FLOAT'; st.domain = 'POINT'; st.inputs['Name'].default_value = 'perto'
    l(gi_.outputs[0], st.inputs['Geometry']); l(pr.outputs['Distance'], st.inputs['Value']); l(st.outputs['Geometry'], go_.inputs[0])
    md = sea.modifiers.new('esteira', 'NODES'); md.node_group = ng
    bpy.context.view_layer.objects.active = sea
    while sea.modifiers.find('esteira') > sea.modifiers.find('fundo'): bpy.ops.object.modifier_move_up(modifier='esteira')
esteira([body, cal] + ([WH['corpo'], WH['mandibula']] if WH else []))
oc.resolution = 20 if SHOT in ('rosto', 'mao_aberta', 'mao_fechada') else 16

# ---------------- personagem molhado (só material/gotas desta cena; o personagem e o rig não mudam)
# pele: filme d'água irregular (verniz com escorridos), um pouco mais escura e brilhante onde está molhada
_sn = skin.node_tree.nodes; _sl = skin.node_tree.links.new
_wt = _sn.new('ShaderNodeTexCoord'); _wm = _sn.new('ShaderNodeMapping'); _wm.inputs['Scale'].default_value = (1.0, 1.0, 0.25); _sl(_wt.outputs['Object'], _wm.inputs['Vector'])
_wn = _sn.new('ShaderNodeTexNoise'); _wn.inputs['Scale'].default_value = 40; _wn.inputs['Detail'].default_value = 5; _sl(_wm.outputs['Vector'], _wn.inputs['Vector'])   # escorridos verticais
_wr = _sn.new('ShaderNodeMapRange'); _wr.inputs['From Min'].default_value = 0.35; _wr.inputs['From Max'].default_value = 0.65; _wr.inputs['To Min'].default_value = 0.25; _wr.inputs['To Max'].default_value = 0.85; _sl(_wn.outputs['Fac'], _wr.inputs['Value'])
_sl(_wr.outputs['Result'], bs.inputs['Coat Weight']); bs.inputs['Coat Roughness'].default_value = 0.03
bs.inputs['Subsurface Weight'].default_value = 0.45; bs.inputs['Subsurface Scale'].default_value = 0.008   # luz atravessando a pele (orelha, nariz, dedos): menos plástico
# cabelo e barba molhados: mais escuros, fios brilhantes e juntos
for _hm in ('CabeloRaio', 'BarbaRaio'):
    _m = bpy.data.materials.get(_hm)
    if not _m: continue
    for _n in _m.node_tree.nodes:
        if _n.type == 'BSDF_HAIR_PRINCIPLED':
            for k, v in (('Roughness', 0.18), ('Coat', 0.35), ('Radial Roughness', 0.25)):
                if k in _n.inputs: _n.inputs[k].default_value = v
            if 'Melanin' in _n.inputs: _n.inputs['Melanin'].default_value = min(1.0, _n.inputs['Melanin'].default_value + 0.08)
# gotas d'água na pele acima da água (rosto, pescoço, ombros, braços): gotinhas achatadas de vidro presas à pele
def gotas():
    vgg = body.vertex_groups.new(name='gotas'); dg = bpy.context.evaluated_depsgraph_get()
    e = body.evaluated_get(dg); me = e.to_mesh(); zs = [(body.matrix_world @ v.co).z for v in me.vertices]; e.to_mesh_clear()
    if len(zs) != len(body.data.vertices): return None
    for i, z in enumerate(zs):
        if z > NIVEL + 0.02: vgg.add([i], min(1.0, (z - NIVEL - 0.02) / 0.10), 'REPLACE')
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=12, ring_count=6, location=(0, 0, -50)); gd = bpy.context.object; gd.name = 'gota'
    gd.scale = (1.0, 1.0, 0.45); bpy.ops.object.transform_apply(scale=True)
    for p in gd.data.polygons: p.use_smooth = True
    mg = bpy.data.materials.new('gota'); bg = mg.node_tree.nodes['Principled BSDF']; bg.inputs['Transmission Weight'].default_value = 1.0; bg.inputs['IOR'].default_value = 1.333; bg.inputs['Roughness'].default_value = 0.0
    gd.data.materials.append(mg); gd.hide_render = False; gd.visible_shadow = False
    ps = body.modifiers.new('gotas', 'PARTICLE_SYSTEM'); pset = ps.particle_system.settings
    ps.particle_system.vertex_group_density = 'gotas'; ps.particle_system.seed = 11
    pset.type = 'HAIR'; pset.count = 2600; pset.hair_length = 0.002; pset.render_type = 'OBJECT'; pset.instance_object = gd
    pset.particle_size = 0.0024; pset.size_random = 0.75; pset.use_rotations = True; pset.rotation_mode = 'NOR'; pset.use_emit_random = True; pset.emit_from = 'FACE'
    pset.use_rotation_instance = True; pset.show_unborn = True
    gd.location = (0, 0, -50)                                                # o original fica escondido no fundo do mar; só as instâncias aparecem
    pset.use_render_emitter = True
    return ps
GOTAS = gotas()

# ---------------- câmera
cam_d = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam; cam_d.clip_start = 0.01
cam_d.sensor_fit = 'VERTICAL'; cam_d.sensor_height = 24
def look(loc, tgt, lens, fstop=None, focus=None):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam_d.lens = lens
    if fstop: cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = fstop; cam_d.dof.focus_distance = (Vector(focus or tgt) - Vector(loc)).length
H = W('head'); CH = W('spine04') if 'spine04' in P else W('spine03')
if SHOT == 'nado':        # câmera alta (beat 1): personagem no centro, braços abertos na água
    tg = CH.lerp(H, 0.5); tg.z = NIVEL + 0.1; look(tg + Vector((0.5, -2.4, 2.6)), tg, 32, 5.6, H)
elif SHOT == 'rosto':
    _c = Vector((H.x + 0.25, H.y - 1.0, NIVEL + 0.62)); look(_c, Vector((H.x, H.y, NIVEL + 0.10)), 38, 4.0, H + Vector((0, -0.09, 0.06)))   # um pouco acima d'água, olhando de leve para baixo: a água com marola na frente, linha d'água no peito
elif SHOT == 'boca':      # beat 1: câmera alta, personagem no centro do vão, cabeça atrás e mandíbula com dentes na frente
    tg = CH.lerp(H, 0.5); tg.z = NIVEL; look(tg + Vector((0.4, -3.2, 6.8)), tg + Vector((-0.6, 0.2, 0)), 20, 8.0, H)
elif SHOT == 'boca_lado': # vista baixa, da altura da água: a mandíbula aberta e os dentes em volta do personagem
    tg = CH.lerp(H, 0.5); look(Vector((tg.x + 5.5, tg.y - 6.5, NIVEL + 0.9)), Vector((tg.x + 0.4, tg.y + 0.3, NIVEL + 0.2)), 26, 8.0, H)
else:                     # mão direita na superfície, vista de cima/frente
    hp = (W('wrist.R') + W('finger3-1.R')) / 2; look(hp + Vector((-0.10, -0.42, 0.30)), hp, 60, 16.0, hp)   # f/16: a mão inteira em foco (a 0,5 m o f/5,6 deixava só 1 cm nítido)
flo.location = cam.location + Vector((1.2, 0.3, 0.6)); flo.rotation_euler = (CH - flo.location).to_track_quat('-Z', 'Y').to_euler()

r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 10; sc.cycles.transmission_bounces = 10; sc.cycles.volume_bounces = 1; sc.cycles.volume_step_rate = 4.0
r.resolution_x, r.resolution_y = int(1080 * RS), int(1920 * RS); r.resolution_percentage = 100; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', 4))
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'

# ---------------- conferência (regra do Bruno 27/12): corpo inteiro sem atravessar nada + câmera fora da geometria
exec(open('/home/user/Teste/tools/check_corpo.py').read())
RC = corpo_check(arm, [body, cal], tol_mm=0.3)
LC, OKC = corpo_relatorio(RC, 'cachalote %s' % SHOT)
exec(open('/home/user/Teste/tools/check_contact.py').read())
CK = ContactCheck(fps=30, tol_mm=0.3, unit_mm=1000); CK.camera(cam, [body]); CK.frame(1)
if WH:
    from mathutils.bvhtree import BVHTree
    _dg = bpy.context.evaluated_depsgraph_get(); _eb = body.evaluated_get(_dg); _mb = _eb.to_mesh(); _vb = [body.matrix_world @ v.co for v in _mb.vertices]; _eb.to_mesh_clear()
    _wobs = [WH['corpo'], WH['mandibula']] + WH['dentes'] + [o for o in WH['extras'] if o.type == 'MESH']; CK.pair('corpo x cachalote', body, _wobs, mode='ray'); CK.camera(cam, [body] + _wobs); CK.frame(1)
    _best = (1e9, '')
    for o in _wobs:
        e = o.evaluated_get(_dg); m = e.to_mesh(); bv = BVHTree.FromPolygons([o.matrix_world @ v.co for v in m.vertices], [p.vertices[:] for p in m.polygons]); e.to_mesh_clear()
        for v in _vb[::3]:
            r_ = bv.find_nearest(v, 3.0)
            if r_[0] is not None and r_[3] < _best[0]: _best = (r_[3], o.name)
            if r_[0] is not None and r_[3] < 0.08: print('DIAGHIT', o.name, tuple(round(c - n_, 2) for c, n_ in zip(v, _h0)))
    LC += ['- Folga mínima corpo ↔ cachalote: %.0f mm (%s) — não encostam no beat 1' % (_best[0] * 1000, _best[1])]
LC += ['- Câmera: %s' % ('fora da geometria' if not [f for f in CK.fails if f[2] == 'câmera'] else '; '.join(f[3] for f in CK.fails if f[2] == 'câmera')),
       '- Corpo × cachalote: %s' % ('nada atravessa' if not [f for f in CK.fails if f[2] != 'câmera'] else '; '.join(f[3] for f in CK.fails if f[2] != 'câmera')),
       '- Palmas: %.1f cm abaixo da superfície (remando na água, sem flutuar)' % ((NIVEL - palm_z) * 100)]
open(os.path.join(OUT, 'contato_%s.md' % SHOT), 'w').write('\n'.join(LC) + '\n'); print('\n'.join(LC))
if os.environ.get('DIAGZ'):
    dg = bpy.context.evaluated_depsgraph_get()
    e = sea.evaluated_get(dg); m = e.to_mesh(); zs = [(sea.matrix_world @ v.co).z for v in m.vertices]; e.to_mesh_clear()
    import statistics; print('DIAG NIVEL', round(NIVEL, 3), 'mar z med/max', round(statistics.median(zs), 3), round(max(zs), 3), 'min', round(min(zs), 3))
    e = body.evaluated_get(dg); m = e.to_mesh(); gi2 = {g.name: g.index for g in body.vertex_groups}
    def gz(names):
        ids = {gi2[n] for n in names}; z = [(body.matrix_world @ v.co).z for v in m.vertices if any(g.group in ids and g.weight > 0.5 for g in v.groups)]
        return round(sum(z) / max(1, len(z)), 3)
    print('DIAG malha mao_R', gz(['wrist.R']), 'ombro', gz(['clavicle.L', 'clavicle.R']), 'osso wrist', round(W('wrist.R').z, 3), 'osso ombro', round(W('upperarm01.L').z, 3)); e.to_mesh_clear()
if os.environ.get('NORENDER'): sys.exit(0)
r.filepath = os.path.join(OUT, '%s.png' % SHOT); bpy.ops.render.render(write_still=True); print('OK', SHOT)
