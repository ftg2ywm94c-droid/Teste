# Animação completa do Short da abelha (41,2 s, 30 fps) no Blender/Cycles.
# Tudo é função do tempo t: cada quadro é calculado do zero (dá para renderizar em pedaços e em paralelo).
# Uso: blender -b -P anim.py -- [F0 F1 STEP]   env: RES=WxH, SPP, OUTA (pasta), SIMPL (fração de filhos de pelo)
import os, sys, math, time, json
args = sys.argv[sys.argv.index('--') + 1:]
sys.argv = sys.argv[:sys.argv.index('--') + 1] + ['3.5']
os.environ['NORENDER'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'teste.py')).read())
from mathutils import Vector, Quaternion, Matrix, Euler
sc = bpy.context.scene

# ---------------- linha do tempo (s) ----------------
T_TOUCH, T_CURL, T_STAB, T_IN = 1.05, 1.75, 2.2, 2.7
T_CUT0, T_CUT1 = 9.45, 11.3
T_PULL, T_LIFT, T_TEAR, T_AWAY = 15.45, 16.0, 17.25, 19.2
T_PUMP, T_SWELL, T_CLOSE, T_FALL, T_LAND = 19.95, 24.1, 28.2, 29.05, 29.62
T_NAIL, T_SCR, T_POP, T_OUT, T_STOP = 32.3, 36.0, 37.7, 38.6, 39.97
DUR, FPS = 41.2, 30
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def sstep(a, b, t): u = clamp((t - a) / (b - a)); return u * u * (3 - 2 * u)
def win(t, a, b, c, d): return sstep(a, b, t) * (1 - sstep(c, d, t))
def lerp(a, b, u): return a + (b - a) * u
def hsh(n, s): return (math.sin(n * 12.9898 + s * 78.233) * 43758.5453) % 1.0

# ---------------- objetos ----------------
BEE = bpy.data.objects['bee']; ABD = OB['abd']; HEAD = OB['head']
CURL_PRE, CURL_F, PITCH0, DEPTH = -0.3, -0.55, 0.12, 0.16
def bulb_at(d): return AXB * (SLb - d)
for o in OB:
    if o.type == 'EMPTY': o.rotation_mode = 'QUATERNION'
for nm in ('scapeL', 'scapeR', 'flagL', 'flagR'): OB[nm].rotation_mode = 'QUATERNION'
Q0 = {nm: OB[nm].rotation_quaternion.copy() for nm in ('scapeL', 'scapeR', 'flagL', 'flagR')}
SAC0 = parts['sac'].scale.copy()
LANC0 = {k: parts[k].location.copy() for k in ('lancetL', 'lancetLB', 'lancetR', 'lancetRB')}
PLATE0 = {k: parts[k].rotation_euler.copy() for k in ('plateL', 'plateR')}
TORN = [c for c in parts.values() if c.name.startswith('torn')]
TORN0 = {c.name: c.rotation_euler.copy() for c in TORN}
for c in parts.values(): c.rotation_mode = 'XYZ'

# ---------------- asas: borrão quando batem ----------------
WB = {}
for nmw in ('wingF', 'wingH'):
    m = bpy.data.materials[nmw]; nt = m.node_tree; out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    src = out.inputs[0].links[0].from_socket; tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(src, mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0]); WB[nmw] = mx.inputs[0]

# ---------------- pele: vermelhidão só em volta da picada ----------------
def red_mask(matname):
    nt = bpy.data.materials[matname].node_tree; red = nt.nodes['RED']
    co = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co.outputs['Object'], sp.inputs[0])
    cb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(sp.outputs['X'], cb.inputs['X']); nt.links.new(sp.outputs['Y'], cb.inputs['Y'])
    ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; nt.links.new(cb.outputs[0], ln.inputs[0])
    rr = nt.nodes.new('ShaderNodeValue'); rr.name = 'REDR'; rr.outputs[0].default_value = 0.2
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0
    nt.links.new(ln.outputs['Value'], mr.inputs['Value']); nt.links.new(rr.outputs[0], mr.inputs['From Max'])
    rv = nt.nodes.new('ShaderNodeValue'); rv.name = 'REDV'; rv.outputs[0].default_value = 0.0
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(mr.outputs['Result'], mu.inputs[0]); nt.links.new(rv.outputs[0], mu.inputs[1])
    nt.links.new(mu.outputs[0], red.inputs['Fac'])
red_mask('skin')
SKN = bpy.data.materials['skin'].node_tree.nodes

# ---------------- corte que varre a pele (booleana na metade da frente) ----------------
tissue('secface', [(0.0, (0.95, 0.84, 0.52)), (0.55, (0.96, 0.86, 0.58)), (0.6, (0.82, 0.42, 0.42)), (0.86, (0.88, 0.5, 0.48)), (0.94, (0.93, 0.62, 0.58)),
                   (0.948, (0.84, 0.58, 0.44)), (0.985, (0.88, 0.66, 0.5)), (0.996, (0.92, 0.8, 0.58))], fiber=True, sss=0.4, sscale=0.008)
FRONT = OB['front']
for _nm in ('front', 'epid', 'derm', 'arm'): OB[_nm].data.set_sharp_from_angle(angle=math.radians(40))   # quinas dos blocos sem linha de luz
cutme = bpy.data.meshes.new('cutter'); import bmesh
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(cutme); bm.free()
CUT = bpy.data.objects.new('cutter', cutme); COL.objects.link(CUT); CUT.data.materials.append(bpy.data.materials['secface'])
CUT.hide_render = True; CUT.display_type = 'WIRE'
FRONT.data.materials.append(bpy.data.materials['secface'])
bo = FRONT.modifiers.new('cut', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = CUT; bo.solver = 'EXACT'; bo.material_mode = 'TRANSFER'
# pelos finos da metade da frente somem junto com a pele cortada
nt = bpy.data.materials['vellus'].node_tree; out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]; src = out.inputs[0].links[0].from_socket
gm = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(gm.outputs['Position'], sp.inputs[0])
cy_ = nt.nodes.new('ShaderNodeValue'); cy_.name = 'CUTY'; cy_.outputs[0].default_value = -9.0
lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; nt.links.new(sp.outputs['Y'], lt.inputs[0]); nt.links.new(cy_.outputs[0], lt.inputs[1])
gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; nt.links.new(sp.outputs['Y'], gt.inputs[0]); gt.inputs[1].default_value = -1.2
ax = nt.nodes.new('ShaderNodeMath'); ax.operation = 'ABSOLUTE'; nt.links.new(sp.outputs['X'], ax.inputs[0])
lx = nt.nodes.new('ShaderNodeMath'); lx.operation = 'LESS_THAN'; nt.links.new(ax.outputs[0], lx.inputs[0]); lx.inputs[1].default_value = 0.8
m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; nt.links.new(lt.outputs[0], m1.inputs[0]); nt.links.new(gt.outputs[0], m1.inputs[1])
m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; nt.links.new(m1.outputs[0], m2.inputs[0]); nt.links.new(lx.outputs[0], m2.inputs[1])
trv = nt.nodes.new('ShaderNodeBsdfTransparent'); mxv = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(m2.outputs[0], mxv.inputs[0])
nt.links.new(src, mxv.inputs[1]); nt.links.new(trv.outputs[0], mxv.inputs[2]); nt.links.new(mxv.outputs[0], out.inputs[0])
CUTY = cy_.outputs[0]

# ---------------- inchaço: deslocamento suave em volta da picada, igual em todas as camadas ----------------
SWE = bpy.data.objects.new('swell_c', None); COL.objects.link(SWE); SWE.location = (0, 0, 0); SWE.scale = (0.85, 0.85, 0.85)
stx = bpy.data.textures.new('swell', 'BLEND'); stx.progression = 'QUADRATIC_SPHERE'
DISP = []
for o in OB:
    if o.type != 'MESH': continue
    base = o.name.split('.')[0]
    if base in ('arm', 'front', 'epid', 'derm', 'fat', 'septa', 'follicle', 'hairshaft', 'venom', 'plexus', 'plexusL') or base.startswith(('cap', 'ves', 'vs', 'nerve')):
        md = o.modifiers.new('swell', 'DISPLACE'); md.texture = stx; md.texture_coords = 'OBJECT'; md.texture_coords_object = SWE
        md.direction = 'Z'; md.mid_level = 0.0; md.strength = 0.0; DISP.append(md)
        if base in ('arm', 'front', 'epid'):     # o deslocamento vem antes dos pelos
            o.modifiers.move(o.modifiers.find('swell'), 0)

# ---------------- câmera (coordenadas do Blender, Catmull-Rom com tempo) ----------------
CK = [
  (0.0, (-3.2, -4.6, 1.6), (-0.75, -0.2, 1.0), 32), (2.4, (-1.7, -3.5, 1.75), (0.4, 0.0, 0.38), 30), (3.5, (-1.25, -3.0, 2.05), (0.58, 0.0, 0.3), 30),
  (5.6, (-0.2, -3.25, 1.7), (0.5, 0.0, 0.3), 30), (8.3, (1.7, -3.1, 1.25), (0.3, 0.0, 0.22), 30), (10.4, (0.3, -2.6, 0.14), (0.05, 0.0, 0.0), 30),
  (12.0, (0.045, -0.62, -0.06), (0.028, 0.0, -0.088), 30), (12.8, (0.045, -0.5, -0.078), (0.028, 0.0, -0.092), 30), (14.6, (0.058, -0.37, -0.105), (0.038, 0.0, -0.112), 30),
  (15.7, (0.03, -0.95, 0.04), (0.0, 0.0, 0.0), 32), (17.6, (0.05, -1.95, 0.3), (0.0, 0.0, 0.26), 32), (19.3, (0.0, -1.25, 0.07), (0.0, 0.0, 0.06), 30),
  (22.2, (0.04, -0.95, 0.12), (0.0, 0.0, 0.1), 30), (24.2, (0.1, -1.5, 0.1), (0.0, 0.0, 0.02), 32), (27.4, (0.3, -2.3, 0.3), (0.05, 0.0, 0.06), 32),
  (28.6, (1.9, -4.6, 1.9), (1.5, 0.5, 0.95), 32), (29.6, (1.95, -4.3, 1.3), (1.4, 0.15, 0.3), 32), (31.8, (2.05, -3.7, 0.95), (1.45, 0.15, 0.12), 32),
  (33.8, (2.6, -8.2, 3.4), (0.0, 0.4, 0.9), 32), (36.6, (2.2, -7.6, 2.3), (0.0, 0.2, 0.4), 32), (38.7, (1.6, -6.0, 1.6), (0.0, -0.1, 0.25), 32),
  (40.2, (0.75, -3.0, 0.85), (0.0, -0.25, 0.06), 32), (41.3, (0.73, -2.9, 0.82), (0.0, -0.25, 0.06), 32)]
def cr(p0, p1, p2, p3, u):
    u2 = u * u; u3 = u2 * u; return 0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3)
def cam_at(t):
    i = 0
    while i < len(CK) - 2 and t > CK[i + 1][0]: i += 1
    a, b, c, d = CK[max(0, i - 1)], CK[i], CK[i + 1], CK[min(len(CK) - 1, i + 2)]
    u = clamp((t - b[0]) / (c[0] - b[0])); u = u * u * (3 - 2 * u) * 0.5 + u * 0.5
    P = Vector([cr(a[1][k], b[1][k], c[1][k], d[1][k], u) for k in range(3)]); T = Vector([cr(a[2][k], b[2][k], c[2][k], d[2][k], u) for k in range(3)])
    return P, T, lerp(b[3], c[3], u)

# ---------------- poses de referência (calculadas uma vez) ----------------
def MWo(o): return MW(o)
def set_rot(pitch, roll=0.0, yaw=0.0): BEE.rotation_quaternion = Euler((roll, -pitch, yaw), 'XYZ').to_quaternion()
def tip_world(): return MW(ABD) @ TIPB
def place_by_tip(curl, tip_target, pitch, roll=0.0):
    set_rot(pitch, roll); ABD.rotation_quaternion = Euler((0, curl, 0)).to_quaternion(); BEE.location = (0, 0, 0)
    BEE.location = Vector(tip_target) - tip_world()
# pés: mesma regra aprovada no teste de movimento (pose final da picada)
set_sting(DEPTH); pose_bee(CURL_F, bulb_at(DEPTH) + AXB * 0.012, PITCH0, 'fold', surf=armz)
FEET = {(k, s): foot(k, s) for k, s in LEGS}
# corpo antes da picada (ferrão encostando na pele, profundidade 0)
place_by_tip(CURL_PRE, bulb_at(0.0) + AXB * 0.012, PITCH0); L_PRE = BEE.location.copy()
set_sting(0.0); REL = MW(ABD).inverted() @ stg.matrix_basis.copy()

# ---------------- abelha ----------------
def wings(beat, opn, t, amp=1.0):
    ph = hsh(int(t * FPS), 3) * 6.283
    for nm in ('wingFL', 'wingFR', 'wingHL', 'wingHR'):
        s = 1 if nm.endswith('L') else -1; hind = nm[4] == 'H'
        qf = Euler((0, -0.08, s * (math.pi - (0.16 if not hind else 0.3)))).to_quaternion()
        qo = Euler((s * 0.25, -0.1, s * (math.pi - 0.45))).to_quaternion()
        q = qf.slerp(qo, opn)
        if beat > 0.001:
            qb = Euler((s * 0.95 * math.sin(ph + (0.3 if hind else 0)) * amp, -0.12, s * (1.45 if not hind else 1.6))).to_quaternion()
            q = q.slerp(qb, clamp(beat * 1.5))
        OB[nm].rotation_quaternion = q
    for k in WB: WB[k].default_value = 0.55 * clamp(beat * 1.5) * amp
def secondary(t):
    HEAD.rotation_quaternion = Euler((0.04 * math.sin(t * 1.3), 0.05 * math.sin(t * 0.9), 0.08 * math.sin(t * 0.7))).to_quaternion()
    for nm, s in (('scapeL', 1), ('scapeR', -1)):
        OB[nm].rotation_quaternion = Euler((s * -0.15 + 0.12 * math.sin(t * 1.7 + s), 0.25 + 0.1 * math.sin(t * 1.1 + 2 * s), s * 0.25 + 0.08 * math.sin(t * 2.3 + s))).to_quaternion()
    for nm, s in (('flagL', 1), ('flagR', -1)):   # flagelo atrasado em relação ao escapo (follow-through)
        OB[nm].rotation_quaternion = Q0[nm] @ Euler((0.1 * math.sin(t * 1.7 - 0.6 + s), 0, 0.12 * math.sin(t * 2.3 - 1.0 + s))).to_quaternion()
def legs(t, plant, tuck):
    for i, (k, s) in enumerate(LEGS):
        leg_base(k, s, tuck)
        w = plant(i) if callable(plant) else plant
        if w <= 0.001: continue
        tgt = foot(k, s).lerp(FEET[(k, s)], w)
        ik = solve_knee_up if k == 3 else solve
        ik(k, s, tgt)
        if w > 0.999:
            for _ in range(4):
                lo = low_point(k, s); pen = armz(lo.x, lo.y) + 0.002 - lo.z
                if abs(pen) < 0.0015: break
                tgt = tgt + Vector((0, 0, pen)); ik(k, s, tgt)

_cache = {}
def bee_state(t):
    """Põe a abelha no tempo t. Devolve visível ou não."""
    secondary(t)
    if t < T_TOUCH:                                         # chegando em voo
        u = 1 - sstep(0, T_TOUCH, t)
        set_rot(PITCH0 + 0.15 * u); ABD.rotation_quaternion = Euler((0, 0.05, 0)).to_quaternion()
        BEE.location = L_PRE + Vector((-1.8 * u * u, -0.35 * u, 0.95 * u * u + 0.03 * math.sin(t * 9)))
        wings(1, 0, t); legs(t, lambda i: sstep(T_TOUCH - 0.22 + 0.05 * i, T_TOUCH - 0.02 + 0.05 * i, t), 0.8 * u)
        return True
    if t < T_STAB:                                          # pousou: asas param, antecipação (abdômen sobe) antes da picada
        land = sstep(T_TOUCH, T_TOUCH + 0.35, t)
        curl = lerp(0.05, 0.0, land) + 0.22 * win(t, T_CURL, T_CURL + 0.3, T_STAB - 0.12, T_STAB) + CURL_PRE * sstep(T_STAB - 0.12, T_STAB, t)
        set_rot(PITCH0); ABD.rotation_quaternion = Euler((0, curl, 0)).to_quaternion()
        BEE.location = L_PRE + Vector((0, 0, -0.02 * math.sin(clamp((t - T_TOUCH) / 0.35) * math.pi)))
        wings(1 - sstep(T_TOUCH, T_TOUCH + 0.3, t), 0, t); legs(t, lambda i: min(1.0, sstep(T_TOUCH - 0.22 + 0.05 * i, T_TOUCH - 0.02 + 0.05 * i, t)), 0)
        return True
    if t < T_TEAR:                                          # presa pelo ferrão
        d = DEPTH * sstep(T_STAB + 0.05, T_IN, t)
        curl = lerp(CURL_PRE, CURL_F, sstep(T_STAB, T_IN, t)) + 0.02 * math.sin(t * 7.5) * sstep(T_IN, T_IN + 0.4, t)
        crouch = win(t, T_PULL, T_PULL + 0.35, T_LIFT - 0.05, T_LIFT + 0.15)
        pull = sstep(T_LIFT, T_TEAR, t); gap = 0.15 * pull * pull
        pitch = PITCH0 - 0.04 * crouch - 0.18 * pull
        place_by_tip(curl + 0.05 * crouch - 0.12 * pull, bulb_at(d) + AXB * (0.012 + gap), pitch)
        BEE.location.z -= 0.02 * crouch
        opn = 0.25 * win(t, 4.8, 5.4, 9.0, 9.6); buzz = 0.1 * win(t, 5.0, 5.4, 9.0, 9.4)
        beat = max(buzz, sstep(T_PULL + 0.25, T_LIFT, t))
        wings(beat, opn * (1 - beat), t, 1.0 if beat > 0.2 else 0.25)
        legs(t, 1 - sstep(T_LIFT + 0.35, T_LIFT + 0.9, t), 0.5 * sstep(T_LIFT + 0.35, T_LIFT + 1.1, t))
        return True
    if t < T_AWAY:                                          # rasgou: voa embora sem o ferrão
        if 'tear' not in _cache:
            bee_state(T_TEAR - 1e-4); _cache['tear'] = (BEE.location.copy(), ABD.rotation_quaternion.copy())
        L0, qa = _cache['tear']; u = t - T_TEAR
        set_rot(PITCH0 - 0.18 - 0.25 * min(1, u * 3)); ABD.rotation_quaternion = qa.slerp(Euler((0, -0.1, 0)).to_quaternion(), min(1, u * 3))
        BEE.location = L0 + Vector((0.9 * u * u, 0.3 * u, 0.4 * u * u + 0.35 * u))
        wings(1, 0, t); legs(t, 0, min(1, 0.5 + u * 3) * 0.8)
        return True
    if t < T_CLOSE + 0.2: return False
    # volta fraca, para no ar e cai (câmera lenta): queda acelerada pela gravidade, quica e para de lado
    H = Vector((1.4, 0.15, 1.25)); enter = sstep(T_CLOSE + 0.2, T_FALL - 0.3, t)
    p = Vector((lerp(2.6, H.x, enter), lerp(1.1, H.y, enter), H.z + 0.03 * math.sin(t * 5)))
    roll = 0.0; pitch = -0.1; tuck = 0.6; beat = 1 - sstep(T_FALL - 0.2, T_FALL, t)
    if t > T_FALL:
        if 'rest' not in _cache:                              # altura de repouso deitada de lado
            set_rot(-0.3, 1.85); ABD.rotation_quaternion = Euler((0, -0.1, 0)).to_quaternion(); BEE.location = (0, 0, 0)
            wings(0, 0, 0); legs(0, 0, 0.95); bpy.context.view_layer.update()
            lo = min((o.matrix_world @ v.co).z for o in BEE.children_recursive if o.type == 'MESH' and not o.name.startswith('wing') for v in o.data.vertices)
            lo = min(lo, min((BEE.matrix_world @ v.co).z for v in BEE.data.vertices))
            _cache['rest'] = armz(H.x, H.y) - lo + 0.003
        zr = _cache['rest']; tl = T_LAND - T_FALL; g = 2 * (H.z - zr) / (tl * tl); u = t - T_FALL; z = H.z - 0.5 * g * u * u
        roll = 1.85 * sstep(T_FALL, T_LAND + 0.35, t); pitch = -0.1 - 0.2 * sstep(T_FALL, T_LAND, t)
        if t > T_LAND:
            v = g * tl * 0.22; ub = t - T_LAND; tb = 2 * v / g
            z = zr + max(0.0, v * ub - 0.5 * g * ub * ub)
            if ub > tb: v2 = v * 0.3; ub2 = ub - tb; z = zr + max(0.0, v2 * ub2 - 0.5 * g * ub2 * ub2)
        p.z = max(zr, z); tuck = 0.6 + 0.35 * sstep(T_LAND, T_LAND + 0.8, t)
    set_rot(pitch, roll); ABD.rotation_quaternion = Euler((0, -0.1, 0)).to_quaternion(); BEE.location = p
    wings(beat, 0, t, 0.6); legs(t, 0, tuck)
    return True

# ---------------- ferrão ----------------
def sting_state(t):
    if t < T_STAB:                                          # dentro da ponta do abdômen; sai antes de picar
        ret = 0.17 * (1 - sstep(T_CURL + 0.1, T_STAB - 0.05, t))
        stg.matrix_basis = MW(ABD) @ REL @ Matrix.Translation((0, 0, ret)); return
    d = DEPTH * sstep(T_STAB + 0.05, T_IN, t); qax = Vector((0, 0, 1)).rotation_difference(AXB)
    stg.rotation_quaternion = qax; stg.location = bulb_at(d)
    if t > T_SCR:                                           # a unha empurra de lado: tomba em torno das farpas e sai
        k = sstep(T_SCR + 0.6, T_POP, t); q = Quaternion((1, 0, 0), 0.9 * k) @ qax; dirv = q @ Vector((0, 0, 1))
        pull = sstep(T_POP - 0.3, T_OUT, t)
        loc = dirv * (SLb - d * (1 - pull)) + Vector((0, -0.12 * pull, 0.02 * math.sin(pull * math.pi)))
        if t > T_OUT:
            u = t - T_OUT; q = Quaternion((1, 0, 0), 0.9 + 0.55 * min(1, u * 3)) @ qax; loc = loc + Vector((0, -0.1 * min(1, u * 2), 0)); loc.z = max(0.03, loc.z - 1.5 * u * u)
        stg.rotation_quaternion = q; stg.location = loc

def apparatus(t):
    vis = t > T_LIFT + 0.1
    show_after_tear(vis); parts['bulb'].hide_render = t <= T_STAB
    pump = 1.0 if (T_IN < t < T_OUT) else 0.0; bk = math.sin(t * 2 * math.pi * 2.1)
    parts['sac'].scale = SAC0 * (1 + 0.12 * pump * (0.5 + 0.5 * bk) * (1.0 if t > T_TEAR else 0.4))
    for k, sg in (('plateL', -1), ('plateR', 1)):
        e = PLATE0[k].copy(); e.z += 0.12 * pump * bk * sg; parts[k].rotation_euler = e
    for k, sg in (('lancetL', 1), ('lancetLB', 1), ('lancetR', -1), ('lancetRB', -1)):
        parts[k].location = LANC0[k] + Vector((0, 0, 0.006 * pump * bk * sg))
    for i, c in enumerate(TORN):                              # tecido rasgado balança com atraso
        e = TORN0[c.name].copy(); e.x += 0.25 * math.sin(t * 3 + i) * math.exp(-max(0, t - T_TEAR) * 0.8) + 0.05 * math.sin(t * 2.1 + i); c.rotation_euler = e
    sac_glow((0.35 + 0.2 * pump * (0.5 + 0.5 * bk)) * (1.0 if t < T_OUT + 0.4 else 0.4) if t > T_TEAR else 0.0)
    shaft_ven(0.15 * pump * (1.0 if t > T_TEAR else 0.4), -t * 6.0)
    return pump

# ---------------- mão (unha) ----------------
HAND = None
try:
    exec(open(os.path.join(HERE, 'mao.py')).read())
except FileNotFoundError:
    pass

# ---------------- quadro ----------------
LAB = {}
def frame(t):
    _cache.pop('tear', None) if t < T_TEAR else None
    vis = bee_state(t); hide_bee(not vis)
    sting_state(t); apparatus(t)
    if HAND: hand_state(t)
    cut = sstep(T_CUT0, T_CUT1, t) * (1 - sstep(T_CLOSE, T_CLOSE + 1.0, t))
    c = lerp(-1.32, 0.0, cut * cut * (3 - 2 * cut))
    FRONT.hide_render = cut > 0.999; bo.show_render = bo.show_viewport = 0.001 < cut < 0.999
    CUT.scale = (4, 4.0, 2); CUT.location = (0, c - 2.0, 0); CUTY.default_value = c if cut > 0.001 else -9.0
    ven = sstep(T_IN, T_IN + 1.5, t) * 0.15 + sstep(T_PUMP, T_SWELL + 2, t) * 0.85
    venom(1, ven, 0); OB['venom'].hide_render = t < T_IN
    SKN['REDV'].outputs[0].default_value = 0.25 * sstep(4.7, 7.5, t) + 0.75 * sstep(T_SWELL, T_SWELL + 3.5, t)
    SKN['REDR'].outputs[0].default_value = 0.16 + 0.75 * sstep(T_SWELL, T_SWELL + 3.5, t)
    sw = 0.07 * sstep(T_SWELL, T_SWELL + 3.2, t)
    for md in DISP: md.strength = sw
    P, T, fov = cam_at(t)
    cam.location = P; cam.rotation_euler = (T - P).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 12 / math.tan(math.radians(fov / 2))
    cam.data.dof.focus_distance = (T - P).length
    insec = clamp(cut * 1.0); cam.data.dof.aperture_fstop = lerp(2.2, 0.35, insec)
    rim.location = T + Vector((-0.6, 0.7, 0.6)).lerp(Vector((-0.3, -0.15, 0.45)), insec); rim.rotation_euler = (T - rim.location).to_track_quat('-Z', 'Y').to_euler()
    rim.data.size = lerp(0.6, 0.25, insec); rim.data.energy = lerp(2.0, 0.5, insec)
    fil.location = P + Vector((-0.45, 0.1, 0.55)); fil.rotation_euler = (T - fil.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update()
    # rótulos (no máximo 2): posição na tela e opacidade
    labs = []
    a1 = win(t, 12.3, 12.6, 14.4, 14.7)
    if a1 > 0.01:
        cpos = world_to_camera_view(sc, cam, stg.matrix_world @ Vector((0, 0, -0.1))); labs.append(['ferrão', cpos.x + 0.24, 1 - cpos.y, a1])
    a2 = win(t, 20.3, 20.6, 23.4, 23.8)
    if a2 > 0.01:
        o = parts['sac']; vs = [o.matrix_world @ v.co for v in o.data.vertices]; wp = sum(vs, Vector()) / len(vs)
        cpos = world_to_camera_view(sc, cam, wp); labs.append(['saco de veneno', cpos.x + 0.36, 1 - cpos.y - 0.02, a2])
    return labs

if __name__ == '__main__' or True:
    res = os.environ.get('RES', '720x1280').split('x'); sc.render.resolution_x, sc.render.resolution_y = int(res[0]), int(res[1]); sc.render.resolution_percentage = 100
    sc.cycles.samples = int(os.environ.get('SPP', 11)); sc.cycles.seed = 0; sc.cycles.use_animated_seed = False
    if os.environ.get('SIMPL'): sc.render.use_simplify = True; sc.render.simplify_child_particles_render = float(os.environ['SIMPL'])
    OUTA = os.environ.get('OUTA', os.path.join(OUTD, 'anim')); os.makedirs(OUTA, exist_ok=True)
    nf = int(round(DUR * FPS))
    F0, F1, ST = (int(args[0]), int(args[1]), int(args[2])) if len(args) >= 3 else (0, nf, 1)
    if os.environ.get('FRAMES'): fl = [int(x) for x in os.environ['FRAMES'].split(',')]
    else: fl = list(range(F0, min(F1, nf), ST))
    for f in fl:
        out = os.path.join(OUTA, 'f_%04d.png' % f)
        if os.path.exists(out) and not os.environ.get('FORCE'): continue
        t = f / FPS; labs = frame(t)
        json.dump(labs, open(os.path.join(OUTA, 'l_%04d.json' % f), 'w'), ensure_ascii=False)
        if os.environ.get('NORENDER2'): continue
        sc.render.filepath = out; t0 = time.time(); bpy.ops.render.render(write_still=True); print('FR', f, round(time.time() - t0, 1), flush=True)
