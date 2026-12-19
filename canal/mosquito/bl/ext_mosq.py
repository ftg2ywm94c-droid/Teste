# Mosquito - parte de fora (cenas 1, 2 e 8): macro no antebraço, sala desfocada. Blender 5.2, Cycles.
# Tudo posicionado por quadro em Python (sem keyframes) e renderizado no mesmo processo.
# Uso: blender -b renders/set_mosq.blend -P ext_mosq.py -- <pasta_saida> <amostras> <largura> <quadros "a-b,c-d"> [passo]
import bpy, sys, os, math
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
A = sys.argv[sys.argv.index("--") + 1:]
OUTD, SPP, WID, FR = A[0], int(A[1]), int(A[2]), A[3]; STEP = int(A[4]) if len(A) > 4 else 1
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [os.path.join(OUTD, "_x"), str(SPP), str(WID), "none"]
exec(open(os.path.join(HERE, "test_frames.py")).read())
FPS = 30
def sm1(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def rt(t, a, b): return sm1((t - a) / (b - a))
def catmull(keys, t):
    """keys: [(t, Vector)], Catmull-Rom (passa pelos pontos, velocidade contínua, sem trechos retos)"""
    if t <= keys[0][0]: return keys[0][1].copy()
    if t >= keys[-1][0]: return keys[-1][1].copy()
    for i in range(len(keys) - 1):
        if keys[i][0] <= t <= keys[i + 1][0]: break
    t0, p1 = keys[i]; t1, p2 = keys[i + 1]
    p0 = keys[i - 1][1] if i > 0 else p1 - (p2 - p1); p3 = keys[i + 2][1] if i + 2 < len(keys) else p2 + (p2 - p1)
    u = (t - t0) / (t1 - t0); u2 = u * u; u3 = u2 * u
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3)

# ---------------- base local no ponto da picada
place_on_skin(-12.0); upd()
C0 = root.matrix_world.translation.copy()                  # corpo pousado
TOUCH = prob.rotation_euler.y                              # ângulo da tromba encostando na pele
F_, N_, S_ = fwd, nrm, side
def L(f, n, s): return C0 + F_ * f + N_ * n + S_ * s       # metros no espaço local (f = para a mão, n = para fora da pele, s = lado de fora)

# ---------------- ovários com os ovinhos (aparecem pela parede esticada quando a barriga enche)
EGG = bpy.data.materials.new("Ovinho"); EGG.use_nodes = True; bs = EGG.node_tree.nodes["Principled BSDF"]
bs.inputs["Base Color"].default_value = (0.92, 0.86, 0.7, 1); bs.inputs["Roughness"].default_value = 0.4
bs.inputs["Subsurface Weight"].default_value = 0.5; bs.inputs["Subsurface Scale"].default_value = 0.02
EGGS = []
import random as _r
_rg = _r.Random(3)
for sd in (-1, 1):
    for k in range(26):
        x = -1.5 - 1.0 * _rg.random(); y = sd * (0.2 + 0.1 * _rg.random()); z = -0.3 + 0.12 * (_rg.random() - 0.5)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.045, location=(x, y, z))
        o = bpy.context.active_object; o.scale = (1.9, 0.8, 0.8); o.data.materials.append(EGG); o.parent = body
        o.matrix_parent_inverse.identity(); o.location = (x, y, z); EGGS.append(o)
AM = abd.data.materials[0]; ABS = [n for n in AM.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0]
TRN = ABS.inputs["Transmission Weight"].links[0].from_node
def eggs_show(v):
    for o in EGGS: o.hide_render = v < 0.05
    TRN.inputs[1].default_value = 0.15 + 0.6 * v                       # parede esticada deixa ver os ovinhos
    ABS.inputs["Subsurface Scale"].default_value = 0.4 * (1 - 0.7 * v)
    if not ABS.inputs["Alpha"].is_linked: ABS.inputs["Alpha"].default_value = 1.0 - 0.28 * v

# ---------------- voo do gancho: passa colado na câmera (o ouvido), faz arcos, desacelera e pousa
LAND_T = 2.30
FLY = None                                                  # definido depois da câmera (posições na tela da câmera)
def fly_pos(t):
    p = catmull(FLY, t); bob = 0.0006 * math.sin(t * 2 * math.pi * 3.1) * (1 - rt(t, 1.9, LAND_T))   # sobe e desce batendo asa
    return p + N_ * bob
def fly_head(t):
    v = fly_pos(t + 0.02) - fly_pos(t - 0.02); v = v - N_ * v.dot(N_)
    h = v.normalized() if v.length > 1e-6 else F_
    w = rt(t, 1.5, 2.15); return (h * (1 - w) + F_ * w).normalized()

# ---------------- câmera: chaves (t, posição, alvo, lente, f-stop) ligadas por Catmull-Rom
def cam_E(back=0.0, up=0.0):
    tg = (L(-0.007, 0.0065, 0) + C0) * 0.5 + N_ * 0.001
    return tg + S_ * (0.038 + back) - F_ * (0.024 + back * 0.6) + N_ * (0.006 + up), tg
def cam_B(k=1.0):
    c = C0; return c + S_ * 0.024 * k + N_ * 0.011 * k - F_ * 0.008 * k, c + N_ * 0.0008 + F_ * 0.001
def cam_head(k=1.0):
    hp = head.matrix_world.translation; tip = C0 + F_ * 0.0028
    tg = hp.lerp(tip, 0.5); return tg + S_ * 0.021 * k + N_ * 0.005 * k - F_ * 0.007 * k, tg
def cam_C(k=1.0):
    ab = body.matrix_world @ Vector((-1.9, 0, -0.35))
    return ab + S_ * 0.024 * k + N_ * 0.006 * k - F_ * 0.004 * k, ab + N_ * 0.0006 + F_ * 0.0022
def cam_keys(t):
    if t < 6.5:
        e0 = cam_E(0.022, 0.004); e1 = cam_E(0.0); b0 = cam_B(1.15); hd = cam_head(1.0)
        K = [(0.0, e0), (2.3, e1), (3.65, b0), (5.9, hd)]
        lens = 50 + 10 * rt(t, 2.3, 3.65) + 15 * rt(t, 3.65, 5.9)
    else:
        c0 = cam_C(1.0); e1 = cam_E(0.004, 0.001); e2 = cam_E(0.018, 0.004)
        K = [(26.2, c0), (28.4, cam_C(1.25)), (30.2, e1), (32.2, e2)]
        lens = 60 - 10 * rt(t, 28.4, 30.2)
    loc = catmull([(a, b[0]) for a, b in K], t); tgt = catmull([(a, b[1]) for a, b in K], t)
    return loc, tgt, lens
def scr(tc, d, x, y):
    loc, tgt, _ = cam_keys(tc); fw = (tgt - loc).normalized(); rg = fw.cross(N_).normalized(); up = rg.cross(fw)
    return loc + fw * d + rg * x + up * y
FLY = [(0.00, scr(0.0, 0.014, -0.003, 0.0015)), (0.40, scr(0.4, 0.030, 0.007, 0.004)), (0.85, scr(0.85, 0.045, -0.006, 0.006)),
       (1.35, scr(1.35, 0.052, 0.005, 0.003)), (1.80, L(-0.004, 0.008, 0.002)), (2.10, L(-0.0005, 0.0035, 0.0002)), (LAND_T, L(0, 0.0012, 0))]
def camera(t):
    loc, tgt, lens = cam_keys(t)
    if t < 6.5:
        fp = fly_pos(min(t, LAND_T)); fz = C0 + F_ * 0.002
        focus = (loc + (tgt - loc) * 0.9).lerp(fp, rt(t, 0.7, 1.3)) if t < LAND_T else fz     # passa desfocado colado na lente
    else:
        focus = root.matrix_world.translation
    drift = (S_ * math.sin(t * 0.9) + N_ * math.sin(t * 0.7 + 1)) * 0.0004        # deriva suave, sem tremor
    cam.location = loc + drift; cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens
    cd.dof.use_dof = True; cd.dof.focus_distance = (focus - cam.location).length; cd.dof.aperture_fstop = 22 if t < 3.0 or t > 29.5 else 32

def landed(lift, pitch, prob_raise_deg):
    place_on_skin(pitch, lift)
    prob.rotation_euler = (0, TOUCH - math.radians(prob_raise_deg), 0)

def update(t):
    if t < LAND_T - 0.25:                                  # em voo
        fly(fly_pos(t), fly_head(t), t); prob.rotation_euler = (0, TOUCH - math.radians(30), 0); cheio(0.0); eggs_show(0)
    elif t < 6.5:
        u = rt(t, LAND_T - 0.25, LAND_T)
        if t < LAND_T:                                     # antecipação: pernas esticam para a pele enquanto ainda voa
            p = fly_pos(t); lift = (p - C0).dot(N_)
            wing_blur(False); landed(max(0.0, lift), -12.0 + 6 * (1 - u), 30)
            wing_blur(True)
        else:                                              # assenta e balança (follow-through), asas param e deitam
            s = t - LAND_T
            lift = -0.00025 * math.exp(-s * 7) * math.cos(s * 22)
            pitch = -12.0 - 2.2 * math.sin(math.pi * rt(t, 3.9, 4.5)) - 2.0 * math.sin(math.pi * rt(t, 4.8, 5.4))   # cabeça faz pressão
            raise_ = 30 * (1 - rt(t, 2.45, 3.0))           # tromba desce até encostar aos ~3 s
            wing_blur(False); landed(lift, pitch, raise_)
        cheio(0.0); eggs_show(0)
    else:                                                  # cena 8: barriga cheia, recolhe, agacha e decola pesada
        v = 0.72 + 0.28 * rt(t, 26.2, 29.0); cheio(v); eggs_show(rt(t, 26.6, 28.2))
        TO = 31.05
        if t < TO:
            raise_ = 32 * rt(t, 30.2, 30.75)                                    # recolhe as agulhas, a capa volta reta
            squat = -0.0003 * math.sin(math.pi * 0.5 * rt(t, 30.7, TO))         # agacha (antecipação)
            wing_blur(False); landed(squat, -16.0, raise_)
            if t > 30.8: wing_blur(True)
        else:
            s = t - TO
            up = 0.0045 * s - 0.0014 * math.sin(math.pi * min(1.0, s / 0.35)) + 0.022 * s * s   # sobe, afunda um pouco (pesada) e acelera
            pos = C0 + N_ * max(0.0, up) + F_ * (0.006 * s + 0.012 * s * s) + S_ * 0.004 * s * s
            fly(pos, F_, t); prob.rotation_euler = (0, TOUCH - math.radians(32), 0)
    camera(t)

sc.render.image_settings.file_format = "PNG"
os.makedirs(OUTD, exist_ok=True)
fl = []
for part in FR.split(","):
    a_, b_ = [int(v) for v in part.split("-")]; fl += list(range(a_, b_ + 1, STEP))
for f in fl:
    p = os.path.join(OUTD, "f_%04d.png" % f)
    if os.path.exists(p): continue
    t = (f - 1) / FPS
    update(t); upd()
    sc.render.filepath = p; bpy.ops.render.render(write_still=True); print("EXT", f, flush=True)
