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
WALK_SPEED = 0.765         # passeio tranquilo; 12_02 dura 5,6 s -> cobre 0 a 7,2 s sem emenda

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
f0, _ = SHOT["gancho"]; f1 = SHOT["calc"][1]
M.apply(arm, walk, frame_start=f0, frames=f1 - f0 + 1, fps=FPS, start=START, heading=(1.0, 0.0), speed=WALK_SPEED, src_from=0.05, plant=True)
a, b = SHOT["loop"]          # o loop final repete o começo da caminhada no mesmo lugar: a última imagem conversa com a primeira
M.apply(arm, walk, frame_start=a, frames=b - a + 1, fps=FPS, start=START, heading=(1.0, 0.0), speed=WALK_SPEED, src_from=0.05, plant=True)

arm.location.z = 0.0042; upd()     # a sola apoiada afundava ~4 mm na calçada: agora encosta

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
