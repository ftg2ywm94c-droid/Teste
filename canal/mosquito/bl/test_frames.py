# Quadros de teste do mosquito na sala: -- out spp width [A,B,C]
import bpy, sys, os, math
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import mosq_model as MM
a = sys.argv[sys.argv.index("--") + 1:]; out, spp, W = a[0], int(a[1]), int(a[2]); which = a[3].split(",") if len(a) > 3 else ["A", "B", "C"]
sc = bpy.context.scene
def upd(): bpy.context.view_layer.update()
SCALE = 0.0015                                       # mosquito 1,5x o tamanho real (leitura no celular)
root, body, head, prob, abd, LEGS, WINGS = MM.build(); root.scale = (SCALE,) * 3
MM.pose_rest(LEGS); MM.wings_rest(WINGS); upd()
skin = bpy.data.objects["Moca_body"]
dg = bpy.context.evaluated_depsgraph_get()
def skin_hit(p_world, d=Vector((0, 0, -1))):
    e = skin.evaluated_get(dg); Mi = skin.matrix_world.inverted()
    ok, loc, nrm, idx = e.ray_cast(Mi @ (p_world - d * 0.03), (Mi.to_3x3() @ d).normalized())
    if not ok: return None, None
    return skin.matrix_world @ loc, (skin.matrix_world.to_3x3().inverted().transposed() @ nrm).normalized()
arm = bpy.data.objects["Moca_rig"]; P = arm.pose.bones
SK = skin.data.materials[0]; nt = SK.node_tree; N = nt.nodes; Lk = nt.links.new
bsk = [n for n in N if n.type == "BSDF_PRINCIPLED"][0]; oldn = bsk.inputs["Normal"].links[0].from_socket if bsk.inputs["Normal"].is_linked else None
tc = N.new("ShaderNodeTexCoord"); vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 2600.0; Lk(tc.outputs["Object"], vo.inputs["Vector"])
vo2 = N.new("ShaderNodeTexVoronoi"); vo2.feature = "DISTANCE_TO_EDGE"; vo2.inputs["Scale"].default_value = 420.0; Lk(tc.outputs["Object"], vo2.inputs["Vector"])
mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY_ADD"; Lk(vo.outputs["Distance"], mm.inputs[0]); mm.inputs[1].default_value = 0.5
mc = N.new("ShaderNodeMath"); mc.operation = "MINIMUM"; Lk(vo2.outputs["Distance"], mc.inputs[0]); mc.inputs[1].default_value = 0.08
mc2 = N.new("ShaderNodeMath"); mc2.operation = "MULTIPLY"; Lk(mc.outputs[0], mc2.inputs[0]); mc2.inputs[1].default_value = 2.0
Lk(mc2.outputs[0], mm.inputs[2])
bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.0003
Lk(mm.outputs[0], bp.inputs["Height"])
if oldn: Lk(oldn, bp.inputs["Normal"])
Lk(bp.outputs["Normal"], bsk.inputs["Normal"])
el = arm.matrix_world @ P["lowerarm01.L"].head; wr = arm.matrix_world @ P["wrist.L"].head
SITE = el.lerp(wr, 0.55); hit, nrm = skin_hit(SITE + Vector((0, 0, 0.05)))
print("SITE", hit, nrm)
fwd = (wr - el); fwd = (fwd - nrm * fwd.dot(nrm)).normalized()          # mosquito olha para a mão
import random
rnd = random.Random(4); e = skin.evaluated_get(dg); me = e.to_mesh(); Mw = skin.matrix_world
cand = [(Mw @ p.center, (Mw.to_3x3() @ p.normal).normalized(), p.area) for p in me.polygons if (Mw @ p.center - hit).length < 0.05]
strands = []
for _ in range(2600):
    c, n_, ar = rnd.choice(cand)
    if n_.dot(nrm) < 0.2: continue
    j = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * 0.004; b = c + (j - n_ * j.dot(n_))
    hh, nn = skin_hit(b + n_ * 0.01, -n_)
    if not hh: continue
    d = (fwd * 0.9 + nn * 0.35 + Vector((rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), 0))).normalized(); Lh = rnd.uniform(0.0012, 0.0028)
    strands.append([tuple(hh - nn * 0.00005), tuple(hh + d * Lh * 0.5 + nn * Lh * 0.05), tuple(hh + (d - nn * 0.25).normalized() * Lh)])
e.to_mesh_clear()
hc = bpy.data.hair_curves.new("PelinhosBraco"); hc.add_curves([3] * len(strands))
hc.position_data.foreach_set("vector", [x for st in strands for p in st for x in p])
rad = hc.attributes.get("radius") or hc.attributes.new("radius", "FLOAT", "POINT"); rad.data.foreach_set("value", [r for _ in strands for r in (0.000012, 0.000008, 0.000003)])
hmat = MM.hair_mat("PelinhoPele", 0.35, 0.5, 0.4); hc.materials.append(hmat)
pel = bpy.data.objects.new("PelinhosBraco", hc); sc.collection.objects.link(pel)
print("PELINHOS", len(strands))
def place_on_skin(pitch_deg=-12.0, lift=0.0):
    """corpo apoiado: Z local = normal da pele, X local = para a mão; pernas por IK até a pele; tromba até a pele."""
    x = fwd; z = nrm; y = z.cross(x)
    R = Matrix((x, y, z)).transposed().to_4x4()
    root.matrix_world = Matrix.Translation(hit + nrm * (1.15 * SCALE + lift)) @ R @ Matrix.Diagonal((SCALE,) * 3 + (1,))
    body.rotation_euler = (0, math.radians(-pitch_deg), 0); upd()
    Bw = body.matrix_world; Bi = Bw.inverted()
    for key, chain in LEGS.items():
        nm, sd = key[0], key[1]; s = 1 if sd == "L" else -1
        (lx, ly, lz), yw, pt, cu = MM.REST[nm]
        if pt > 0:                                   # traseiras levantadas
            MM.solve_leg(chain, Vector((lx, s * ly, MM.ZG + lz)), MM.yaw_dir(s * yw, pt), cu); continue
        guess = Bw @ Vector((lx + 0.9, s * (ly + 0.9), 0))
        h, n_ = skin_hit(guess + nrm * 0.004, -nrm)
        zg = (Bi @ h).z if h else MM.ZG
        for _it in range(3):
            MM.solve_leg(chain, Vector((lx, s * ly, zg + lz)), MM.yaw_dir(s * yw, pt), cu, zg=zg); upd()
            tip = chain[-1].matrix_world.translation; h2, _n2 = skin_hit(tip + nrm * 0.004, -nrm)
            if not h2: break
            err = (tip - h2).dot(nrm) / SCALE
            if abs(err) < 0.02: break
            zg -= err
    upd()
    # tromba: desce até a ponta tocar a pele
    lo, hi = -10.0, 70.0
    for _ in range(18):
        mid = (lo + hi) / 2; prob.rotation_euler = (0, math.radians(mid), 0); upd()
        tip = prob.matrix_world @ Vector((2.0, 0, -0.1))
        hh, _n = skin_hit(tip + nrm * 0.003, -nrm)
        dist = (tip - hh).dot(nrm) if hh else 1
        if dist > 0: lo = mid
        else: hi = mid
    print("TROMBA graus", round(mid, 1))
def fly(pos, heading, t):
    """em voo: asas abertas em borrão, pernas penduradas para trás."""
    x = heading.normalized(); z = Vector((0, 0, 1)); y = z.cross(x).normalized(); x = y.cross(z)
    R = Matrix((x, y, z)).transposed().to_4x4()
    root.matrix_world = Matrix.Translation(pos) @ R @ Matrix.Diagonal((SCALE,) * 3 + (1,))
    body.rotation_euler = (math.radians(4 * math.sin(t * 9)), math.radians(-8), 0)
    for key, chain in LEGS.items():
        nm, sd = key[0], key[1]; s = 1 if sd == "L" else -1
        T = {"1": Vector((0.9, s * 0.7, -1.7)), "2": Vector((-0.2, s * 0.9, -1.9)), "3": Vector((-1.6, s * 0.7, -1.4))}[nm]
        MM.solve_leg(chain, T, MM.yaw_dir(s * {"1": 20, "2": 120, "3": 170}[nm], -55), 6)
    wing_blur(True)
BLUR = []
def wing_blur(on):
    for o in BLUR: bpy.data.objects.remove(o, do_unlink=True)
    BLUR.clear()
    for sd, h in WINGS.items():
        s = 1 if sd == "L" else -1
        src = [c for c in h.children][0]; src.hide_render = on
        if not on:
            MM.wings_rest(WINGS); continue
        h.rotation_euler = (0, 0, 0)
        for k in range(11):
            ang = -60 + 120 * k / 10                  # batida para cima e para baixo (eixo do corpo), asa aberta para o lado
            c = src.copy(); c.data = src.data; c.hide_render = False; sc.collection.objects.link(c)
            c.parent = h; c.rotation_mode = "ZYX"; c.rotation_euler = (math.radians(s * ang), 0, math.radians(-s * 82)); BLUR.append(c)
        m = src.data.materials[0]; m.node_tree.nodes["alfa"].outputs[0].default_value = 0.45 if on else 1.0
def cheio(v):
    abd.data.shape_keys.key_blocks["Cheio"].value = v
    abd.data.materials[0].node_tree.nodes["cheio"].outputs[0].default_value = v
cam = sc.camera; cd = cam.data; cd.clip_start = 0.001
def look(loc, tgt, lens, focus=None, fstop=None):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens
    cd.dof.use_dof = focus is not None
    if focus is not None: cd.dof.focus_distance = (Vector(focus) - Vector(loc)).length; cd.dof.aperture_fstop = fstop
sc.cycles.samples = spp; sc.cycles.use_denoising = True
sc.render.resolution_x = W; sc.render.resolution_y = int(W * 16 / 9) // 2 * 2
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
side = nrm.cross(fwd).normalized()               # lado de fora do braço (+X da moça)
if side.x < 0: side = -side
def shot(name):
    sc.render.filepath = f"{out}_{name}.png"; bpy.ops.render.render(write_still=True)
if "A" in which:   # gancho ~1,0 s: o mosquito passa perto da câmera (o "ouvido"), a moça e o braço ao fundo
    cpos = Vector((1.45, -1.45, 1.08)); tgt = hit + Vector((0, 0, 0.05))
    dv = (tgt - cpos).normalized(); rgt = dv.cross(Vector((0, 0, 1))).normalized()
    mp = cpos + dv * 0.05 + rgt * 0.008 + Vector((0, 0, -0.005))
    fly(mp, rgt + dv * 0.35, 1.0); upd()
    look(cpos, tgt, 40, mp, 22.0); shot("A")
if "B" in which:   # ~3,0 s: pousado, tromba encostando na pele (câmera baixa, quase na altura da pele)
    wing_blur(False); place_on_skin(-12.0); cheio(0.0); upd()
    c = root.matrix_world.translation
    look(c + side * 0.024 + nrm * 0.011 - fwd * 0.008, c + nrm * 0.0008 + fwd * 0.001, 60, c, 32); shot("B")
if "C" in which:   # cena 8 começo (a mais escura): macro baixo, de lado, abdômen cheio contra o braço
    wing_blur(False); place_on_skin(-16.0, 0.0002); cheio(1.0); upd()
    c = root.matrix_world.translation; ab = body.matrix_world @ Vector((-1.9, 0, -0.35))
    L = bpy.data.lights.new("LuzMacro", "AREA"); L.energy = 0.008; L.size = 0.02; L.color = (1, 0.95, 0.9)
    lo = bpy.data.objects.new("LuzMacro", L); sc.collection.objects.link(lo)
    lo.location = ab + side * 0.02 + nrm * 0.012 + fwd * 0.01
    lo.rotation_euler = (ab - lo.location).to_track_quat("-Z", "Y").to_euler()
    look(ab + side * 0.024 + nrm * 0.006 - fwd * 0.004, ab + nrm * 0.0006 + fwd * 0.0022, 60, ab, 32); shot("C")
if "D" in which:
    wing_blur(False); place_on_skin(-12.0); upd()
    for key, chain in LEGS.items():
        g = chain[-1]; tip = g.matrix_world.translation
        h, n_ = skin_hit(tip + nrm * 0.004, -nrm)
        print("PE", key, round(((tip - h).dot(nrm)) * 1000, 2) if h else None, "mm")
    tip = prob.matrix_world @ Vector((2.0, 0, -0.1)); h, _ = skin_hit(tip + nrm * 0.004, -nrm); print("TROMBA tip", round((tip - h).dot(nrm) * 1000, 2))
    print("CORPO alt", round((root.matrix_world.translation - hit).dot(nrm) * 1000, 2))
SGN = float(os.environ.get("SGN", "1"))
if "E" in which:   # gancho ~1,5 s no estilo abelha: macro rente à pele, o mosquito chegando para pousar, sala só desfocada
    wing_blur(False); place_on_skin(-12.0); cheio(0.0); upd()
    c = root.matrix_world.translation.copy()
    mp = c + nrm * 0.0065 - fwd * 0.007
    fly(mp, fwd - nrm * 0.25, 1.5); upd()
    tg = (mp + c) * 0.5 + nrm * 0.001
    look(tg + side * 0.038 + SGN * fwd * 0.024 + nrm * 0.006, tg, 50, mp, 22); shot("E")
