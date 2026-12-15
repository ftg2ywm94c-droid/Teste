# Jararaca, cena 9 por fora (29,25-31,85 s): bolsa de soro pingando na câmara de gotejamento, o soro (azul-claro, código visual
# dos anticorpos) desce pelo tubo até o acesso na veia do braço. Hospital só sugerido: luz branca, lençol, sem rosto.
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
from mathutils import Vector
BX = Vector((0.0, 0.0, 0.0)); ENTRY = Vector((0.0, 0.0, -999.0))
exec(open(os.path.join(HERE, '_base.py')).read())
V = Vector; EXPO0 = -0.2
def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)

# ---------- materiais ----------
m, nt, out = node_mat('plastic'); co = texco(nt)
b = P(nt, **{'Base Color': (1, 1, 1, 1), 'Roughness': 0.12, 'Transmission Weight': 1.0, 'IOR': 1.45, 'Specular IOR Level': 0.5})
nt.links.new(bump(nt, noise(nt, 3, 4, 0.5, co).outputs['Fac'], 0.08, 0.05).outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
m, nt, out = node_mat('soro'); b = P(nt, **{'Base Color': (*L3((0.72, 0.88, 1.0)), 1), 'Roughness': 0.02, 'Transmission Weight': 1.0, 'IOR': 1.33,
                                             'Emission Color': (*L3((0.6, 0.82, 1.0)), 1), 'Emission Strength': 0.15})
vol = nt.nodes.new('ShaderNodeVolumeAbsorption'); vol.inputs['Color'].default_value = (*L3((0.55, 0.8, 1.0)), 1); vol.inputs['Density'].default_value = 0.08
nt.links.new(b.outputs[0], out.inputs[0]); nt.links.new(vol.outputs[0], out.inputs['Volume'])
m, nt, out = node_mat('pulse'); b = P(nt, **{'Base Color': (*L3((0.55, 0.8, 1.0)), 1), 'Roughness': 0.05, 'Transmission Weight': 0.6, 'Emission Color': (*L3((0.55, 0.8, 1.0)), 1), 'Emission Strength': 1.2})
nt.links.new(b.outputs[0], out.inputs[0])
m, nt, out = node_mat('sheet'); co = texco(nt)
wr = noise(nt, 0.08, 4, 0.5, co)
b = P(nt, **{'Base Color': (*L3((0.93, 0.94, 0.95)), 1), 'Roughness': 0.9, 'Sheen Weight': 0.6})
fab = nt.nodes.new('ShaderNodeTexWave'); fab.bands_direction = 'X'; fab.inputs['Scale'].default_value = 25; nt.links.new(co, fab.inputs['Vector'])
nt.links.new(bump(nt, math_(nt, 'MULTIPLY_ADD', fab.outputs['Fac'], 0.05, wr.outputs['Fac']), 0.5, 1.5).outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
simple('hub', (0.9, 0.92, 0.95), 0.2, 0.2, (1, 1, 1), 0.4, 0.01)
m, nt, out = node_mat('tape'); b = P(nt, **{'Base Color': (1, 1, 1, 1), 'Roughness': 0.35, 'Transmission Weight': 0.85, 'IOR': 1.4})
nt.links.new(bump(nt, noise(nt, 30, 5, 0.6, texco(nt)).outputs['Fac'], 0.1, 0.01).outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
simple('metal', (0.75, 0.76, 0.78), 0.3, 0.0, (1, 1, 1), 0.2, 0.01)
bpy.data.materials['metal'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.0
# braço: pele do canal (sem digital) + veia azulada perto do acesso
armm = bpy.data.materials['skin'].copy(); armm.name = 'armskin'; nta = armm.node_tree
nta.nodes['PADM'].inputs['From Min'].default_value = 900.0; nta.nodes['PADM'].inputs['From Max'].default_value = 901.0
for n in nta.nodes:
    if n.type == 'MAPPING' and tuple(n.inputs['Scale'].default_value) == (3.6, 3.6, 3.6): n.inputs['Scale'].default_value = (2.2, 2.2, 2.2)
bsa = [n for n in nta.nodes if n.type == 'BSDF_PRINCIPLED'][0]; bsa.inputs['Subsurface Scale'].default_value = 0.4
lk = bsa.inputs['Base Color'].links[0]; src = lk.from_socket; nta.links.remove(lk)
c0 = mixc(nta, 0.45, src, (0.9, 0.72, 0.62), 'MULTIPLY')
sxy = nta.nodes.new('ShaderNodeSeparateXYZ'); nta.links.new(texco(nta), sxy.inputs[0])
vy = math_(nta, 'ABSOLUTE', math_(nta, 'SUBTRACT', sxy.outputs['Y'], math_(nta, 'MULTIPLY', math_(nta, 'SINE', math_(nta, 'MULTIPLY', sxy.outputs['X'], 0.15)), 0.4)))
vm = ramp(nta, vy, [(0.0, (0.62, 0.68, 0.82)), (0.35, (1, 1, 1))]).outputs['Color']
c0 = mixc(nta, 0.55, c0, vm, 'MULTIPLY'); nta.links.new(c0, bsa.inputs['Base Color'])

# ---------- bolsa ----------
def pillow(name, W, H, T, mat, cz):
    NU, NV = 30, 44; Vp = []; Fp = []
    for side in (1, -1):
        for j in range(NV):
            for i in range(NU):
                u = i / (NU - 1); v = j / (NV - 1)
                th = T * (math.sin(math.pi * u) ** 0.5) * (math.sin(math.pi * v) ** 0.45) * (1 - 0.35 * v)
                Vp.append(((u - 0.5) * W * (1 - 0.08 * (1 - v) ** 3), side * th / 2, cz + (v - 0.5) * H))
    for s in range(2):
        o = s * NU * NV
        for j in range(NV - 1):
            for i in range(NU - 1):
                a = o + j * NU + i; f = (a, a + 1, a + NU + 1, a + NU); Fp.append(f if s == 0 else f[::-1])
    return mesh_obj(name, Vp, Fp, mat)
BAG = pillow('bag', 12, 20, 3.2, 'plastic', 62)
LIQ = pillow('liq', 11.2, 15, 2.7, 'soro', 59.4)
tube('port', [(0, 0, 52.2), (0, 0, 51)], 0.5, 'plastic', 16, ymin=None)
tube('hook', [(-1.5, 0, 72.3), (-1, 0, 73.4), (1, 0, 73.4), (1.5, 0, 72.3)], 0.25, 'plastic', 10, ymin=None)
tube('pole', [(0, 1.2, 74), (0, 1.2, 90)], 0.4, 'metal', 12, ymin=None)
# câmara de gotejamento
CH = tube('chamber', [(0, 0, 50.8), (0, 0, 44.5)], 0.8, 'plastic', 28, ymin=None)
CL = tube('chliq', [(0, 0, 46.6), (0, 0, 44.6)], 0.74, 'soro', 28, ymin=None)
tube('spike', [(0, 0, 51), (0, 0, 49.6)], 0.12, 'plastic', 10, ymin=None)
bmd = bmesh.new(); bmesh.ops.create_uvsphere(bmd, u_segments=16, v_segments=10, radius=0.16)
DROP = mesh_obj('drop', [v.co.copy() for v in bmd.verts], [[v.index for v in f.verts] for f in bmd.faces], 'soro'); bmd.free()
# tubo até o braço
def bez(p0, p1, p2, p3, n): return [p0 * (1 - u) ** 3 + p1 * 3 * u * (1 - u) ** 2 + p2 * 3 * u * u * (1 - u) + p3 * u ** 3 for u in np.linspace(0, 1, n)]
TP = bez(V((0, 0, 44.4)), V((0, -1, 22)), V((4, -8, 12)), V((15, -3, 8.2)), 60) + bez(V((15, -3, 8.2)), V((18, -1.5, 7.3)), V((19.5, -0.6, 6.6)), V((21, 0, 6.15)), 20)[1:]
tube('tubo', TP, 0.22, 'plastic', 14, ymin=None); tube('tubol', TP, 0.16, 'soro', 12, ymin=None)
TL = [0.0]
for a, b_ in zip(TP, TP[1:]): TL.append(TL[-1] + (b_ - a).length)
def tube_at(s):
    s = min(max(s, 0), TL[-1])
    for i in range(len(TL) - 1):
        if TL[i + 1] >= s: k = (s - TL[i]) / max(1e-6, TL[i + 1] - TL[i]); return TP[i].lerp(TP[i + 1], k)
    return TP[-1]
PUL = tube('pulse', [(0, 0, 0), (0, 0, 1.6)], 0.165, 'pulse', 12, ymin=None)
# braço deitado no lençol, ao longo de x (punho em x=30)
ARMV = []; ARMF = []; NZ, NT = 80, 40
for i in range(NZ):
    x = -10 + 45 * i / (NZ - 1)
    for k in range(NT):
        th = 2 * math.pi * k / NT; r = 2.6 + 0.9 * sstep(25, -5, x) + 0.15 * math.sin(th * 2)
        ARMV.append((x, 1.25 * r * math.cos(th), 3.0 + r * math.sin(th) * 0.92))
for i in range(NZ - 1):
    for k in range(NT): a = i * NT + k; b_ = i * NT + (k + 1) % NT; ARMF.append((a, b_, b_ + NT, a + NT))
mesh_obj('arm', ARMV, ARMF, 'armskin')
SH = mesh_obj('sheet', [(-900, -900, 0.5), (900, -900, 0.5), (900, 900, 0.5), (-900, 900, 0.5)], [(0, 1, 2, 3)], 'sheet', smooth=False)
# acesso: hub + curativo transparente
tube('cath', [(21, 0, 6.15), (24, 0, 5.62)], 0.35, 'hub', 16, ymin=None)
tube('wing', [(22.5, -1.1, 5.72), (22.5, 1.1, 5.72)], 0.12, 'hub', 8, ymin=None)
mesh_obj('tape', [(20.2, -2.3, 5.5), (25.8, -2.3, 5.46), (25.8, 2.3, 5.46), (20.2, 2.3, 5.5)], [(0, 1, 2, 3)], 'tape', smooth=False)

# ---------- luz e câmera ----------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; wn = w.node_tree; bg = wn.nodes['Background']
tcw = wn.nodes.new('ShaderNodeTexCoord'); sw = wn.nodes.new('ShaderNodeSeparateXYZ'); wn.links.new(tcw.outputs['Generated'], sw.inputs[0])
gw = wn.nodes.new('ShaderNodeValToRGB'); wn.links.new(sw.outputs['Z'], gw.inputs[0]); e = gw.color_ramp.elements
e[0].position = 0.45; e[0].color = (*L3((0.86, 0.9, 0.93)), 1); e[1].position = 0.7; e[1].color = (*L3((0.95, 0.97, 1.0)), 1)
wn.links.new(gw.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0
def light(kind, name, loc, energy, size, color, target):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == 'AREA': ld.size = size
    ob = bpy.data.objects.new(name, ld); COL.objects.link(ob); ob.location = loc
    ob.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return ob
light('AREA', 'key', (30, -30, 110), 1.0e6, 80, (0.96, 0.98, 1.0), (10, 0, 20))
light('AREA', 'fill', (-60, -50, 30), 3.5e5, 60, (0.92, 0.96, 1.0), (10, 0, 20))
light('AREA', 'rim', (20, 60, 70), 4e5, 40, (1.0, 0.98, 0.95), (5, 0, 40))
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COL.objects.link(CAM); sc.camera = CAM
CAM.data.sensor_fit = 'VERTICAL'; CAM.data.sensor_height = 24; CAM.data.clip_start = 0.1; CAM.data.clip_end = 2000; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 3.2
def look(pos, tgt, lens):
    CAM.location = pos; d = V(tgt) - V(pos); CAM.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); CAM.data.lens = lens; CAM.data.dof.focus_distance = d.length
LBL = []
def state(t):
    # gotas: uma a cada 0,55 s; cai com gravidade (z = z0 - g t²/2), a primeira no "Picou"
    ph = (t - 29.3) % 0.55; g = 981.0
    if ph < 0.25: DROP.location = (0, 0, 49.45); s_ = 0.4 + 2.4 * ph; DROP.scale = (s_, s_, s_ * (1 + 0.6 * ph))   # gota cresce na ponta
    else:
        tf = ph - 0.25; z = 49.45 - 0.5 * g * tf * tf
        DROP.location = (0, 0, z) if z > 46.7 else (0, 0, -100); DROP.scale = (1.0, 1.0, 1.25)
    CL.scale = (1, 1, 1 + 0.01 * math.sin(t * 20))
    # o "pulso" de soro desce pelo tubo e chega ao acesso no "soro" (31,64 s)
    u = ease((t - 29.6) / 2.0); s = TL[-1] * u
    a = tube_at(s); b_ = tube_at(s + 1.6); PUL.location = a; PUL.rotation_euler = (b_ - a).to_track_quat('Z', 'Y').to_euler(); PUL.hide_render = t < 29.6
    # câmera: começa na bolsa, inclina para baixo acompanhando a gota e o soro no tubo, termina no acesso
    tg0 = V((0, 0, 56)); tg1 = V((0, 0, 47.5)); tg2 = a
    k1 = ease((t - 29.25) / 0.8)
    tg = tg0.lerp(tg1, k1) if t < 30.05 else tg1.lerp(tg2, ease((t - 30.05) / 0.5))
    off = V((10, -48, 8)).lerp(V((7, -26, 9)), ease((t - 29.25) / 2.6))
    look(tg + off, tg, 50)
exec(open(os.path.join(HERE, '_render.py')).read())
print('HOSPITAL OK')
