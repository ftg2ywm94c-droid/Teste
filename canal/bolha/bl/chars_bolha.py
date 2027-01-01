# Bolha no pé (Raio-X Curioso): elenco NOVO feito com o chars1582 da skill (make + new_skin + face_masks + fix_parts).
#   blender -b --factory-startup -P chars1582.py -- <out_dir> <samples> <width> <views> [save.blend]
# views: <who>_<expr> (who = boy, mom, crier, pope), <who>_<expr>_old (old onion-short skin for A/B), cast
import bpy, sys, os, math, addon_utils
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "renders/cast")
SAMPLES = int(argv[1]) if len(argv) > 1 else 48
RESW = int(argv[2]) if len(argv) > 2 else 540
VIEWS = argv[3].split(",") if len(argv) > 3 else ["cast"]
SAVE = argv[4] if len(argv) > 4 else None
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE); import doc_pose as D

bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.faceservice import FaceService
scene = bpy.context.scene

# ------------------------------------------------------------------ expressions (values may go past 1: slider_max = 2)
def sym(**kw):
    out = {}
    for k, v in kw.items():
        if k.endswith("_"): out[k[:-1] + "Left"] = v; out[k[:-1] + "Right"] = v
        else: out[k] = v
    return out
EXPR = {
    "neutral":  sym(mouthSmile_=0.10),
    "happy":    sym(mouthSmile_=0.95, cheekSquint_=0.8, eyeSquint_=0.5, browOuterUp_=0.45, browInnerUp=0.2, jawOpen=0.3,
                    mouthUpperUp_=0.35, mouthLowerDown_=0.35),
    "shock":    sym(eyeWide_=1.1, browInnerUp=1.5, browOuterUp_=1.35, jawOpen=0.85, mouthFunnel=0.35, mouthLowerDown_=0.45,
                    mouthStretch_=0.2),
    "confused": {**sym(mouthPress_=0.35, eyeSquint_=0.15), "browDownLeft": 1.0, "browOuterUpRight": 1.25, "browInnerUp": 0.35,
                 "eyeSquintLeft": 0.55, "mouthLeft": 0.55, "mouthFrownLeft": 0.4, "mouthSmileRight": 0.25, "noseSneerLeft": 0.3},
    "crying":   sym(browInnerUp=1.6, browDown_=0.3, eyeSquint_=1.0, mouthFrown_=1.4, mouthStretch_=0.75, cheekSquint_=0.85,
                    jawOpen=0.32, mouthLowerDown_=0.65, noseSneer_=0.65, mouthUpperUp_=0.35),
    "angry":    sym(browDown_=1.5, eyeSquint_=0.45, eyeWide_=0.35, noseSneer_=1.1, mouthFrown_=0.9, mouthUpperUp_=0.75,
                    mouthStretch_=0.45, jawOpen=0.18, mouthLowerDown_=0.3, jawForward=0.25),
    "sad":      sym(browInnerUp=1.25, mouthFrown_=1.1, eyeLookDown_=0.55, mouthShrugLower=0.6, mouthRollLower=0.2, eyeSquint_=0.2),
    "excited":  sym(mouthSmile_=1.2, cheekSquint_=0.7, eyeWide_=0.7, browOuterUp_=1.0, browInnerUp=0.6, jawOpen=0.6,
                    mouthLowerDown_=0.5, mouthUpperUp_=0.3),
}
# head pose per expression: (nod down deg, tilt deg) - a face never acts alone
POSE = {"happy": (-4, 5), "shock": (-7, 0), "confused": (2, 9), "crying": (9, -5), "angry": (3, 0), "sad": (12, 4),
        "excited": (-6, -4), "neutral": (0, 0)}
ALLKEYS = set(["eyeBlinkLeft", "eyeBlinkRight"])
for e in EXPR.values(): ALLKEYS |= set(e)

T = lambda n, v: {"target": n, "value": v}

# ------------------------------------------------------------------ new skin
def gauss(d2, s): return math.exp(-d2 / (2 * s * s))

def face_masks(arm, body, age):
    """per-vertex masks in rest pose: flush (cheeks/nose/lips/ears), forehead, smile folds, crow's feet + rest position"""
    mods = [(m, m.show_render, m.show_viewport) for m in body.modifiers]
    for m, _, _ in mods: m.show_viewport = False
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh()
    W = body.matrix_world
    P = [W @ v.co for v in me.vertices]
    ev.to_mesh_clear()
    for m, r, v in mods: m.show_viewport = v
    eL = arm.matrix_world @ arm.pose.bones["eye.L"].head; eR = arm.matrix_world @ arm.pose.bones["eye.R"].head
    c = (eL + eR) / 2; iod = (eL - eR).length          # inter-ocular distance: scales everything to the face
    near = [p for p in P if abs(p.x - c.x) < 0.08 * iod / 0.064 and c.z - 1.6 * iod < p.z < c.z + 0.3 * iod]
    nose = min((p for p in near if abs(p.x - c.x) < 0.12 * iod and c.z - 0.9 * iod < p.z < c.z - 0.2 * iod), key=lambda p: p.y)
    lipz = [p for p in near if abs(p.x - c.x) < 0.08 * iod and nose.z - 0.9 * iod < p.z < nose.z - 0.25 * iod]
    lip = min(lipz, key=lambda p: p.y)
    front = c.y + 0.25 * iod
    flush, fore, fold, crow = [], [], [], []
    for p in P:
        f = 0.0; fh = fo = cr = 0.0
        if p.y < front + 0.6 * iod and abs(p.z - c.z) < 2.2 * iod:
            for e in (eL, eR):
                sx = 1 if e.x > c.x else -1
                ck = e + Vector((sx * 0.25 * iod, 0, -0.55 * iod))
                f = max(f, 0.85 * gauss((p.x - ck.x) ** 2 + (p.z - ck.z) ** 2, 0.33 * iod))
                # crow's feet: outer eye corner
                oc = e + Vector((sx * 0.42 * iod, 0, -0.02 * iod))
                cr = max(cr, gauss((p.x - oc.x) ** 2 + (p.z - oc.z) ** 2, 0.12 * iod))
                # smile fold: line from nose wing to mouth corner
                a = Vector((nose.x + sx * 0.3 * iod, nose.z - 0.1 * iod)); b = Vector((lip.x + sx * 0.62 * iod, lip.z - 0.35 * iod))
                q = Vector((p.x, p.z)); t = max(0, min(1, (q - a).dot(b - a) / (b - a).length_squared))
                fo = max(fo, gauss((q - (a + (b - a) * t)).length_squared, 0.07 * iod))
            f = max(f, 0.75 * gauss((p.x - nose.x) ** 2 + (p.z - nose.z) ** 2, 0.2 * iod))
            f = max(f, 0.9 * gauss(((p.x - lip.x) / 2.2) ** 2 + (p.z - lip.z) ** 2, 0.15 * iod))
            if c.z + 0.45 * iod < p.z < c.z + 1.5 * iod and abs(p.x - c.x) < 0.75 * iod: fh = min(1, (p.z - c.z - 0.45 * iod) / (0.25 * iod)) * min(1, (c.z + 1.5 * iod - p.z) / (0.3 * iod))
        if abs(abs(p.x - c.x) - 1.15 * iod) < 0.35 * iod and abs(p.z - c.z) < 0.7 * iod and p.y > c.y + 0.3 * iod:
            f = max(f, 0.6)                                 # ears
        flush.append(f); fore.append(fh); fold.append(fo); crow.append(cr)
    for nm, vals in (("flush", flush), ("fore", fore), ("fold", fold), ("crow", crow)):
        a = body.data.attributes.get(nm) or body.data.attributes.new(nm, "FLOAT", "POINT")
        a.data.foreach_set("value", vals)
    rp = body.data.attributes.get("restpos") or body.data.attributes.new("restpos", "FLOAT_VECTOR", "POINT")
    flat = []
    for p in P: flat += [p.x - c.x, p.y - c.y, p.z - c.z]
    rp.data.foreach_set("vector", flat)
    print("MASKS", body.name, "iod", round(iod, 4), "nose", tuple(round(v, 3) for v in nose), "lip", tuple(round(v, 3) for v in lip))

def find_diffuse(mat):
    def walk(nt):
        for n in nt.nodes:
            if n.type == "TEX_IMAGE" and n.image and "diffuse" in n.image.filepath.lower(): return n.image
            if n.type == "GROUP" and n.node_tree:
                r = walk(n.node_tree)
                if r: return r
    return walk(mat.node_tree)

def new_skin(body, tint, red, age, old=False):
    """Zack-ish skin: warm saturated base, real flush on cheeks/nose/lips/ears, pores, roughness breakup,
    thin SSS (the thick SSS + flat albedo is what read as wax). Wrinkle bump driven by values 'wrinkle_*'."""
    if old: return
    mat0 = body.material_slots[0].material; img = find_diffuse(mat0)
    m = bpy.data.materials.new(body.name + "_Skin"); nt = m.node_tree; nt.nodes.clear(); N = nt.nodes; L = nt.links.new
    out = N.new("ShaderNodeOutputMaterial"); bs = N.new("ShaderNodeBsdfPrincipled")
    tx = N.new("ShaderNodeTexImage"); tx.image = img
    hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.18; hs.inputs["Value"].default_value = 1.0
    L(tx.outputs["Color"], hs.inputs["Color"])
    tn = N.new("ShaderNodeMix"); tn.data_type = "RGBA"; tn.blend_type = "MULTIPLY"; tn.inputs["Factor"].default_value = 1.0
    tn.inputs["B"].default_value = (*tint, 1); L(hs.outputs["Color"], tn.inputs["A"])
    def attr(nm, kind="Fac"):
        a = N.new("ShaderNodeAttribute"); a.attribute_name = nm; return a.outputs[kind]
    rf = N.new("ShaderNodeMath"); rf.operation = "MULTIPLY"; rf.inputs[1].default_value = red; L(attr("flush"), rf.inputs[0])
    fl = N.new("ShaderNodeMix"); fl.data_type = "RGBA"; fl.blend_type = "MULTIPLY"; L(rf.outputs[0], fl.inputs["Factor"])
    fl.inputs["B"].default_value = (1.0, 0.55, 0.50, 1); L(tn.outputs["Result"], fl.inputs["A"])
    # wrinkle values (keyed per frame by set_expr): fore = brows up, fold = smile, crow = squint
    def val(nm, v=0.0):
        n = N.new("ShaderNodeValue"); n.name = nm; n.label = nm; n.outputs[0].default_value = v; return n.outputs[0]
    rest = attr("restpos", "Vector")
    sc = 1.0 / 0.0006                                         # pore size ~0.6 mm (restpos is metres)
    vo = N.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = sc
    L(rest, vo.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 180; nz.inputs["Detail"].default_value = 6
    L(rest, nz.inputs["Vector"])
    # forehead lines: horizontal bands, crease lines on the smile fold + crow's feet
    wv = N.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"; wv.inputs["Scale"].default_value = 95
    wv.inputs["Distortion"].default_value = 3.0; wv.inputs["Detail"].default_value = 1.5; L(rest, wv.inputs["Vector"])
    wvc = N.new("ShaderNodeTexWave"); wvc.wave_type = "RINGS"; wvc.inputs["Scale"].default_value = 160
    wvc.inputs["Distortion"].default_value = 2.0; L(rest, wvc.inputs["Vector"])
    def mul(a, b):
        n = N.new("ShaderNodeMath"); n.operation = "MULTIPLY"; L(a, n.inputs[0])
        if isinstance(b, float): n.inputs[1].default_value = b
        else: L(b, n.inputs[1])
        return n.outputs[0]
    def add(a, b):
        n = N.new("ShaderNodeMath"); n.operation = "ADD"; L(a, n.inputs[0]); L(b, n.inputs[1]); return n.outputs[0]
    agew = 0.35 + 1.3 * max(0.0, age - 0.25)                 # older faces crease deeper, kids barely
    w_fore = mul(mul(attr("fore"), val("wrinkle_fore")), agew)
    w_fold = mul(mul(attr("fold"), val("wrinkle_fold")), agew + 0.35)
    w_crow = mul(mul(attr("crow"), val("wrinkle_crow")), agew)
    h_fore = mul(wv.outputs["Fac"], w_fore); h_crow = mul(wvc.outputs["Fac"], w_crow)
    crease = add(add(h_fore, h_crow), mul(w_fold, 1.0))
    # darken creases a touch (fake AO in the folds)
    dk = N.new("ShaderNodeMix"); dk.data_type = "RGBA"; dk.blend_type = "MULTIPLY"
    L(mul(crease, 0.35), dk.inputs["Factor"]); dk.inputs["B"].default_value = (0.62, 0.42, 0.38, 1); L(fl.outputs["Result"], dk.inputs["A"])
    L(dk.outputs["Result"], bs.inputs["Base Color"])
    # bump: pores + fine noise + creases
    hgt = add(add(mul(vo.outputs["Distance"], 1.0), mul(nz.outputs["Fac"], 0.25)), mul(crease, -1.4))
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.28; bp.inputs["Distance"].default_value = 0.0004
    L(hgt, bp.inputs["Height"]); L(bp.outputs["Normal"], bs.inputs["Normal"])
    # roughness: 0.42 base, oilier on nose/forehead (flush+fore), breakup noise
    mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.45; mr.inputs["To Max"].default_value = 0.62
    L(nz.outputs["Fac"], mr.inputs["Value"])
    oil = N.new("ShaderNodeMath"); oil.operation = "SUBTRACT"; L(mr.outputs["Result"], oil.inputs[0])
    L(mul(add(attr("fore"), mul(attr("flush"), 0.4)), 0.08), oil.inputs[1])
    L(oil.outputs[0], bs.inputs["Roughness"])
    bs.inputs["Subsurface Weight"].default_value = 0.22
    bs.inputs["Subsurface Radius"].default_value = (1.0, 0.38, 0.2)
    bs.inputs["Subsurface Scale"].default_value = 0.0035
    bs.inputs["Specular IOR Level"].default_value = 0.42
    bs.inputs["Coat Weight"].default_value = 0.0
    L(bs.outputs["BSDF"], out.inputs["Surface"])
    body.material_slots[0].material = m
    return m

def fix_parts(new, eye_tex=None, brow_dark=0.35, hair_col=None, brow_grey=False):
    for o in new:
        if o.type != "MESH": continue
        nm = o.name.lower()
        for sl in o.material_slots:
            mt = sl.material
            if not (mt and mt.node_tree): continue
            for n in mt.node_tree.nodes:
                if n.type != "BSDF_PRINCIPLED": continue
                if "high-poly" in nm:                               # WET eyes: catchlights, not matte plastic
                    n.inputs["Roughness"].default_value = 0.35                # iris must stay readable
                    n.inputs["Coat Weight"].default_value = 0.3; n.inputs["Coat Roughness"].default_value = 0.0   # small sharp catchlight
                    n.inputs["Coat IOR"].default_value = 1.3; n.inputs["Specular IOR Level"].default_value = 0.25
                    if eye_tex:
                        for t in mt.node_tree.nodes:
                            if t.type == "TEX_IMAGE": t.image = bpy.data.images.load(os.path.join(HERE, "tex", eye_tex))
                elif ("eyebrow" in nm) and brow_grey and n.inputs["Base Color"].is_linked:
                    lk = n.inputs["Base Color"].links[0]; gm = mt.node_tree.nodes.new("ShaderNodeMix"); gm.data_type = "RGBA"
                    gm.inputs["Factor"].default_value = 0.8; gm.inputs["B"].default_value = (0.72, 0.71, 0.68, 1)
                    mt.node_tree.links.new(lk.from_socket, gm.inputs["A"]); mt.node_tree.links.new(gm.outputs["Result"], n.inputs["Base Color"])
                elif "eyebrow" in nm or "eyelash" in nm:
                    if not n.inputs["Base Color"].is_linked:
                        c = n.inputs["Base Color"].default_value; n.inputs["Base Color"].default_value = (c[0] * brow_dark, c[1] * brow_dark, c[2] * brow_dark, 1)
                elif "teeth" in nm:
                    n.inputs["Roughness"].default_value = 0.32; n.inputs["Coat Weight"].default_value = 0.1
                    n.inputs["Subsurface Weight"].default_value = 0.15
                    for t in mt.node_tree.nodes:
                        if t.type == "TEX_IMAGE" and t.image:          # warm ivory, never the blue-grey we got under AgX
                            wm = mt.node_tree.nodes.new("ShaderNodeMix"); wm.data_type = "RGBA"; wm.blend_type = "MULTIPLY"
                            wm.inputs["Factor"].default_value = 1.0; wm.inputs["B"].default_value = (1.0, 0.9, 0.76, 1)
                            mt.node_tree.links.new(t.outputs["Color"], wm.inputs["A"]); mt.node_tree.links.new(wm.outputs["Result"], n.inputs["Base Color"]); break
                elif any(h in nm for h in ("short0", "long0", "bob0", "braid0", "ponytail0", "afro0")) and hair_col:
                    grey = hair_col[0] > 1.0                             # >1 = grey/white hair: mix toward it instead of multiply
                    mx = mt.node_tree.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MIX" if grey else "MULTIPLY"
                    mx.inputs["Factor"].default_value = 0.82 if grey else 1.0
                    mx.inputs["B"].default_value = (*([c / 2.4 for c in hair_col] if grey else hair_col), 1)
                    src = n.inputs["Base Color"]
                    if src.is_linked:
                        lk = src.links[0]; mt.node_tree.links.new(lk.from_socket, mx.inputs["A"])
                    else: mx.inputs["A"].default_value = src.default_value
                    mt.node_tree.links.new(mx.outputs["Result"], src)

def make(name, pheno, targets, hair, brows, suit, skin, tint, red, eye_tex=None, hair_col=None, old=False, brow_grey=False):
    info = HumanService._create_default_human_info_dict()
    info["phenotype"].update(pheno); info["targets"] = targets; info["rig"] = "default"
    info["eyes"] = "high-poly/high-poly.mhclo"; info["eyebrows"] = f"{brows}/{brows}.mhclo"
    info["eyelashes"] = "eyelashes01/eyelashes01.mhclo"; info["teeth"] = "teeth_base/teeth_base.mhclo"
    info["tongue"] = "tongue01/tongue01.mhclo"
    if hair: info["hair"] = f"{hair}/{hair}.mhclo"
    info["clothes"] = [f"{s}/{s}.mhclo" for s in suit]
    info["skin_mhmat"] = f"{skin}/{skin}.mhmat"; info["skin_material_type"] = "ENHANCED_SSS"
    st = HumanService.get_default_deserialization_settings(); st["scale"] = 0.1
    before = set(bpy.data.objects)
    body = HumanService.deserialize_from_dict(info, st)
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == "ARMATURE"); arm.name = name + "_rig"; body.name = name + "_body"
    for o in new:
        if o.type == "MESH" and any(s in o.name.lower() for s in suit):
            dm = o.modifiers.new("ClothOut", "DISPLACE"); dm.strength = 0.006; dm.mid_level = 0.0
    FaceService.set_expression(body, {k: 0.01 for k in ALLKEYS})
    for k in body.data.shape_keys.key_blocks:
        if k.name.startswith("!ex-"): k.slider_max = 2.0; k.value = 0.0
    if old:   # the onion-short material, for the A/B
        def walk(nt):
            for n in nt.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Roughness"].default_value = max(n.inputs["Roughness"].default_value, 0.5); n.inputs["Coat Weight"].default_value = 0.0
                if n.type == "GROUP" and n.node_tree: walk(n.node_tree)
        walk(body.material_slots[0].material.node_tree)
    else:
        face_masks(arm, body, pheno.get("age", 0.5))
        new_skin(body, tint, red, pheno.get("age", 0.5))
        fix_parts(new, eye_tex=eye_tex, hair_col=hair_col, brow_grey=brow_grey)
    print("BODY", name, tuple(round(v, 2) for v in body.dimensions))
    return arm, body, new

import json
SUIT = os.environ.get("SUIT", "female_casualsuit02").split(",")
CAST = {}
# Moça, ~25: rosto oval, maçãs do rosto marcadas, olhos amendoados, pele morena quente
CAST["moca"] = make("Moca",
    {"gender": 0.0, "age": 0.5, "muscle": 0.5, "weight": 0.48, "height": 0.55, "proportions": 0.7, "cupsize": 0.45, "firmness": 0.6,
     "race": {"caucasian": 0.5, "asian": 0.05, "african": 0.45}},
    [T("head-oval", 0.45), T("r-cheek-bones-incr", 0.35), T("l-cheek-bones-incr", 0.35), T("r-eye-scale-incr", 0.25),
     T("l-eye-scale-incr", 0.25), T("chin-width-decr", 0.25), T("head-age-decr", 0.3)],
    "ponytail01", "eyebrow010", SUIT, "young_caucasian_female", tuple(json.loads(os.environ.get("TINT","[0.68,0.48,0.36]"))), 0.5,
    eye_tex="eye_mom.png", hair_col=(0.12, 0.07, 0.04))
import costume as C
FAB = {
    "agua":  C.fabric("AlgodaoVerdeAgua", (0.30, 0.62, 0.56), rough=0.9, weave=1500, bump=0.3, sheen=0.4),
    "jeans": C.fabric("Jeans", (0.10, 0.18, 0.34), rough=0.92, weave=1100, bump=0.45, sheen=0.3),
    "tenis": C.fabric("TenisBranco", (0.86, 0.86, 0.84), rough=0.6, weave=600, bump=0.15, sheen=0.0),
}
def parts(who, key): return [o for o in CAST[who][2] if o.type == "MESH" and key in o.name.lower()]
def H(who, b): a = CAST[who][0]; return a.matrix_world @ a.data.bones[b].head_local
arm, body, new = CAST["moca"]
waist = H("moca", "root").z + 0.02
# ---- tênis branco + meia soquete feitos do próprio pé (C.shell: acompanham a pele, não atravessam)
def tenis_mat():
    m = bpy.data.materials.new("TenisCabedal"); nt = m.node_tree; N = nt.nodes; L = nt.links.new
    bs = N["Principled BSDF"]; bs.inputs["Base Color"].default_value = (0.88, 0.88, 0.86, 1)
    bs.inputs["Roughness"].default_value = 0.55; bs.inputs["Subsurface Weight"].default_value = 0.05
    a = N.new("ShaderNodeAttribute"); a.attribute_name = "restpos"
    vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 900; L(a.outputs["Vector"], vo.inputs["Vector"])
    wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 60; wv.bands_direction = "Z"; L(a.outputs["Vector"], wv.inputs["Vector"])
    mx = N.new("ShaderNodeMath"); mx.operation = "ADD"; L(vo.outputs["Distance"], mx.inputs[0]); L(wv.outputs["Fac"], mx.inputs[1])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.12; bp.inputs["Distance"].default_value = 0.0004
    L(mx.outputs[0], bp.inputs["Height"]); L(bp.outputs["Normal"], bs.inputs["Normal"])
    # "vidro": 0 = tênis opaco, 1 = translúcido (para ver o calcanhar por dentro). Keyado nas cenas.
    v = N.new("ShaderNodeValue"); v.name = "vidro"; v.label = "vidro"; v.outputs[0].default_value = 0.0
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; L(v.outputs[0], inv.inputs[1])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.12; L(inv.outputs[0], mr.inputs["Value"])
    L(mr.outputs["Result"], bs.inputs["Alpha"])
    return m
SOLA = C.fabric("SolaBorracha", (0.62, 0.62, 0.60), rough=0.75, weave=300, bump=0.3, sheen=0.0)
MEIA = C.fabric("MeiaAlgodao", (0.92, 0.92, 0.90), rough=0.95, weave=2200, bump=0.35, sheen=0.4)
TEN = tenis_mat()
az = max(H("moca", "foot.L").z, H("moca", "foot.R").z)        # altura do tornozelo
print("ANKLE", round(az, 3))
import bmesh
P_rest, _ = C.rest_points(body)
def tenis(side):
    sx = 1 if side == "L" else -1
    cx = H("moca", "foot." + side).x
    pts = [p for p in P_rest if -0.05 < p.z < az + 0.008 and (p.x - 0) * sx > 0.0]
    bm = bmesh.new()
    for p in pts: bm.verts.new(p)
    ch = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    hull = set(v for f in bm.faces for v in f.verts)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in hull], context="VERTS")
    bm.normal_update()
    me = bpy.data.meshes.new("Tenis" + side); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("Moca_Tenis" + side, me); scene.collection.objects.link(ob)
    ob.data.materials.append(TEN); ob.data.materials.append(SOLA)
    bpy.context.view_layer.objects.active = ob
    rm = ob.modifiers.new("R", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = 0.0035
    bpy.ops.object.modifier_apply(modifier="R")
    # remesh fecha o furo do tornozelo: abrir de novo
    bm = bmesh.new(); bm.from_mesh(me); bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z > 0.3 and min(v.co.z for v in f.verts) > az - 0.006], context="FACES")
    bm.to_mesh(me); bm.free()
    sm = ob.modifiers.new("S", "SMOOTH"); sm.factor = 0.8; sm.iterations = 6
    bpy.ops.object.modifier_apply(modifier="S")
    for f in me.polygons:
        if f.center.z < 0.022: f.material_index = 1
    me.shade_smooth() if hasattr(me, "shade_smooth") else None
    # pesos do corpo (vértice mais próximo) -> o tênis segue o pé e os dedos sem atravessar
    for g in body.vertex_groups: ob.vertex_groups.new(name=g.name)
    dt = ob.modifiers.new("W", "DATA_TRANSFER"); dt.object = body; dt.use_vert_data = True
    dt.data_types_verts = {"VGROUP_WEIGHTS"}; dt.vert_mapping = "POLYINTERP_NEAREST"
    dt.layers_vgroup_select_src = "ALL"; dt.layers_vgroup_select_dst = "NAME"
    # o corpo está posado? usar pose de repouso para transferir
    arm.data.pose_position = "REST"; bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier="W")
    arm.data.pose_position = "POSE"
    sub = ob.modifiers.new("Sub", "SUBSURF"); sub.levels = 2; sub.render_levels = 2
    am = ob.modifiers.new("Armature", "ARMATURE"); am.object = arm
    d = ob.modifiers.new("Out", "DISPLACE"); d.strength = 0.005; d.mid_level = 0.0; d.direction = "NORMAL"
    so = ob.modifiers.new("Thick", "SOLIDIFY"); so.thickness = 0.003; so.offset = 1.0
    C._restpos(ob); ob.parent = arm
    for pl in ob.data.polygons: pl.use_smooth = True
    return ob
TEN_L = tenis("L"); TEN_R = tenis("R")
MEIA_O = C.shell(body, "Moca_Meia", lambda p: az - 0.01 < p.z < az + 0.04, MEIA, offset=0.0022, thick=0.0012)
MEIA_O.parent = arm
for m in MEIA_O.modifiers:
    if m.type == "ARMATURE": m.object = arm
for g in parts("moca", "suit"): C.split_retex(g, FAB["agua"], FAB["jeans"], waist)

# ------------------------------------------------------------------ cabelo de fio (rabo de cavalo) no lugar do cabelo-capacete do MPFB
import hair as HR
HMAT = HR.hair_mat("HairMoca", 0.96, 0.35, rough=0.5, random_color=0.25)
_hn = next(n for n in HMAT.node_tree.nodes if n.type == "BSDF_HAIR_PRINCIPLED")
_hn.inputs["Coat"].default_value = 0.0; _hn.inputs["Radial Roughness"].default_value = 0.6
try: _hn.inputs["IOR"].default_value = 1.45
except Exception: pass
for o in new:
    if any(h in o.name.lower() for h in ("short0", "long0", "bob0", "braid0", "ponytail0", "afro0")): o.hide_render = True; o.hide_viewport = True
hc, c, top = C.skull(arm, body)
tang = lambda d, n: (d - n * d.dot(n)).normalized()
G = hc + Vector((0, 0.088, 0.005))                      # onde o rabo de cavalo é preso (nuca alta)
R = HR.sample(body, lambda p: True, 52000, seed=11, group="scalp")
# couro cabeludo pintado da cor do cabelo (como na vida real, a raiz escura não deixa ver pele/fundo entre os fios)
CAPM = C.fabric("CouroCabeludo", (0.035, 0.022, 0.015), rough=0.7, weave=2500, bump=0.4, sheen=0.0)
_sg = body.vertex_groups.get("scalp").index
_P, _ = C.rest_points(body)
_scalp = set(v.index for v in body.data.vertices if any(g.group == _sg and g.weight > 0.5 for g in v.groups))
_scalp_pts = [ _P[i] for i in _scalp ]
_zmin = min(p.z for p in _scalp_pts)
CAP = C.shell(body, "Moca_HairCap", lambda p: p.z > _zmin - 0.002 and any((p - q).length < 0.004 for q in _scalp_pts[::7]), CAPM, offset=0.0009, thick=0.0006, subsurf=1)
CAP.parent = arm
for m in CAP.modifiers:
    if m.type == "ARMATURE": m.object = arm
# penteado para trás até o elástico: cada fio segue a curva do crânio (slerp das direções a partir do centro da cabeça)
import random as _r
_rg = _r.Random(5); gd = (G - hc).normalized(); gr = (G - hc).length
S = []
for p, n in R:
    p = Vector(p); d0 = (p - hc).normalized(); r0 = (p - hc).length
    ang = d0.angle(gd); jit = _rg.uniform(-0.002, 0.002)
    pts = []
    for i in range(10):
        t = i / 9.0
        if ang > 1e-4:
            d = (d0 * math.sin((1 - t) * ang) + gd * math.sin(t * ang)) / math.sin(ang)
        else: d = d0
        rad = r0 + (gr - r0) * t + 0.0025 * math.sin(math.pi * t) + 0.0012 + jit * t
        pts.append(hc + d.normalized() * rad)
    S.append(pts)
HR.make_curves("Moca_Hair", S, HMAT, 0.00045, arm, "head")
# o rabo: fios saindo do elástico, caindo com gravidade
import random
rr = random.Random(7); TR = []
for i in range(9000):
    a = rr.uniform(0, 2 * math.pi); rad = 0.011 * math.sqrt(rr.random())
    p = G + Vector((math.cos(a) * rad, 0.006, math.sin(a) * rad))
    TR.append((tuple(p), (0.0, 1.0, 0.0)))
def comb_t(p, n): return Vector((0, 0.55, -1.0)).normalized()
ST = HR.grow(TR, lambda p: 0.24, comb_t, npts=12, lift=0.05, gravity=0.55, noise=0.12, clumps=180, clump=0.7, frizz=0.03, project=False)
TAIL = HR.make_curves("Moca_Ponytail", ST, HMAT, 0.00038, arm, "head")
bpy.ops.mesh.primitive_torus_add(major_radius=0.012, minor_radius=0.004, location=G + Vector((0, 0.004, 0)), rotation=(math.radians(90), 0, 0))
ela = bpy.context.object; ela.name = "Moca_Elastico"
em = bpy.data.materials.new("Elastico"); em.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.05, 0.06, 1)
ela.data.materials.append(em); mw = ela.matrix_world.copy(); ela.parent = arm; ela.parent_type = "BONE"; ela.parent_bone = "head"
bpy.context.view_layer.update(); ela.matrix_world = mw

bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="POSE")
D.relaxed_hands(arm); D.pose_arms(arm)
for sd, sx in (("L", 1), ("R", -1)):
    D.rot_world(arm, arm.pose.bones["upperleg01." + sd], Vector((0, 1, 0)), sx * 4.5)
    D.rot_world(arm, arm.pose.bones["foot." + sd], Vector((0, 1, 0)), -sx * 4.5)
bpy.ops.object.mode_set(mode="OBJECT")
bpy.context.view_layer.update()
def set_expr(who, name, strength=1.0):
    arm, body, _ = CAST[who]
    want = EXPR[name]
    pre = arm.name.replace("_rig", "") + "_"
    for ob in [body] + [o for o in bpy.data.objects if o.name.startswith(pre) and o.type == "MESH" and o.data.shape_keys]:
        for k in ob.data.shape_keys.key_blocks:
            if k.name.startswith("!ex-"): k.value = min(2.0, want.get(k.name[4:], 0.0) * strength)
    g = lambda *ks: max([want.get(k, 0) for k in ks] + [0])
    m = body.material_slots[0].material
    if m and "wrinkle_fore" in m.node_tree.nodes:
        nd = m.node_tree.nodes
        nd["wrinkle_fore"].outputs[0].default_value = min(1.0, 0.6 * g("browInnerUp") + 0.5 * g("browOuterUpLeft", "browOuterUpRight") + 0.3 * g("browDownLeft"))
        nd["wrinkle_fold"].outputs[0].default_value = min(1.0, 0.7 * g("mouthSmileLeft", "mouthSmileRight") + 0.5 * g("noseSneerLeft") + 0.3 * g("cheekSquintLeft"))
        nd["wrinkle_crow"].outputs[0].default_value = min(1.0, 0.8 * g("eyeSquintLeft", "eyeSquintRight") + 0.4 * g("cheekSquintLeft"))
    # head acts too
    nod, tilt = POSE.get(name, (0, 0))
    hb = arm.pose.bones["head"]; hb.rotation_mode = "XYZ"; hb.matrix_basis.identity()
    bpy.context.view_layer.update()
    D.rot_world(arm, hb, Vector((1, 0, 0)), nod * strength); D.rot_world(arm, hb, Vector((0, 1, 0)), tilt * strength)

# ------------------------------------------------------------------ studio: Zack blue + warm key, cool fill, strong rims
bg_m = bpy.data.materials.new("Backdrop"); b = bg_m.node_tree.nodes["Principled BSDF"]
ZB = (0.085, 0.371, 0.730, 1)
b.inputs["Base Color"].default_value = tuple(c * 0.55 for c in ZB[:3]) + (1,); b.inputs["Roughness"].default_value = 0.95
b.inputs["Emission Color"].default_value = ZB; b.inputs["Emission Strength"].default_value = 0.10
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 3.0, 0), rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(bg_m)
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0)); bpy.context.object.data.materials.append(bg_m)
def area(name, loc, size, energy, color=(1, 1, 1), tgt=(0, 0, 1.3)):
    l = bpy.data.lights.new(name, "AREA"); l.size = size; l.energy = energy; l.color = color
    o = bpy.data.objects.new(name, l); scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
KEY = area("Key", (-1.6, -2.4, 2.4), 1.6, 380, (1.0, 0.88, 0.76))
area("Fill", (2.2, -2.2, 1.5), 2.5, 70, (0.80, 0.90, 1.0))
area("RimR", (1.3, 1.6, 2.2), 0.8, 260, (0.85, 0.95, 1.0))
area("RimL", (-1.4, 1.5, 2.0), 0.8, 200, (1.0, 0.92, 0.85))
CATCH = area("Catch", (0, -2.0, 1.4), 0.3, 6, (1, 1, 1))       # small eye catchlight from camera side
world = bpy.data.worlds.new("W"); scene.world = world
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.25, 0.45, 0.65, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25
cam_d = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cam_d); scene.collection.objects.link(cam); scene.camera = cam
r = scene.render; r.engine = "CYCLES"; scene.cycles.samples = SAMPLES; scene.cycles.use_denoising = True
scene.cycles.max_bounces = 8
try:
    scene.view_settings.view_transform = "AgX"; scene.view_settings.look = "AgX - Punchy"
except Exception as e:
    print("LOOK", e)
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences; prefs.get_devices()
    for t in ("OPTIX", "CUDA", "HIP"):
        try:
            prefs.compute_device_type = t; prefs.get_devices()
            if any(d.type == t for d in prefs.devices):
                for d in prefs.devices: d.use = True
                scene.cycles.device = "GPU"; print("GPU", t); break
        except Exception: pass
except Exception as e: print("NOGPU", e)
if SAVE: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAVE))

def head_pos(arm):
    bpy.context.view_layer.update(); return arm.matrix_world @ arm.pose.bones["head"].head
for v in VIEWS:
    if v == "cast":
        r.resolution_x = RESW; r.resolution_y = int(RESW * 1.6)
        cam_d.lens = 50; cam.location = (0.9, -3.9, 1.0); tgt = Vector((0.0, 0, 0.85)); cam_d.dof.use_dof = False
        for w in CAST: set_expr(w, "neutral")
    elif v == "cabeca":
        r.resolution_x = RESW; r.resolution_y = RESW
        h = head_pos(arm) + Vector((0, 0, 0.06))
        cam_d.lens = 60; cam.location = h + Vector((0.75, 0.55, 0.15)); tgt = h + Vector((0, 0.03, 0)); cam_d.dof.use_dof = False
        for w in CAST: set_expr(w, "neutral")
    elif v == "tenis":
        r.resolution_x = RESW; r.resolution_y = RESW
        cam_d.lens = 60; cam.location = (0.55, -0.9, 0.25); tgt = Vector((-0.1, 0.0, 0.05)); cam_d.dof.use_dof = False
        for w in CAST: set_expr(w, "neutral")
    else:
        parts = v.split("_"); who, ex = parts[0], parts[1]
        for w in CAST: set_expr(w, "neutral")
        set_expr(who, ex)
        arm = CAST[who][0]
        h = head_pos(arm) + Vector((0, 0, 0.05 if who == "boy" else 0.065))
        r.resolution_x = RESW; r.resolution_y = RESW
        cam_d.lens = 85; cam.location = h + Vector((0.14, -1.2, 0.03)); tgt = h
        cam_d.dof.use_dof = True; cam_d.dof.focus_distance = (cam.location - h).length - 0.08; cam_d.dof.aperture_fstop = 4.0
        CATCH.location = cam.location + Vector((0.15, 0, 0.25))
        CATCH.rotation_euler = (h - CATCH.location).to_track_quat("-Z", "Y").to_euler()
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    r.filepath = os.path.join(OUT, f"{v}.png"); bpy.ops.render.render(write_still=True); print("RENDERED", v, flush=True)
