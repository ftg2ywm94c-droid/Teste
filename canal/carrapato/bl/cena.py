# Carrapato no braço: carrapato-estrela (Amblyomma sculptum, fêmea) realista no antebraço, pasto claro desfocado atrás;
# mundo B = a pele em corte com o hipostômio cravado, cone de cimento, pocinha de sangue e terminação nervosa.
# Reaproveita os materiais e o bloco de pele em corte da farpa (canal/farpa/bl/cena.py) e troca o dedo pelo braço.
# Unidade: centímetro. Mundo A (braço) perto da origem; mundo B (corte) em BX.
import os, math
_FARPA = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'farpa', 'bl', 'cena.py')
_src = open(_FARPA).read()
# pele do antebraço no corte: sem as cristas da digital e sem os ductos em espiral da ponta do dedo
_src = _src.replace("def zsurf(x, y): return 0.008 * (math.cos(2 * math.pi * (x + 0.18 * math.sin(y * 2.2) + 0.05 * y * y) / 0.085) - 0.6) + 0.003 * math.sin(x * 37 + y * 13)",
                    "def zsurf(x, y): return 0.004 * math.sin(x * 23 + y * 7) + 0.003 * math.sin(-x * 11 + y * 19) + 0.0015 * math.sin(x * 61 + y * 3)")
_src = _src.replace('XB, YB = 1.4, 1.6', 'XB, YB = 2.4, 1.6').replace('np.linspace(-XB, XB, 561)', 'np.linspace(-XB, XB, 801)')
_src = _src.replace("for k, x0 in enumerate([-1.08, -0.72, -0.18, 0.36, 0.72, 1.08]):", "for k, x0 in enumerate([]):")
__file_carrapato__ = os.path.abspath(__file__)
__file__ = _FARPA
exec(_src)
__file__ = __file_carrapato__
import bpy, bmesh, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion

# ---------------- tira tudo o que é só da farpa ----------------
def kill(o):
    for ch in list(o.children): kill(ch)
    bpy.data.objects.remove(o, do_unlink=True)
for o in [FINGER, BOARD, SPL, SPL_B, SPL_OUT, PUS, TWZ, MINICAP, MINISPL] + CELLS + CAPS + FLAKES + [KEY, RIM, FILL, FRONT, BOUNCE]:
    if o.name in bpy.data.objects: kill(o)
for o in list(bpy.data.objects):
    if o.name.startswith('tweezers') or o.name.startswith('tw'): kill(o)

# ================= MATERIAIS DO CARRAPATO =================
# quitina castanho-avermelhada; escudo com o desenho creme do carrapato-estrela; corpo atrás do escudo coriáceo e enrugado
ENG = None
m, nt, out = node_mat('tick'); co = texco(nt)
sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co, sp.inputs[0])
# máscara do escudo: elipse na frente do dorso (espaço do objeto: comprimento do corpo = 1, frente em +X)
dsc = dist_from(nt, (0.27, 0.0, 0.25), (1 / 0.23, 1 / 0.25, 0.0))
scm = ramp(nt, dsc, [(0.97, (1, 1, 1)), (0.985, (0, 0, 0))])
upm = nt.nodes.new('ShaderNodeMapRange'); upm.inputs['From Min'].default_value = 0.02; upm.inputs['From Max'].default_value = 0.06; nt.links.new(sp.outputs['Z'], upm.inputs['Value'])
scutum = math_(nt, 'MULTIPLY', scm.outputs['Color'], upm.outputs['Result'])
orn = noise(nt, 5.5, 6, 0.62, co); orn2 = noise(nt, 22, 4, 0.5, co)
ovr = nt.nodes.new('ShaderNodeTexVoronoi'); ovr.feature = 'DISTANCE_TO_EDGE'; ovr.inputs['Scale'].default_value = 9; ovr.inputs['Randomness'].default_value = 0.8; nt.links.new(co, ovr.inputs['Vector'])
ornm = ramp(nt, math_(nt, 'MULTIPLY_ADD', orn2.outputs['Fac'], 0.25, math_(nt, 'MULTIPLY_ADD', ovr.outputs['Distance'], -0.9, orn.outputs['Fac'])), [(0.58, (0, 0, 0)), (0.63, (1, 1, 1))])
brown = mixc(nt, 0.3, (0.4, 0.17, 0.08), noise(nt, 14, 5, 0.6, co).outputs['Color'], 'OVERLAY')
dark = mixc(nt, 0.25, (0.46, 0.17, 0.05), noise(nt, 9, 5, 0.6, co).outputs['Color'], 'OVERLAY')
cream = mixc(nt, 0.2, (0.72, 0.64, 0.5), noise(nt, 30, 4, 0.5, co).outputs['Color'], 'OVERLAY')
sc_col = mixc(nt, ornm.outputs['Color'], brown, cream)
col = mixc(nt, scutum, dark, sc_col)
# ingurgitado (ENG 0..1): cinza-azulado liso e brilhante fora do escudo
engv = value(nt, 'ENG', 0.0)
engf = math_(nt, 'MULTIPLY', engv, math_(nt, 'SUBTRACT', 1.0, scutum))
col = mixc(nt, engf, col, (0.52, 0.55, 0.6))
# rugas do aloescudo: sulcos finos que acompanham o contorno do corpo (dobras da cutícula), mais escuros no fundo
mpr = nt.nodes.new('ShaderNodeMapping'); mpr.inputs['Scale'].default_value = (2.0, 2.8, 0.0); mpr.inputs['Location'].default_value = (0.1, 0.0, 0.0); nt.links.new(co, mpr.inputs['Vector'])
wr = nt.nodes.new('ShaderNodeTexWave'); wr.wave_type = 'RINGS'; wr.rings_direction = 'SPHERICAL'; wr.inputs['Scale'].default_value = 13; wr.inputs['Distortion'].default_value = 11.0; wr.inputs['Detail'].default_value = 4; wr.inputs['Detail Scale'].default_value = 3.0; nt.links.new(mpr.outputs[0], wr.inputs['Vector'])
wr2 = nt.nodes.new('ShaderNodeTexWave'); wr2.bands_direction = 'X'; wr2.inputs['Scale'].default_value = 45; wr2.inputs['Distortion'].default_value = 9; wr2.inputs['Detail'].default_value = 5; nt.links.new(co, wr2.inputs['Vector'])
fold = ramp(nt, mixc(nt, 0.45, wr.outputs['Fac'], wr2.outputs['Fac']), [(0.15, (0, 0, 0)), (0.5, (0.8, 0.8, 0.8)), (0.85, (1, 1, 1))])
# pontuações do escudo: poços pequenos e densos, mais escuros por dentro
pun = nt.nodes.new('ShaderNodeTexVoronoi'); pun.inputs['Scale'].default_value = 150; pun.inputs['Randomness'].default_value = 1.0; nt.links.new(co, pun.inputs['Vector'])
punm = ramp(nt, pun.outputs['Distance'], [(0.0, (0, 0, 0)), (0.22, (1, 1, 1))])
# pontinhos castanhos dentro do esmalte creme
spk = ramp(nt, noise(nt, 60, 3, 0.5, co).outputs['Fac'], [(0.62, (1, 1, 1)), (0.68, (0, 0, 0))])
col = mixc(nt, math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', scutum, ornm.outputs['Color']), math_(nt, 'SUBTRACT', 1.0, spk.outputs['Color'])), col, (0.5, 0.26, 0.12))
cav = mixc(nt, scutum, fold.outputs['Color'], punm.outputs['Color'])         # 0 no fundo do sulco/poço
col = mixc(nt, math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', 1.0, cav), 0.3), col, (0.16, 0.05, 0.02))
hgt = mixc(nt, engf, cav, (0.73, 0.73, 0.73))
rg = math_(nt, 'MULTIPLY_ADD', noise(nt, 40, 4, 0.5, co).outputs['Fac'], 0.2, math_(nt, 'MULTIPLY_ADD', scutum, -0.18, 0.46))
rg = math_(nt, 'MULTIPLY_ADD', math_(nt, 'SUBTRACT', 0.12, rg), engf, rg)
bt = P(nt, **{'Coat Weight': 0.25, 'Coat Roughness': 0.22, 'Subsurface Weight': 0.3, 'Subsurface Radius': (1.0, 0.35, 0.15), 'Subsurface Scale': 0.02, 'Specular IOR Level': 0.5, 'Sheen Weight': 0.1, 'Sheen Roughness': 0.4, 'Sheen Tint': (1.0, 0.8, 0.6, 1)})
nt.links.new(col, bt.inputs['Base Color']); nt.links.new(rg, bt.inputs['Roughness'])
hgt = mixc(nt, 0.25, hgt, noise(nt, 220, 6, 0.65, co).outputs['Fac'], 'OVERLAY')
bpt = bump(nt, hgt, 0.5, 0.004); nt.links.new(bpt.outputs['Normal'], bt.inputs['Normal'])
# raio-X do corpo (cena 4): mistura com vidro levemente fosco
xr = value(nt, 'TXR', 0.0); gl = nt.nodes.new('ShaderNodeBsdfGlass'); gl.inputs['Roughness'].default_value = 0.25; gl.inputs['Color'].default_value = (0.95, 0.88, 0.82, 1)
mxs = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(xr, mxs.inputs[0]); nt.links.new(bt.outputs[0], mxs.inputs[1]); nt.links.new(gl.outputs[0], mxs.inputs[2]); nt.links.new(mxs.outputs[0], out.inputs[0])
# patas: castanho com anéis claros na ponta de cada segmento (índice 1)
m, nt, out = node_mat('leg'); co = texco(nt)
bl_ = P(nt, **{'Roughness': 0.5, 'Coat Weight': 0.12, 'Coat Roughness': 0.3, 'Subsurface Weight': 0.2, 'Subsurface Radius': (1, 0.4, 0.2), 'Subsurface Scale': 0.006, 'Sheen Weight': 0.3, 'Sheen Roughness': 0.4})
lp = nt.nodes.new('ShaderNodeTexVoronoi'); lp.inputs['Scale'].default_value = 400; nt.links.new(co, lp.inputs['Vector'])
lpm = ramp(nt, lp.outputs['Distance'], [(0.0, (0, 0, 0)), (0.25, (1, 1, 1))])
lc = mixc(nt, 0.35, (0.34, 0.15, 0.06), noise(nt, 40, 4, 0.5, co).outputs['Color'], 'OVERLAY')
lc = mixc(nt, math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', 1.0, lpm.outputs['Color']), 0.4), lc, (0.12, 0.05, 0.02))
nt.links.new(lc, bl_.inputs['Base Color'])
bpl = bump(nt, mixc(nt, 0.4, lpm.outputs['Color'], noise(nt, 300, 5, 0.6, co).outputs['Fac']), 0.9, 0.0015); nt.links.new(bpl.outputs['Normal'], bl_.inputs['Normal']); nt.links.new(bl_.outputs[0], out.inputs[0])
simple('legpale', (0.52, 0.37, 0.23), 0.5, 0.25, (1, 0.6, 0.3), 0.12, 0.005, 300)
_mm = bpy.data.materials['leg'].copy(); _mm.name = 'mouth'
simple('hypo', (0.4, 0.2, 0.1), 0.3, 0.2, (1, 0.5, 0.3), 0.35, 0.005, 400)        # mesma família de cor do corpo
# cimento: branco-leitoso translúcido
m, nt, out = node_mat('cement'); co = texco(nt)
bc = P(nt, **{'Base Color': (*L3((0.92, 0.89, 0.78)), 1), 'Roughness': 0.5, 'Subsurface Weight': 0.85, 'Subsurface Radius': (1, 0.95, 0.8), 'Subsurface Scale': 0.06, 'Transmission Weight': 0.25, 'Coat Weight': 0.4, 'Coat Roughness': 0.15})
cn = noise(nt, 30, 6, 0.65, co); cn2 = noise(nt, 120, 4, 0.5, co)
nt.links.new(mixc(nt, 0.25, (0.92, 0.89, 0.78), cn.outputs['Color'], 'OVERLAY'), bc.inputs['Base Color'])
bpc = bump(nt, mixc(nt, 0.4, cn.outputs['Fac'], cn2.outputs['Fac']), 0.5, 0.006); nt.links.new(bpc.outputs['Normal'], bc.inputs['Normal']); nt.links.new(bc.outputs[0], out.inputs[0])
# pocinha de sangue: vermelho com volume
m, nt, out = node_mat('pool'); co = texco(nt)
bpo = P(nt, **{'Base Color': (*L3((0.55, 0.03, 0.04)), 1), 'Roughness': 0.12, 'Subsurface Weight': 0.6, 'Subsurface Radius': (1, 0.15, 0.1), 'Subsurface Scale': 0.03, 'Coat Weight': 0.8, 'Coat Roughness': 0.05})
bpp = bump(nt, noise(nt, 40, 4, 0.5, co).outputs['Fac'], 0.15, 0.004); nt.links.new(bpp.outputs['Normal'], bpo.inputs['Normal']); nt.links.new(bpo.outputs[0], out.inputs[0])
# nervo: creme, com brilho quente quando "sente" (NERVE 0..1)
m, nt, out = node_mat('nerve'); co = texco(nt)
bn = P(nt, **{'Base Color': (*L3((0.95, 0.88, 0.7)), 1), 'Roughness': 0.35, 'Subsurface Weight': 0.6, 'Subsurface Radius': (1, 0.85, 0.6), 'Subsurface Scale': 0.01, 'Emission Color': (1.0, 0.75, 0.35, 1)})
nv = value(nt, 'NERVE', 0.0); nt.links.new(math_(nt, 'MULTIPLY', nv, 3.0), bn.inputs['Emission Strength'])
nt.links.new(bn.outputs[0], out.inputs[0])
# pelos do braço
m, nt, out = node_mat('hair'); hb = nt.nodes.new('ShaderNodeBsdfHairPrincipled'); hb.parametrization = 'MELANIN'
hb.inputs['Melanin'].default_value = 0.55; hb.inputs['Melanin Redness'].default_value = 0.45; hb.inputs['Roughness'].default_value = 0.35; nt.links.new(hb.outputs[0], out.inputs[0])
# capim do pasto: verde-claro amarelado, translúcido ao sol
m, nt, out = node_mat('grass'); hi = nt.nodes.new('ShaderNodeHairInfo')
gc = ramp(nt, hi.outputs['Random'], [(0.0, (0.5, 0.64, 0.28)), (0.5, (0.66, 0.74, 0.36)), (1.0, (0.82, 0.8, 0.5))])
gt = mixc(nt, math_(nt, 'MULTIPLY', hi.outputs['Intercept'], 0.35), gc.outputs['Color'], (0.9, 0.86, 0.6))
bg_ = P(nt, **{'Roughness': 0.5, 'Subsurface Weight': 0.3, 'Subsurface Radius': (0.6, 1.0, 0.3), 'Subsurface Scale': 0.2})
nt.links.new(gt, bg_.inputs['Base Color']); nt.links.new(bg_.outputs[0], out.inputs[0])
simple('ground', (0.5, 0.5, 0.3), 0.8)
# pele do braço: a pele da farpa sem a digital (a máscara da polpa desligada)
armm = bpy.data.materials['skin'].copy(); armm.name = 'armskin'
armm.node_tree.nodes['PADM'].inputs['From Min'].default_value = 90.0
for n in armm.node_tree.nodes:
    if n.type == 'MAPPING' and tuple(n.inputs['Scale'].default_value) == (3.6, 3.6, 3.6): n.inputs['Scale'].default_value = (11.0, 11.0, 11.0); armm.node_tree.nodes['PADM'].inputs['From Max'].default_value = 91.0

# ================= O CARRAPATO =================
def tick_body(name, eng=0.0):
    """Idiossoma: comprimento 1 (x de -0.5 a 0.5), frente em +X, festões na borda de trás, sulco marginal; eng = ingurgitamento."""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=64, radius=1)
    V = []
    for v in bm.verts:
        c = v.co; az = math.atan2(c.y, c.x); rho = math.sqrt(c.x ** 2 + c.y ** 2)
        a = 0.5 * (1 + 0.5 * eng); b_ = 0.36 * (0.72 + 0.32 * (0.5 - 0.5 * c.x) ** 0.8) * (1 + 0.55 * eng) / (1 - 0.0 * eng)
        r = 1.0
        rear = max(0.0, (abs(az) - 1.95) / (math.pi - 1.95))
        if rear > 0 and eng < 0.6:
            r -= (1 - eng / 0.6) * 0.035 * rear * max(0.0, math.cos(az * 11.0 / 2 * 2)) ** 10      # sulcos entre os festões
        if c.z > 0:
            h = (0.085 + 0.55 * eng) * (1 - 0.1 * c.x)
            ring = math.exp(-((rho - 0.84) / 0.045) ** 2) * (1 - eng)                                # sulco marginal
            z = c.z * h - 0.012 * ring
        else:
            z = c.z * (0.035 + 0.3 * eng)
        V.append(Vector((c.x * a * r, c.y * b_ * r, z)))
    F = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
    return mesh_obj(name, V, F, 'tick')
def ttube(path, radii, n=12, mats=None):
    """Tubo com raios por ponto; mats: índice de material por segmento."""
    P_ = [Vector(p) for p in path]; V = []; F = []; FM = []
    for i, p in enumerate(P_):
        t = (P_[min(i + 1, len(P_) - 1)] - P_[max(i - 1, 0)]).normalized(); up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        a = t.cross(up).normalized(); b2 = a.cross(t).normalized()
        for k in range(n):
            th = 2 * math.pi * k / n; V.append(p + a * radii[i] * math.cos(th) + b2 * radii[i] * math.sin(th) * 0.9)
    for i in range(len(P_) - 1):
        for k in range(n):
            a0 = i * n + k; a1 = i * n + (k + 1) % n; F.append((a0, a1, a1 + n, a0 + n)); FM.append(mats[i] if mats else 0)
    c0 = len(V); V.append(P_[0]); c1 = len(V); V.append(P_[-1])
    for k in range(n): F.append(((k + 1) % n, k, c0)); FM.append(FM[0] if FM else 0); a0 = (len(P_) - 1) * n; F.append((a0 + k, a0 + (k + 1) % n, c1)); FM.append(FM[-1] if FM else 0)
    return V, F, FM
def bez(p0, p1, p2, n):
    return [p0 * (1 - u) ** 2 + p1 * 2 * u * (1 - u) + p2 * u * u for u in np.linspace(0, 1, n)]
LEG_BASE = [(0.3, 0.13), (0.17, 0.17), (0.04, 0.19), (-0.1, 0.19)]
LEG_AZ = [38, 72, 108, 142]
def leg_path(M, side, i, ground, lift=0.0, scale=1.0, foot_clamp=None):
    """Pontos de uma pata em coordenadas do mundo: coxa, trocânter, fêmur (sobe), joelho, tíbia, tarso (desce até o chão)."""
    bx, by = LEG_BASE[i]; az = math.radians(LEG_AZ[i]); L = (1.12 if i in (0, 3) else 1.0) * scale
    d = Vector((math.cos(az), side * math.sin(az), 0.0)); Ml = M.to_3x3()
    p0 = M @ Vector((bx, side * by, -0.035)); dw = (Ml @ d); dw.z = 0; dw.normalize(); sz = Ml.median_scale if hasattr(Ml, 'median_scale') else M.to_scale()[0]
    s = M.to_scale()[0] * L * 0.9
    p1 = p0 + dw * 0.06 * s + Vector((0, 0, 0.015 * s))
    p2 = p1 + dw * 0.2 * s + Vector((0, 0, 0.085 * s))           # joelho
    p4 = p2 + dw * 0.3 * s
    if foot_clamp: p4 = foot_clamp(p4)
    p4.z = ground(p4.x, p4.y) + 0.004 * s + lift * s
    p3 = p2.lerp(p4, 0.6); p3.z = p4.z + 0.045 * s
    segs = [bez(p0, p0.lerp(p1, 0.5) + Vector((0, 0, 0.01 * s)), p1, 4), bez(p1, p1.lerp(p2, 0.5) + Vector((0, 0, 0.02 * s)), p2, 9),
            bez(p2, p2.lerp(p3, 0.5) + Vector((0, 0, 0.015 * s)), p3, 8), bez(p3, p3.lerp(p4, 0.5) + Vector((0, 0, 0.012 * s)), p4, 8)]
    return segs, s
def build_legs(name, M, ground, lifts=None, foot_clamp=None, hide=()):
    V = []; F = []; FM = []
    rr = [(0.038, 0.032), (0.034, 0.026), (0.026, 0.02), (0.02, 0.008)]
    for side in (1, -1):
        for i in range(4):
            if (side, i) in hide: continue
            segs, s = leg_path(M, side, i, ground, (lifts or {}).get((side, i), 0.0), foot_clamp=foot_clamp)
            for k, seg in enumerate(segs):
                nseg = len(seg); rad = [s * (rr[k][0] + (rr[k][1] - rr[k][0]) * j / (nseg - 1)) * (0.9 + (0.16 if k in (1, 2) else 0.08) * math.sin(math.pi * j / (nseg - 1)) ** 0.7) for j in range(nseg)]
                mats = [1 if (j >= (nseg - 1) * 0.86 and k > 0) else 0 for j in range(nseg - 1)]
                v, f, fm = ttube(seg, rad, 10, mats); o = len(V); V += v; F += [[x + o for x in ff] for ff in f]; FM += fm
            # garrinhas: dois ganchos na ponta do tarso
            tip = segs[3][-1]; dirt = (segs[3][-1] - segs[3][-2]).normalized()
            for sgn in (1, -1):
                sd = dirt.cross(Vector((0, 0, 1))).normalized() * sgn
                cl = [tip, tip + dirt * 0.02 * s + sd * 0.01 * s, tip + dirt * 0.03 * s + sd * 0.012 * s - Vector((0, 0, 0.012 * s))]
                v, f, fm = ttube(cl, [0.006 * s, 0.004 * s, 0.001 * s], 6, [1, 1]); o = len(V); V += v; F += [[x + o for x in ff] for ff in f]; FM += fm
    ob = mesh_obj(name, V, F, 'leg'); ob.data.materials.append(bpy.data.materials['legpale'])
    for p, mi in zip(ob.data.polygons, FM): p.material_index = mi
    return ob
def build_mouth(name, s_hypo=1.0, palps=(1, -1)):
    """Capítulo em espaço local do corpo: base, dois palpos abertos para os lados, hipostômio com dentinhos para trás."""
    V = []; F = []; FM = []
    def add(v, f, fm):
        o = len(V); V.extend(v); F.extend([[x + o for x in ff] for ff in f]); FM.extend(fm)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1)
    add([Vector((0.54 + c.x * 0.08, c.y * 0.1, -0.005 + c.z * 0.045)) for c in [v.co for v in bm.verts]], [[v.index for v in f.verts] for f in bm.faces], [0] * len(bm.faces)); bm.free()
    for sgn in palps:    # palpos: compridos, achatados, abertos para fora encostando na pele
        pp = bez(Vector((0.56, sgn * 0.05, -0.01)), Vector((0.64, sgn * 0.13, -0.02)), Vector((0.7, sgn * 0.2, -0.035)), 10)
        add(*ttube(pp, [0.026, 0.03, 0.032, 0.032, 0.03, 0.028, 0.026, 0.022, 0.016, 0.006], 10, [0] * 9))
    dh = Vector((math.cos(math.radians(-38)), 0, math.sin(math.radians(-38))))
    h0 = Vector((0.6, 0, -0.02)); Lh = 0.24 * s_hypo
    hp = [h0 + dh * Lh * u for u in np.linspace(0, 1, 12)]
    add(*ttube(hp, [0.034 - 0.024 * u ** 1.5 for u in np.linspace(0, 1, 12)], 12, [1] * 11))
    # dentinhos virados para trás: fileiras de cones pequenos nas laterais e embaixo
    ax = dh; sd = Vector((0, 1, 0)); dn = ax.cross(sd).normalized()
    for row in range(7):
        u = 0.18 + 0.11 * row; c = h0 + ax * Lh * u; rad = 0.034 - 0.024 * u ** 1.5
        for col_ in range(-2, 3):
            ang = col_ * 0.55; nrm = (-dn * math.cos(ang) + sd * math.sin(ang)).normalized()   # dentes na face de baixo (ventral)
            base = c + nrm * rad * 0.9; tipp = base + nrm * 0.02 - ax * 0.026
            bb = [base + (sd if abs(col_) < 2 else dn) * 0.006, base - ax * 0.006, base - (sd if abs(col_) < 2 else dn) * 0.006, base + ax * 0.006]
            v = bb + [tipp]; f = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]
            add(v, f, [1] * 4)
    # quelíceras: um par de hastes por cima do hipostômio, cada uma com o dígito em gancho na ponta (cortam a pele)
    for sgn in (1, -1):
        cp = [h0 + dn * (0.034 + 0.008) + sd * sgn * 0.017 + ax * Lh * 0.82 * u - dn * 0.02 * u ** 2 for u in np.linspace(0, 1, 10)]
        add(*ttube(cp, [0.017 - 0.006 * u for u in np.linspace(0, 1, 10)], 10, [0] * 9))
        tip_c = cp[-1]
        for j, (side, back) in enumerate(((1.0, 0.0), (0.6, 0.35))):
            base = tip_c + ax * 0.004 * (1 - j); hook = base + ax * 0.03 * (1 - back) + sd * sgn * 0.016 * side - ax * 0.012 * back - dn * 0.012
            mid = base.lerp(hook, 0.5) + dn * 0.006
            add(*ttube([base, mid, hook], [0.008, 0.006, 0.0015], 6, [1, 1]))
    ob = mesh_obj(name, V, F, 'mouth'); ob.data.materials.append(bpy.data.materials['hypo'])
    for p, mi in zip(ob.data.polygons, FM): p.material_index = mi
    return ob, h0 + dh * Lh, dh
def setae(ob, count, length):
    """Pelinhos curtos e finos (cerdas) saindo da quitina."""
    ob.modifiers.new('setae', 'PARTICLE_SYSTEM'); st = ob.particle_systems[-1].settings
    st.type = 'HAIR'; st.count = count; st.hair_length = length; st.use_advanced_hair = False
    st.root_radius = 1.0; st.tip_radius = 0.1; st.radius_scale = length * 0.05; st.hair_step = 3; st.child_type = 'NONE'
    ob.data.materials.append(bpy.data.materials['legpale']); st.material = len(ob.data.materials)
class Tick:
    def __init__(self, name, scale, loc, pitch_deg, yaw_deg, ground, foot_clamp=None, hide_legs=(), palps=(1, -1)):
        self.name = name; self.ground = ground; self.foot_clamp = foot_clamp; self.hide_legs = hide_legs
        self.root = bpy.data.objects.new(name, None); COL.objects.link(self.root)
        self.root.location = loc; self.root.rotation_euler = (0, math.radians(pitch_deg), math.radians(yaw_deg)); self.root.scale = (scale,) * 3
        self.body = tick_body(name + '_body'); self.body.parent = self.root
        self.body.modifiers.new('sub', 'SUBSURF').levels = 1
        setae(self.body, 1800, 0.016 * scale)
        self.mouth, self.tip_l, self.dh_l = build_mouth(name + '_mouth', palps=palps); self.mouth.parent = self.root
        self.legs = None; self.update_legs()
    def update_legs(self, lifts=None):
        if self.legs: kill(self.legs)
        bpy.context.view_layer.update()
        self.legs = build_legs(self.name + '_legs', self.root.matrix_world.copy(), self.ground, lifts, self.foot_clamp, self.hide_legs)
        setae(self.legs, 2600, 0.03 * self.root.scale[0])
    def tip_world(self):
        bpy.context.view_layer.update(); return self.root.matrix_world @ self.tip_l

# ================= MUNDO A: ANTEBRAÇO NA GRAMA =================
RARM = 3.6
def arm_z(x, y): return math.sqrt(max(0.0, RARM ** 2 - y * y)) - RARM
nx_, ny_ = 241, 161; V = []; F = []
for j in range(ny_):
    for i in range(nx_):
        x = -12 + 24 * i / (nx_ - 1); a = -1.25 + 2.5 * j / (ny_ - 1); y = RARM * math.sin(a)
        V.append((x, y, arm_z(x, y)))
for j in range(ny_ - 1):
    for i in range(nx_ - 1): k = j * nx_ + i; F.append((k, k + 1, k + 1 + nx_, k + nx_))
ARM = mesh_obj('arm', V, F, 'armskin')
# pelinhos do antebraço: deitados apontando para o punho (+X), mais ralos perto do carrapato
vg = ARM.vertex_groups.new(name='dens')
for v in ARM.data.vertices:
    d = math.hypot(v.co.x, v.co.y); vg.add([v.index], (0.0 if d < 0.33 else min(1.0, (d - 0.33) / 0.3)) * (1.0 if abs(v.co.x) < 8 and abs(v.co.y) < 3 else 0.0) * (0.0 if 1.75 < v.co.x < 4.05 else 1.0) * (0.0 if math.hypot(v.co.x - 0.2, v.co.y - 1.4) < 0.55 else 1.0), 'REPLACE')   # sem pelos sob a pulseira do relógio
ARM.modifiers.new('hair', 'PARTICLE_SYSTEM'); ps = ARM.particle_systems[0]; pst = ps.settings
pst.type = 'HAIR'; pst.count = 2600; pst.hair_length = 0.75; pst.use_advanced_hair = True; pst.normal_factor = 0.18; pst.object_align_factor = (0.6, 0.05, 0.0)
pst.factor_random = 0.25; pst.material_slot = 'hair' if False else pst.material_slot
ARM.data.materials.append(bpy.data.materials['hair']); pst.material = 2
pst.root_radius = 1.0; pst.tip_radius = 0.15; pst.radius_scale = 0.0022; pst.hair_step = 6; pst.display_step = 3
pst.rendered_child_count = 0; pst.child_type = 'NONE'
ps.vertex_group_density = 'dens'; ps.seed = 3
# pasto atrás: capim claro, longe e desfocado
GROUND = mesh_obj('ground', [(-90, 5, -4.5), (90, 5, -4.5), (90, 140, -4.5), (-90, 140, -4.5)], [(0, 1, 2, 3)], 'ground')
GROUND.modifiers.new('grass', 'PARTICLE_SYSTEM'); gps = GROUND.particle_systems[0]; gs = gps.settings
gs.type = 'HAIR'; gs.count = 9000; gs.hair_length = 7.0; gs.use_advanced_hair = True; gs.normal_factor = 6.0; gs.factor_random = 2.2; gs.tangent_factor = 1.5; gs.tangent_phase = 0.5
gs.root_radius = 1.0; gs.tip_radius = 0.0; gs.radius_scale = 0.12; gs.hair_step = 4
GROUND.data.materials.append(bpy.data.materials['grass']); gs.material = 2
gs.child_type = 'SIMPLE'; gs.rendered_child_count = 6; gs.child_radius = 1.2; gs.roughness_1 = 0.6; gs.roughness_endpoint = 1.2; gs.roughness_2 = 0.3; gs.kink = 'WAVE'; gs.kink_amplitude = 0.4; gs.kink_frequency = 1.2; gps.seed = 7
gs.use_hair_bspline = True
# o carrapato: corpo de 0,42 cm, inclinado com a cabeça para baixo, boca cravada na pele
TICK_A = Tick('tickA', 0.42, Vector((0.0, 0.0, 0.034)), 5, -22, arm_z)

# ================= MUNDO B: O CORTE =================
# carrapato maior no corte (a boca entra na derme); patas do lado da câmera apoiadas na borda do bloco
def zb(x, y): return BX.z + zsurf(x - BX.x, y - BX.y)
def clampB(p): p = p.copy(); p.y = max(p.y, BX.y + 0.06); return p
TICK_B = Tick('tickB', 2.3, BX + Vector((-1.3, -0.1, 0.33)), 10, 0, zb, foot_clamp=clampB, hide_legs=((-1, 0), (-1, 1), (-1, 2), (-1, 3)), palps=(1,))
TB = TICK_B.tip_world()
# cone de cimento em volta do hipostômio, da superfície para dentro
E_T = BX + Vector((TB.x - BX.x - 0.05, -0.0, 0.0))
HB = TICK_B.root.matrix_world.to_3x3() @ TICK_B.dh_l; HB.normalize()
surf_pt = TB - HB * ((TB.z - BX.z) / HB.z)
def cement_mesh():
    """Cone de cimento ao longo do hipostômio, da superfície até perto da ponta; achatado em Y (o corte passa no meio)."""
    V = []; F = []; n = 40; rows = 14; L = (TB - surf_pt).length * 0.8
    a = HB.cross(Vector((0, 1, 0))).normalized(); b2 = Vector((0, 1, 0))
    for i in range(rows):
        u = i / (rows - 1); c = surf_pt - HB * 0.03 + HB * (L + 0.03) * u; r = 0.17 * (1 - u) ** 1.2 + 0.045
        for k in range(n):
            th = 2 * math.pi * k / n; w = 1 + 0.07 * math.sin(th * 5 + u * 9) + 0.03 * math.sin(th * 11 - u * 17 + 1)
            V.append(c + a * r * w * math.cos(th) + b2 * r * w * math.sin(th) * 0.85)
    for i in range(rows - 1):
        for k in range(n): a0 = i * n + k; a1 = i * n + (k + 1) % n; F.append((a0, a1, a1 + n, a0 + n))
    c0 = len(V); V.append(surf_pt - HB * 0.03); c1 = len(V); V.append(surf_pt + HB * L)
    for k in range(n): F.append(((k + 1) % n, k, c0)); a0 = (rows - 1) * n; F.append((a0 + k, a0 + (k + 1) % n, c1))
    return mesh_obj('cement', V, F, 'cement')
CEMENT = cement_mesh(); CEMENT.hide_render = True   # sem o cone branco: a boca aparece como é
# pocinha de sangue aberta na derme na ponta da boca
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1)
rsp = random.Random(2)
V = [Vector((c.x * 0.2 * (1 + 0.1 * math.sin(c.z * 5 + c.y * 3)), c.y * 0.06, c.z * 0.11)) for c in [v.co for v in bm.verts]]; F = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
POOL = mesh_obj('pool', V, F, 'pool'); POOL.location = TB + HB * 0.06; POOL.location.y = TB.y
# terminação nervosa ao lado: fibra creme que sobe da derme funda e se abre perto da epiderme
NV = BX + Vector((-0.12, -0.012, 0.0))
nerve_pts = [NV + Vector((0.05 * math.sin(u * 3), 0, -0.82 + 0.66 * u)) for u in np.linspace(0, 1, 30)]
tube('nerve0', nerve_pts, [0.03 - 0.012 * u for u in np.linspace(0, 1, 30)], 'nerve', 12, ymin=-0.03)
for k, (dx, dz) in enumerate([(-0.09, 0.05), (0.0, 0.07), (0.08, 0.05)]):
    p0 = nerve_pts[-1]; br = [p0 + Vector((dx * u, 0, dz * u + 0.02 * math.sin(u * 3))) for u in np.linspace(0, 1, 10)]
    tube('nerve%d' % (k + 1), br, [0.016 - 0.01 * u for u in np.linspace(0, 1, 10)], 'nerve', 8, ymin=-0.03)

# ================= LUZ E MUNDO =================
# sol de manhã pela esquerda, rim light fria por trás, fill suave do lado da câmera
SUN = light('SUN', 'sun', (-6, -3, 5), 4.2, 0, (1.0, 0.9, 0.76), (0, 0, 0)); SUN.data.angle = math.radians(1.5)
TRIM = light('AREA', 'trim', (-0.8, 2.4, 1.0), 60, 1.2, (0.85, 0.92, 1.0), (0, 0, 0.05))
TFILL = light('AREA', 'tfill', (1.6, -2.6, 0.9), 22, 2.0, (1.0, 0.97, 0.93), (0, 0, 0.05))
# céu claro para os raios de câmera e de luz (sem a foto do jardim)
wn = sc.world.node_tree
for n in list(wn.nodes):
    if n.type == 'TEX_ENVIRONMENT': n.mute = True
lp = [n for n in wn.nodes if n.type == 'MIX_RGB'][0]
gw = [n for n in wn.nodes if n.type == 'VALTORGB'][0]
ge = gw.color_ramp.elements; ge[0].color = (*L3((0.86, 0.85, 0.78)), 1); ge[1].color = (*L3((0.72, 0.84, 0.97)), 1)
wn.links.new(gw.outputs['Color'], lp.inputs['Color2'])
WORLD_BG.inputs['Strength'].default_value = 1.1
sc.cycles.max_bounces = 6
print('CARRAPATO OK', TB)
