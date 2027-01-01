# Bolha no pé - planos externos (gancho, calcanhar, loop final), no padrão do shots1582 da skill.
# Abre renders/set_bolha.blend, keya mocap (CMU 12_02, pés plantados por IK), piscadas, rabo de cavalo com atraso,
# tênis translúcido e câmeras que viajam (sem corte). Salva renders/shots_bolha.blend.
# Run: blender -b renders/set_bolha.blend -P shots_bolha.py -- <out_dir> <samples> <width> <frames|mid|ends|none>
import bpy, math, os, sys, json, random, wave
from mathutils import Vector, Matrix, Euler

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "renders/shots"
SAMPLES = int(argv[1]) if len(argv) > 1 else 16
WIDTH = int(argv[2]) if len(argv) > 2 else 360
FRAMES = argv[3] if len(argv) > 3 else "none"
HERE = os.path.dirname(os.path.dirname(os.path.abspath(bpy.data.filepath)))
sys.path.insert(0, HERE); import mocap as M
OUT = os.path.join(HERE, OUT)
bpy.context.preferences.edit.keyframe_new_interpolation_type = "CONSTANT"
sc = bpy.context.scene; FPS = 30
with wave.open(os.path.join(HERE, "voice", "vo.wav")) as w: DUR = w.getnframes() / w.getframerate() + 0.6
N = int(math.ceil(DUR * FPS)); sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
rnd = random.Random(3)
def F(t): return int(round(t * FPS)) + 1
def upd(): bpy.context.view_layer.update()
def smooth(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)

# ================================================================ planos externos (o corte por dentro é outro mundo: corte_bolha.py)
SHOT = {"gancho": (F(0.0), F(3.77) - 1), "calc": (F(3.77), F(7.25)), "loop": (F(31.9), N)}
WALK_SPEED = 1.0           # velocidade real da captura (nada de câmera lenta)

arm = bpy.data.objects["Moca_rig"]; body = bpy.data.objects["Moca_body"]
arm.animation_data_clear(); arm.location = (0, 0, 0); arm.rotation_euler = (0, 0, 0); upd()
for pb in arm.pose.bones:
    pb.rotation_mode = "QUATERNION"; pb.keyframe_insert("rotation_quaternion", frame=1); pb.keyframe_insert("location", frame=1)

# meia: a borda de cima saía serrilhada (seguia as faces do corpo); nivela a borda numa altura só
import bmesh
_so = bpy.data.objects["Moca_Meia"]; _bm = bmesh.new(); _bm.from_mesh(_so.data)
for _v in _bm.verts:
    if _v.is_boundary and _v.co.z > 0.085: _v.co.z = 0.1
    elif _v.is_boundary: _v.co.z = 0.0665
_bm.to_mesh(_so.data); _bm.free(); _so.data.update()
# boca do tênis: a borda vinha em degraus do remesh; nivela a altura e alisa a linha ao longo do laço
for _tn in ("Moca_TenisL", "Moca_TenisR"):
    _o = bpy.data.objects[_tn]; _bm = bmesh.new(); _bm.from_mesh(_o.data)
    _bd = [v for v in _bm.verts if v.is_boundary]
    _zm = sorted(v.co.z for v in _bd)[len(_bd) // 2]
    for _it in range(12):
        _new = {}
        for v in _bd:
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2: _new[v] = (v.co * 0.4 + nb[0].co * 0.3 + nb[1].co * 0.3)
        for v, c in _new.items(): v.co.x, v.co.y = c.x, c.y; v.co.z = _zm * 0.5 + c.z * 0.5
    _bm.to_mesh(_o.data); _bm.free(); _o.data.update()
walk = M.load_bvh(os.path.join(HERE, "mocap", "walk_long.bvh"))
START = (-3.6, 0.25)
# velocidade REAL (1,0): em câmera lenta o andar flutuava. O clipe 12_02 tem 5,6 s; para cobrir 0-7,25 s ele é emendado
# em si mesmo num ponto do passo com a mesma pose (3,41 s ~ 4,73 s, um ciclo de 1,32 s; diferença ~5 mm por articulação).
SEAM_A, SEAM_B = 3.41, 4.73
def root_xy(f):
    sc.frame_set(f); p = arm.matrix_world @ arm.pose.bones["root"].head; return Vector((p.x, p.y))
# sola do tênis (pontos de baixo, no espaço da armadura, pose de repouso): cada pé encosta a sola de verdade no chão
arm.location.z = 0.0; upd()
_AWi = arm.matrix_world.inverted()
SOLE = {}
for _sd in ("L", "R"):
    _o = bpy.data.objects["Moca_Tenis" + _sd]
    _pts = [_AWi @ (_o.matrix_world @ v.co) for v in _o.data.vertices]
    _z0 = min(q.z for q in _pts)
    SOLE[_sd] = [q for q in _pts if q.z < _z0 + 0.02]
# calibra: a malha avaliada (modificadores) fica mais baixa que a malha crua
arm.data.pose_position = "REST"; upd(); _dg = bpy.context.evaluated_depsgraph_get(); _cal = []
for _sd in ("L", "R"):
    _o = bpy.data.objects["Moca_Tenis" + _sd]; _e = _o.evaluated_get(_dg); _m = _e.to_mesh()
    _ze = min((_AWi @ (_o.matrix_world @ v.co)).z for v in _m.vertices); _e.to_mesh_clear()
    _cal.append(_ze - min(q.z for q in SOLE[_sd]))
arm.data.pose_position = "POSE"; upd()
GROUND_A = (_AWi @ Vector((0, 0, -0.0075))).z - sum(_cal) / 2
print("CAL mm", [round(c * 1000, 2) for c in _cal])
print("SOLE pts", {k: len(v) for k, v in SOLE.items()}, "ground_a", round(GROUND_A, 4))
def stance_xy(f):
    sc.frame_set(f); best = None
    for _sd in ("L", "R"):
        Mf = arm.matrix_world @ arm.pose.bones["foot." + _sd].matrix @ arm.data.bones["foot." + _sd].matrix_local.inverted()
        z = min((Mf @ q).z for q in SOLE[_sd][::8])
        if best is None or z < best[0]: best = (z, Mf.to_translation())
    return Vector((best[1].x, best[1].y))
def seg(f0, n, src, start):
    M.apply(arm, walk, frame_start=f0, frames=n, fps=FPS, start=start, heading=(1.0, 0.0), speed=WALK_SPEED, src_from=src, plant=True, sole=SOLE, ground=GROUND_A)
f0, _ = SHOT["gancho"]; f1 = SHOT["calc"][1]
pieces = []; f = f0; src = 0.05
while f <= f1:
    n = min(f1 - f + 1, int((SEAM_B - src) * FPS) + 1)       # até o ponto da emenda (inclui 1 quadro a mais para casar a posição)
    pieces.append((f, n, src)); nf = f + n - 1
    src = SEAM_A - ((src + (n - 1) / FPS) - SEAM_B); f = nf
    if f >= f1: break
OVL = 8                                                          # emendas: 8 quadros de sobreposição com fusão suave das poses
def bone_curves():
    cb = arm.animation_data.action.layers[0].strips[0].channelbag(arm.animation_data.action_slot)
    G = {}
    for fc in cb.fcurves:
        if fc.data_path.startswith("pose.bones"): G.setdefault((fc.data_path, ), []).append(fc)
    return G
def snap(fr):
    G = bone_curves(); return {k: {f: [fc.evaluate(f) for fc in sorted(v, key=lambda c: c.array_index)] for f in fr} for k, v in G.items()}
def put(fc_list, f, vals):
    for fc, v in zip(sorted(fc_list, key=lambda c: c.array_index), vals):
        for kp in fc.keyframe_points:
            if abs(kp.co.x - f) < 0.01: kp.co.y = v; kp.handle_left.y = v; kp.handle_right.y = v; break
for k, (fa, n, sr) in enumerate(pieces):
    if k == 0: seg(fa, n, sr, START); continue
    fs = fa - OVL; fm = fa - OVL // 2; ss = sr - OVL / FPS
    want = stance_xy(fm)                                         # onde a peça anterior deixou o PÉ DE APOIO (não a raiz)
    old = snap(range(fs, fa + 1))
    seg(fs, n + OVL, ss, START); got = stance_xy(fm)
    seg(fs, n + OVL, ss, tuple(Vector(START) + (want - got)))
    G = bone_curves()
    for i, f in enumerate(range(fs, fa + 1)):
        u = i / OVL; w = u * u * (3 - 2 * u)                     # 0 = peça antiga, 1 = peça nova (smoothstep)
        for key, fcs in G.items():
            if key not in old: continue
            a0 = old[key][f]; b0 = [fc.evaluate(f) for fc in sorted(fcs, key=lambda c: c.array_index)]
            if len(a0) == 4 and sum(x * y for x, y in zip(a0, b0)) < 0: b0 = [-x for x in b0]
            v = [x + (y - x) * w for x, y in zip(a0, b0)]
            if len(v) == 4:
                L = sum(x * x for x in v) ** 0.5; v = [x / L for x in v]
            put(fcs, f, v)
# nas janelas de fusão, se a sola afundar, o corpo sobe só o necessário (curva suave)
_dg = bpy.context.evaluated_depsgraph_get()
def sole_low(f):
    sc.frame_set(f); zm = 9.0
    for _sd in ("L", "R"):
        o = bpy.data.objects["Moca_Tenis" + _sd]; e = o.evaluated_get(_dg); m = e.to_mesh(); W = o.matrix_world
        zm = min(zm, min((W @ v.co).z for v in m.vertices)); e.to_mesh_clear()
    return zm
FIXF = {}
for k, (fa, n, sr) in enumerate(pieces):
    if k == 0: continue
    for f in range(fa - OVL - 2, fa + 3):
        d = -0.0075 - sole_low(f)
        FIXF[f] = max(0.0, d)
FRALL = list(range(SHOT["gancho"][0], SHOT["calc"][1] + 1))
for f in FRALL:
    arm.location.z = FIXF.get(f, 0.0); arm.keyframe_insert("location", index=2, frame=f)
arm.location.z = 0.0; arm.keyframe_insert("location", index=2, frame=SHOT["loop"][0])
print("FIX mm", {f: round(v * 1000, 1) for f, v in FIXF.items() if v > 0})
print("EMENDAS", pieces)
a, b = SHOT["loop"]          # o loop final repete o começo da caminhada no mesmo lugar: a última imagem conversa com a primeira
seg(a, b - a + 1, 0.05, START)

# contato com o chão resolvido dentro do retarget (sola do tênis), sem mexer no quadril quadro a quadro

# ================================================================ rosto: neutro calmo + piscadas a cada 2-4 s (com easing)
face = [body] + [o for o in bpy.data.objects if o.name.startswith("Human.") and o.type == "MESH" and o.data.shape_keys]
t = 1.2
while t < DUR - 0.3:
    f = F(t)
    for ob in face:
        kb = ob.data.shape_keys.key_blocks
        for side in ("Left", "Right"):
            k = kb.get("!ex-eyeBlink" + side)
            if not k: continue
            for df, v in ((0, 0.0), (2, 1.0), (4, 1.0), (7, 0.0)):
                k.value = v; k.keyframe_insert("value", frame=f + df)
    t += rnd.uniform(2.4, 3.8)

# ================================================================ rabo de cavalo: mola amortecida presa no elástico (atraso + follow-through)
tail = bpy.data.objects["Moca_Ponytail"]; ela = bpy.data.objects["Moca_Elastico"]
sc.frame_set(1); upd()
piv = bpy.data.objects.new("Moca_PonytailPivo", None); sc.collection.objects.link(piv)
piv.location = ela.matrix_world.translation
mw = piv.matrix_world.copy(); piv.parent = arm; piv.parent_type = "BONE"; piv.parent_bone = "head"; upd(); piv.matrix_world = mw
for o in (tail,):
    mw = o.matrix_world.copy(); o.parent = piv; o.parent_type = "OBJECT"; upd(); o.matrix_world = mw
piv.rotation_mode = "XYZ"; base_rot = piv.rotation_euler.copy()
th = Vector((0, 0)); om = Vector((0, 0)); prev = None; prev_v = Vector((0, 0, 0))
for f in range(1, N + 1):
    sc.frame_set(f)
    hp = arm.matrix_world @ arm.pose.bones["head"].head
    v = (hp - prev) * FPS if prev is not None else Vector((0, 0, 0))
    acc = (v - prev_v) * FPS if prev is not None else Vector((0, 0, 0))
    if (v - prev_v).length > 2.0: acc = Vector((0, 0, 0))          # pulo de plano (loop): não chicotear
    prev, prev_v = hp.copy(), v
    hm = (arm.matrix_world @ arm.pose.bones["head"].matrix).to_3x3()
    al = hm.inverted() @ acc                                          # aceleração no espaço da cabeça
    for i, comp in enumerate((al.x, al.z)):
        k_, c_ = 55.0, 6.5
        a_ = -k_ * th[i] - c_ * om[i] - comp * 0.9
        om[i] += a_ / FPS; th[i] += om[i] / FPS
        th[i] = max(-0.35, min(0.35, th[i]))
    piv.rotation_euler = (base_rot.x + th[1], base_rot.y, base_rot.z + th[0])
    piv.keyframe_insert("rotation_euler", frame=f)

# ================================================================ tênis translúcido ("vidro") + calcanhar avermelhado do atrito
TEN = bpy.data.materials["TenisCabedal"]; vn = TEN.node_tree.nodes["vidro"].outputs[0]
for f, v in ((1, 0.0), (F(2.3), 0.0), (F(3.1), 1.0), (SHOT["loop"][0], 1.0), (F(33.0), 1.0), (F(33.9), 0.0)):
    vn.default_value = v; vn.keyframe_insert("default_value", frame=f)
TEN.blend_method = "BLEND" if hasattr(TEN, "blend_method") else None
try: TEN.surface_render_method = "BLENDED"
except Exception: pass
P = [body.matrix_world @ v.co for v in body.data.vertices]
fl = body.data.attributes["flush"]; vals = [0.0] * len(P); fl.data.foreach_get("value", vals)
for side in ("L", "R"):
    fx = (arm.matrix_world @ arm.pose.bones["foot." + side].head)
for i, p in enumerate(P):
    if 0.0 < p.z < 0.075 and p.y > 0.03:                               # calcanhar (personagem olha para -Y no repouso)
        vals[i] = max(vals[i], 0.9 * smooth((p.y - 0.03) / 0.03) * smooth((0.075 - p.z) / 0.03))
fl.data.foreach_set("value", vals)

# ================================================================ curvas: Bezier (easing) em ossos, rabo, tênis; piscadas idem
def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    act = ad.action
    try: return list(act.fcurves)
    except AttributeError:
        out = []
        for lay in act.layers:
            for st in lay.strips:
                for cb in st.channelbags: out += list(cb.fcurves)
        return out
def ease(idb, interp="BEZIER"):
    for fc in fcurves(idb):
        for kp in fc.keyframe_points: kp.interpolation = interp
for ob in face: ease(ob.data.shape_keys)
ease(TEN.node_tree)
ease(piv)
# mocap: keys por frame -> BEZIER entre frames; no corte do loop, CONSTANT no frame anterior (sem flutuar entre planos)
for fc in fcurves(arm):
    for kp in fc.keyframe_points:
        kp.interpolation = "CONSTANT" if int(kp.co.x) in (SHOT["calc"][1], SHOT["calc"][1] + 1) else "BEZIER"

# ================================================================ câmeras: viajam, sem corte; foco no calcanhar
cam = bpy.data.objects["Cam"]; cd = cam.data; cam.animation_data_clear(); cd.animation_data_clear(); cam.rotation_mode = "XYZ"
def look(loc, tgt): return (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
PEL, HEEL = {}, {}
for f in range(1, N + 1):
    sc.frame_set(f)
    PEL[f] = arm.matrix_world @ arm.pose.bones["root"].head
    HEEL[f] = arm.matrix_world @ arm.pose.bones["foot.R"].head
def avg(D, f, w=19):
    ks = [k for k in range(f - w, f + w + 1) if k in D and k >= 1]
    # média só dentro do mesmo plano
    sh = [s for s in SHOT.values() if s[0] <= f <= s[1]]
    if sh: ks = [k for k in ks if sh[0][0] <= k <= sh[0][1]]
    return sum((D[k] for k in ks), Vector()) / len(ks)
def heel_tgt(f):
    h = avg(HEEL, f); return Vector((h.x - 0.06, h.y + 0.01, 0.045))
def pel_tgt(f):
    p = avg(PEL, f, 25); return Vector((p.x, p.y, p.z + 0.1))
MED = Vector((-2.1, -1.9, 0.5)); CLOSE = Vector((-0.42, -0.5, 0.1)); MACRO = Vector((-0.3, -0.36, 0.05))
def key_cam(f, loc, tgt, lens, fstop, focus):
    cam.location = loc; cam.rotation_euler = look(loc, tgt); cd.lens = lens
    cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop; cd.dof.focus_distance = (focus - loc).length
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f); cd.keyframe_insert("lens", frame=f)
    cd.dof.keyframe_insert("aperture_fstop", frame=f); cd.dof.keyframe_insert("focus_distance", frame=f); cd.dof.keyframe_insert("use_dof", frame=f)
a, b = SHOT["gancho"]
for f in range(a, b + 1):
    u = smooth((f - a - 15) / (b - a - 15))                           # 0,5 s acompanhando, depois grua até o calcanhar
    pt, ht = pel_tgt(f), heel_tgt(f)
    loc = (pt + MED).lerp(ht + CLOSE, u); tgt = pt.lerp(ht, smooth(u * 1.15))
    key_cam(f, loc, tgt, 32 + 13 * u, 5.6 - 1.6 * u, tgt)
a, b = SHOT["calc"]
def heel_live(f):
    h = avg(HEEL, f, 4); return Vector((h.x - 0.06, h.y + 0.01, 0.045 + 0.6 * max(0.0, h.z - 0.075)))
CALC_END = Vector((-0.36, -0.66, 0.07))
for f in range(a, b + 1):
    u = smooth((f - a) / (b - a))
    base = heel_tgt(f)                                                # média de uma passada: a câmera não chacoalha
    tgt = base.lerp(heel_live(f), 0.7 * smooth(u * 3))                # o olhar segue o calcanhar de verdade, inclusive quando sobe
    loc = base + CLOSE.lerp(CALC_END, u)
    key_cam(f, loc, tgt, 45 + 5 * u, 4.0 - 0.6 * u, tgt)
a, b = SHOT["loop"]
for f in range(a, b + 1):
    u = smooth((f - a - 8) / (b - a - 8)); pt, ht = pel_tgt(f), heel_tgt(f)
    loc = (ht + CALC_END.lerp(CLOSE, smooth(u * 3))).lerp(pt + MED, u); tgt = ht.lerp(pt, smooth(u * 1.1))
    key_cam(f, loc, tgt, 45 - 13 * u, 4.0 + 1.6 * u, tgt)
ease(cam, "LINEAR"); ease(cd, "LINEAR")

# ================================================================ render
r = sc.render; r.engine = "CYCLES"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
r.resolution_x = WIDTH; r.resolution_y = int(WIDTH * 16 / 9) // 2 * 2; r.resolution_percentage = 100
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "renders", "shots_bolha.blend"))
json.dump({n: list(v) for n, v in SHOT.items()}, open(os.path.join(HERE, "voice", "shots.json"), "w"))
if FRAMES != "none":
    os.makedirs(OUT, exist_ok=True)
    if FRAMES == "mid": fl_ = [(n, (a + b) // 2) for n, (a, b) in SHOT.items()]
    elif FRAMES == "ends": fl_ = [(n + s, f) for n, (a, b) in SHOT.items() for s, f in (("_a", a + 2), ("_b", b - 2))]
    else: fl_ = [(f"f{int(x):04d}", int(x)) for x in FRAMES.split(",")]
    for nm, f in fl_:
        sc.frame_set(f); r.filepath = os.path.join(OUT, nm + ".png"); bpy.ops.render.render(write_still=True); print("RENDERED", nm, f)

# PÓS-PROCESSO (19/12/2026): depois deste script, rodar armfix.py para abrir os braços a partir do ombro
# (12° nos dois lados + 3,5° extra no esquerdo), senão a mão entra no quadril/short:
#   blender -b renders/shots_bolha.blend -P armfix.py -- renders/shots_bolha.blend 12 ex.json
# ex.json = {"L": {"<quadro>": 3.5, ...}} para os quadros 1-219 e 958-1035. Conferir com handcheck.py (0 mm em todos).
