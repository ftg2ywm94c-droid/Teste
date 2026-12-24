# Cena realista no Cycles: abelha, aparelho do ferrão, pele com SSS e corte transversal em 3D.
import bpy, bmesh, math, os, random, sys, json
import numpy as np
from mathutils import Vector, Matrix, Quaternion
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'abelha.py')).read().split("# ---------------- pele do antebraço")[0]
exec(SRC)
DT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tex')
sc = bpy.context.scene
for o in list(bpy.data.objects):            # pelos em fita saem: entram pelos de verdade (partículas)
    if o.name.startswith('fur') or (o.name.startswith('leg') and o.name.endswith('F')): bpy.data.objects.remove(o)
def L3(c): return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
def node_mat(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); return m, nt, out
def P(nt, **kw):
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    for k, v in kw.items(): b.inputs[k].default_value = v
    return b
def img(nt, f, non_color=False):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(DT, f), check_existing=True)
    if non_color: t.image.colorspace_settings.name = 'Non-Color'
    return t
def noise(nt, scale, detail=8, rough=0.6, coord=None):
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
    if coord is not None: nt.links.new(coord, n.inputs['Vector'])
    return n
def ramp(nt, inp, stops):
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) > 1: e.remove(e[-1])
    e[0].position, e[0].color = stops[0][0], (*L3(stops[0][1]), 1)
    for p, c in stops[1:]: x = e.new(p); x.color = (*L3(c), 1)
    nt.links.new(inp, r.inputs[0]); return r
def bump(nt, h, strength, dist):
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist; nt.links.new(h, b.inputs['Height']); return b
def texco(nt, kind='Object'):
    return nt.nodes.new('ShaderNodeTexCoord').outputs[kind]
# ---------------- materiais ----------------
# quitina: cor do vértice (listras âmbar), rugosidade variando, verniz suave
m, nt, out = node_mat('cuticle'); vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'
n1 = noise(nt, 900, 6, 0.55, texco(nt)); rr = ramp(nt, n1.outputs['Fac'], [(0.3, (0.28,) * 3), (0.7, (0.5,) * 3)])
b = P(nt, **{'Coat Weight': 0.35, 'Coat Roughness': 0.25, 'Subsurface Weight': 0.15, 'Subsurface Scale': 0.02, 'Specular IOR Level': 0.45})
nt.links.new(vc.outputs['Color'], b.inputs['Base Color']); nt.links.new(rr.outputs['Color'], b.inputs['Roughness']); nt.links.new(vc.outputs['Color'], b.inputs['Subsurface Radius'])
bp = bump(nt, noise(nt, 2500, 4, 0.5, texco(nt)).outputs['Fac'], 0.25, 0.002); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
# olhos compostos: facetas
m, nt, out = node_mat('eye'); vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 900; nt.links.new(texco(nt), vo.inputs['Vector'])
b = P(nt, **{'Base Color': (0.035, 0.022, 0.014, 1), 'Roughness': 0.18, 'Coat Weight': 0.8, 'Coat Roughness': 0.05})
bp = bump(nt, vo.outputs['Distance'], 0.6, 0.003); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
# ferrão: quitina castanha, mais clara e translúcida na ponta, sulcos longitudinais finos; faixas de veneno opcionais
m, nt, out = node_mat('shaft'); co = texco(nt)
sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co, sep.inputs[0])
mp = nt.nodes.new('ShaderNodeMapRange'); mp.inputs['From Min'].default_value = -0.21; mp.inputs['From Max'].default_value = 0.02; nt.links.new(sep.outputs['Z'], mp.inputs['Value'])
cr_ = ramp(nt, mp.outputs['Result'], [(0.0, (0.58, 0.4, 0.2)), (0.3, (0.3, 0.19, 0.1)), (1.0, (0.2, 0.13, 0.07))])
b = P(nt, **{'Roughness': 0.32, 'Coat Weight': 0.9, 'Coat Roughness': 0.08, 'Subsurface Weight': 0.35, 'Subsurface Scale': 0.004, 'Subsurface Radius': (1.0, 0.45, 0.15)})
nt.links.new(cr_.outputs['Color'], b.inputs['Base Color'])
wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'RINGS'; wv.rings_direction = 'Z'; wv.inputs['Scale'].default_value = 900; wv.inputs['Distortion'].default_value = 2; nt.links.new(co, wv.inputs['Vector'])
bp = bump(nt, wv.outputs['Fac'], 0.12, 0.0006); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
# veneno correndo no canal: emissão âmbar em faixas (VEN = intensidade, PH = fase)
mpz = nt.nodes.new('ShaderNodeMath'); mpz.operation = 'MULTIPLY'; mpz.inputs[1].default_value = -28.0; nt.links.new(sep.outputs['Z'], mpz.inputs[0])
ph = nt.nodes.new('ShaderNodeValue'); ph.name = 'PH'; add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'; nt.links.new(mpz.outputs[0], add.inputs[0]); nt.links.new(ph.outputs[0], add.inputs[1])
fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'; nt.links.new(add.outputs[0], fr.inputs[0])
band = ramp(nt, fr.outputs[0], [(0.0, (0, 0, 0)), (0.2, (0.6, 0.6, 0.6)), (0.6, (0, 0, 0))])
ven = nt.nodes.new('ShaderNodeValue'); ven.name = 'VEN'; ml = nt.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; nt.links.new(band.outputs['Color'], ml.inputs[0]); nt.links.new(ven.outputs[0], ml.inputs[1])
nt.links.new(ml.outputs[0], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (1.0, 0.5, 0.08, 1)
nt.links.new(b.outputs[0], out.inputs[0])
# saco de veneno: âmbar translúcido, com traqueias finas na superfície
m, nt, out = node_mat('sac'); co = texco(nt)
vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 60; nt.links.new(co, vo.inputs['Vector'])
tra = ramp(nt, vo.outputs['Distance'], [(0.0, (1, 1, 1)), (0.025, (0, 0, 0))])
base = nt.nodes.new('ShaderNodeMixRGB'); base.inputs['Color1'].default_value = (0.7, 0.3, 0.006, 1); base.inputs['Color2'].default_value = (0.85, 0.5, 0.2, 1); nt.links.new(tra.outputs['Color'], base.inputs['Fac'])
b = P(nt, **{'Roughness': 0.08, 'Transmission Weight': 0.5, 'IOR': 1.38, 'Subsurface Weight': 0.3, 'Subsurface Scale': 0.006, 'Subsurface Radius': (1.0, 0.35, 0.04), 'Coat Weight': 0.5, 'Coat Roughness': 0.05,
          'Emission Color': (1.0, 0.55, 0.1, 1)})
b.name = 'SACB'; nt.links.new(base.outputs[0], b.inputs['Base Color'])
nb = noise(nt, 120, 6, 0.6, co); bp = bump(nt, nb.outputs['Fac'], 0.15, 0.002); bp2 = bump(nt, tra.outputs['Color'], 0.4, 0.001); nt.links.new(bp.outputs['Normal'], bp2.inputs['Normal']); nt.links.new(bp2.outputs['Normal'], b.inputs['Normal'])
nt.links.new(b.outputs[0], out.inputs[0])
vol = nt.nodes.new('ShaderNodeVolumeAbsorption'); vol.inputs['Color'].default_value = (1.0, 0.45, 0.05, 1); vol.inputs['Density'].default_value = 45; nt.links.new(vol.outputs[0], out.inputs['Volume'])
def simple(name, col, rough, sss=0.0, sssr=(1, 0.4, 0.2), coat=0.3, trans=0.0, scale=0.01):
    m, nt, out = node_mat(name)
    b = P(nt, **{'Base Color': (*L3(col), 1), 'Roughness': rough, 'Subsurface Weight': sss, 'Subsurface Radius': sssr, 'Subsurface Scale': scale, 'Coat Weight': coat, 'Coat Roughness': 0.1, 'Transmission Weight': trans})
    bp = bump(nt, noise(nt, 400, 6, 0.6, texco(nt)).outputs['Fac'], 0.2, 0.001); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs[0], out.inputs[0]); return m
simple('gland', (0.88, 0.55, 0.2), 0.2, 0.7, (1, 0.5, 0.15), 0.6, 0.15)
simple('musc', (0.3, 0.13, 0.04), 0.3, 0.35, (1, 0.45, 0.15), 0.8)       # placas: quitina âmbar-escura
simple('torn', (0.55, 0.28, 0.2), 0.25, 0.8, (1, 0.35, 0.25), 0.7)
for nmw, f in (('wingF', 'wingF_c.webp'), ('wingH', 'wingH_c.webp')):
    m, nt, out = node_mat(nmw); t = img(nt, f); b = P(nt, **{'Roughness': 0.08, 'Specular IOR Level': 0.6, 'Coat Weight': 0.0})
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    tf = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(t.outputs['Alpha'], mx.inputs[0]); nt.links.new(tf.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2])
    tf2 = nt.nodes.new('ShaderNodeBsdfTransparent'); mx2 = nt.nodes.new('ShaderNodeMixShader'); mx2.inputs[0].default_value = 0.82; nt.links.new(mx.outputs[0], mx2.inputs[1]); nt.links.new(tf2.outputs[0], mx2.inputs[2])
    lp = nt.nodes.new('ShaderNodeLightPath'); mx3 = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(mx.outputs[0], mx3.inputs[1]); nt.links.new(tf2.outputs[0], mx3.inputs[2]); nt.links.new(lp.outputs['Is Shadow Ray'], mx3.inputs[0])
    nt.links.new(mx3.outputs[0], out.inputs[0])
def hairmat(name, mel, red, rough=0.35):
    m, nt, out = node_mat(name); h = nt.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'MELANIN'
    h.inputs['Melanin'].default_value = mel; h.inputs['Melanin Redness'].default_value = red; h.inputs['Roughness'].default_value = rough; h.inputs['Radial Roughness'].default_value = 0.5
    rnd = nt.nodes.new('ShaderNodeHairInfo'); nt.links.new(rnd.outputs['Random'], h.inputs['Random Color']) if 'Random Color' in h.inputs else None
    nt.links.new(h.outputs[0], out.inputs[0]); return m
hairmat('beehair', 0.32, 0.9, 0.3); hairmat('beehair_pale', 0.18, 0.8, 0.3); hairmat('vellus', 0.4, 0.7, 0.3)
# pele: SSS quente, poros e sulcos (mapa normal), variação de cor
m, nt, out = node_mat('skin'); co = texco(nt)
# pele procedural: tom quente com manchas suaves, poros irregulares e microrrelevo sem padrão repetido
cv = noise(nt, 1.5, 4, 0.5, co); cv2 = noise(nt, 9.0, 5, 0.55, co)
base = nt.nodes.new('ShaderNodeMixRGB'); base.inputs['Fac'].default_value = 0.18; base.blend_type = 'MULTIPLY'
base.inputs['Color1'].default_value = (0.56, 0.2, 0.1, 1); nt.links.new(cv.outputs['Color'], base.inputs['Color2'])
por = nt.nodes.new('ShaderNodeTexVoronoi'); por.inputs['Scale'].default_value = 55; por.inputs['Randomness'].default_value = 1.0; nt.links.new(co, por.inputs['Vector'])
pm = nt.nodes.new('ShaderNodeMapRange'); pm.inputs['From Min'].default_value = 0.0; pm.inputs['From Max'].default_value = 0.12; nt.links.new(por.outputs['Distance'], pm.inputs['Value'])
dark = nt.nodes.new('ShaderNodeMixRGB'); dark.inputs['Color1'].default_value = (0.38, 0.12, 0.06, 1); nt.links.new(pm.outputs['Result'], dark.inputs['Fac']); nt.links.new(base.outputs[0], dark.inputs['Color2'])
tone = nt.nodes.new('ShaderNodeMixRGB'); tone.inputs['Fac'].default_value = 0.08; tone.blend_type = 'OVERLAY'; nt.links.new(dark.outputs[0], tone.inputs['Color1']); nt.links.new(cv2.outputs['Color'], tone.inputs['Color2'])
red = nt.nodes.new('ShaderNodeMixRGB'); red.name = 'RED'; red.inputs['Color2'].default_value = (0.62, 0.08, 0.06, 1); red.inputs['Fac'].default_value = 0.0; nt.links.new(tone.outputs[0], red.inputs['Color1'])
fine = noise(nt, 140, 6, 0.6, co); mid = noise(nt, 28, 4, 0.55, co)
hgt = nt.nodes.new('ShaderNodeMath'); hgt.operation = 'MULTIPLY_ADD'; hgt.inputs[1].default_value = 0.6; nt.links.new(mid.outputs['Fac'], hgt.inputs[0]); nt.links.new(fine.outputs['Fac'], hgt.inputs[2])
hgt2 = nt.nodes.new('ShaderNodeMath'); hgt2.operation = 'MULTIPLY_ADD'; hgt2.inputs[1].default_value = 0.5; nt.links.new(pm.outputs['Result'], hgt2.inputs[0]); nt.links.new(hgt.outputs[0], hgt2.inputs[2])
bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = 0.004; nt.links.new(hgt2.outputs[0], bp.inputs['Height'])
rg = nt.nodes.new('ShaderNodeMapRange'); rg.inputs['To Min'].default_value = 0.38; rg.inputs['To Max'].default_value = 0.55; nt.links.new(mid.outputs['Fac'], rg.inputs['Value'])
b = P(nt, **{'Subsurface Weight': 1.0, 'Subsurface Radius': (1.0, 0.3, 0.14), 'Subsurface Scale': 0.08, 'Specular IOR Level': 0.3, 'Coat Weight': 0.0})
nt.links.new(red.outputs[0], b.inputs['Base Color']); nt.links.new(rg.outputs['Result'], b.inputs['Roughness']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
nt.links.new(b.outputs[0], out.inputs[0])
# tecidos do corte (coordenadas de objeto; z = profundidade)
def tissue(name, stops, fiber=False, cells=False, sss=0.6, rough=0.35, sscale=0.02):
    m, nt, out = node_mat(name); co = texco(nt); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co, sep.inputs[0])
    n = noise(nt, 160, 8, 0.6, co); add = nt.nodes.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; add.inputs[1].default_value = 0.012
    nt.links.new(n.outputs['Fac'], add.inputs[0]); nt.links.new(sep.outputs['Z'], add.inputs[2])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.62; mr.inputs['From Max'].default_value = 0.0; nt.links.new(add.outputs[0], mr.inputs['Value'])
    cr_ = ramp(nt, mr.outputs['Result'], stops); h = n.outputs['Fac']
    col = cr_.outputs['Color']
    if fiber:
        wv = nt.nodes.new('ShaderNodeTexWave'); wv.bands_direction = 'Z'; wv.inputs['Scale'].default_value = 60; wv.inputs['Distortion'].default_value = 11; wv.inputs['Detail'].default_value = 6; wv.inputs['Detail Scale'].default_value = 2
        mpp = nt.nodes.new('ShaderNodeMapping'); mpp.inputs['Scale'].default_value = (0.35, 1, 1); nz = noise(nt, 30, 4, 0.6, co); mixv = nt.nodes.new('ShaderNodeVectorMath'); mixv.operation = 'MULTIPLY_ADD'; mixv.inputs[1].default_value = (0.0, 0.0, 0.025)
        nt.links.new(nz.outputs['Color'], mixv.inputs[0]); nt.links.new(co, mixv.inputs[2]); nt.links.new(mixv.outputs[0], mpp.inputs['Vector']); nt.links.new(mpp.outputs[0], wv.inputs['Vector'])
        vn_ = nt.nodes.new('ShaderNodeTexVoronoi'); vn_.inputs['Scale'].default_value = 260; vn_.inputs['Randomness'].default_value = 1; nt.links.new(co, vn_.inputs['Vector'])
        nuc = ramp(nt, vn_.outputs['Distance'], [(0.0, (0.55, 0.32, 0.45)), (0.07, (1, 1, 1))]); mxn = nt.nodes.new('ShaderNodeMixRGB'); mxn.blend_type = 'MULTIPLY'; mxn.inputs['Fac'].default_value = 0.8
        nt.links.new(col, mxn.inputs['Color1']); nt.links.new(nuc.outputs['Color'], mxn.inputs['Color2']); col = mxn.outputs[0]
        mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs['Fac'].default_value = 0.6; nt.links.new(col, mx.inputs['Color1']); 
        fr_ = ramp(nt, wv.outputs['Fac'], [(0.0, (0.86, 0.78, 0.8)), (0.45, (1, 0.98, 0.98)), (0.6, (1, 1, 1)), (1.0, (0.9, 0.84, 0.86))]); nt.links.new(fr_.outputs['Color'], mx.inputs['Color2']); col = mx.outputs[0]; h = wv.outputs['Fac']
    if cells:
        vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 700; nt.links.new(co, vo.inputs['Vector'])
        e = ramp(nt, vo.outputs['Distance'], [(0.0, (0.72, 0.55, 0.5)), (0.06, (1, 1, 1))]); mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs['Fac'].default_value = 0.6
        nt.links.new(col, mx.inputs['Color1']); nt.links.new(e.outputs['Color'], mx.inputs['Color2']); col = mx.outputs[0]; h = vo.outputs['Distance']
    b = P(nt, **{'Roughness': 0.55, 'Specular IOR Level': 0.3, 'Subsurface Weight': sss, 'Subsurface Radius': (1.0, 0.4, 0.25), 'Subsurface Scale': sscale, 'Coat Weight': 0.08, 'Coat Roughness': 0.35})
    nt.links.new(col, b.inputs['Base Color']); nt.links.new(col, b.inputs['Subsurface Radius']) if False else None
    bp = bump(nt, h, 0.35, 0.002); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0]); return m
tissue('epid', [(0.935, (0.62, 0.36, 0.24)), (0.948, (0.84, 0.58, 0.44)), (0.985, (0.88, 0.66, 0.5)), (0.996, (0.92, 0.8, 0.58))], cells=True, sss=0.3, sscale=0.006)
tissue('derm', [(0.6, (0.82, 0.42, 0.42)), (0.86, (0.88, 0.5, 0.48)), (0.94, (0.93, 0.62, 0.58))], fiber=True, sss=0.45, sscale=0.008)
simple('fatcell', (0.98, 0.8, 0.38), 0.18, 0.8, (1.0, 0.8, 0.35), 0.5, 0.0, 0.03)
simple('septa', (0.86, 0.55, 0.5), 0.35, 0.6, (1, 0.4, 0.3), 0.3)
simple('vessel', (0.62, 0.06, 0.07), 0.25, 0.7, (1, 0.2, 0.15), 0.5)
simple('blood', (0.28, 0.01, 0.02), 0.2, 0.4, (1, 0.1, 0.1), 0.6)
simple('nerve', (0.96, 0.86, 0.6), 0.3, 0.6, (1, 0.8, 0.5), 0.3)
simple('follicle', (0.6, 0.36, 0.24), 0.3, 0.5, (1, 0.5, 0.3), 0.3)
m, nt, out = node_mat('venom'); vv = nt.nodes.new('ShaderNodeVolumePrincipled'); vv.inputs['Color'].default_value = (1.0, 0.62, 0.12, 1); vv.inputs['Density'].default_value = 0.0; vv.name = 'VV'
vv.inputs['Emission Color'].default_value = (1.0, 0.55, 0.1, 1); vv.inputs['Emission Strength'].default_value = 0.0; nt.links.new(vv.outputs[0], out.inputs['Volume'])
for o in bpy.data.objects:
    if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name in bpy.data.materials: pass
# ---------------- pelos de verdade na abelha ----------------
def hair(obj, name, count, length, mat, children=10, rad=0.0012, clump=0.3, kink=0.0, where_vg=None):
    obj.data.materials.append(bpy.data.materials[mat]); mi = len(obj.data.materials)
    md = obj.modifiers.new(name, 'PARTICLE_SYSTEM'); ps = md.particle_system; st = ps.settings
    st.type = 'HAIR'; st.count = count; st.hair_length = length; st.use_advanced_hair = True; st.emit_from = 'FACE'; st.use_even_distribution = True
    st.child_type = 'INTERPOLATED'; st.rendered_child_count = children; st.child_length = 1.0; st.clump_factor = clump; st.roughness_1 = 0.12 * length; st.roughness_1_size = 0.05; st.roughness_endpoint = 0.15 * length
    st.material = mi; st.root_radius = 1.0; st.tip_radius = 0.0; st.radius_scale = rad; st.render_step = 4; st.display_step = 2
    st.normal_factor = length; st.tangent_factor = 0.25 * length; st.factor_random = 0.3 * length
    if where_vg: ps.vertex_group_density = where_vg
    st.use_close_tip = True; st.hair_length = length
    return ps
bee = bpy.data.objects['bee']; abdM = bpy.data.objects['abdM']; hd = bpy.data.objects['headM']
import bmesh
for o_ in [bee, abdM, hd] + [o for o in bpy.data.objects if o.name.startswith('leg') and o.name[-1] == 'M']:
    bm_ = bmesh.new(); bm_.from_mesh(o_.data); bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces); bm_.to_mesh(o_.data); bm_.free(); o_.data.update()
hair(bee, 'h_thorax', 9000, 0.055, 'beehair', 14, 0.0018, 0.15)
# abdômen: faixas de pelos claros na frente dos tergitos 2-5 + pelos curtos esparsos
vg = abdM.vertex_groups.new(name='bands'); 
for v in abdM.data.vertices:
    t = -v.co.x / 0.62; k, f = segof(min(0.999, max(0, t))); w = 1.0 if (1 <= k <= 4 and f < 0.18) else (0.6 if t < 0.08 else 0.06)
    vg.add([v.index], w, 'REPLACE')
hair(abdM, 'h_abd', 6000, 0.03, 'beehair_pale', 8, 0.0012, 0.1, where_vg='bands')
hair(hd, 'h_head', 3000, 0.035, 'beehair_pale', 8, 0.0011, 0.1)
for o in bpy.data.objects:
    if o.name.startswith('leg') and o.name[-1] == 'M': hair(o, 'h_' + o.name, 250, 0.02, 'beehair_pale', 5, 0.0009, 0.0)
# ---------------- pele: superfície, bloco em corte (metade de trás) com camadas 3D ----------------
RA = 4.5
def armz(x, y): return math.sqrt(max(0, RA * RA - y * y)) - RA
XB, YB = 0.8, 1.2           # região do bloco: |x| < XB, 0 <= y < YB (corte no plano y = 0)
def grid_surface(name, f, xs, ys, mat, parent=None):
    V = []; F = []
    for j, y in enumerate(ys):
        for i, x in enumerate(xs): V.append((x, y, f(x, y)))
    nx = len(xs)
    for j in range(len(ys) - 1):
        for i in range(nx - 1): a = j * nx + i; F.append((a, a + 1, a + 1 + nx, a + nx))
    return mesh_obj(name, V, F, mat)
def solid(name, ftop, fbot, xs, ys, mat):
    """sólido fechado entre duas superfícies sobre a grade (x, y)."""
    V = []; F = []; nx, ny = len(xs), len(ys)
    for f in (ftop, fbot):
        for y in ys:
            for x in xs: V.append((x, y, f(x, y)))
    off = nx * ny
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i; F.append((a, a + 1, a + 1 + nx, a + nx)); F.append((off + a, off + a + nx, off + a + 1 + nx, off + a + 1))
    for i in range(nx - 1):
        F.append((off + i, off + i + 1, i + 1, i)); a = (ny - 1) * nx + i; F.append((a, a + 1, off + a + 1, off + a))
    for j in range(ny - 1):
        a = j * nx; F.append((a, a + nx, off + a + nx, off + a)); a = j * nx + nx - 1; F.append((off + a, off + a + nx, a + nx, a))
    return mesh_obj(name, V, F, mat)
xs = list(np.linspace(-XB, XB, 801)); ys = [0.0, 0.002, 0.005, 0.01, 0.02, 0.035, 0.05, 0.08, 0.12, 0.2, 0.35, 0.6, 0.9, YB]
def junction(x, y): return armz(x, y) - (0.03 + 0.013 * (0.5 + 0.5 * math.cos(x * 2 * math.pi / 0.034) * math.cos(y * 2 * math.pi / 0.034 + 0.4)) ** 1.5 + 0.002 * math.sin(x * 190 + y * 80))
def dermbot(x, y): return armz(x, y) - (0.23 + 0.012 * math.sin(x * 9) + 0.008 * math.sin(x * 23 + 1))
solid('epid', lambda x, y: armz(x, y), junction, xs, ys, 'epid')
xs2 = list(np.linspace(-XB, XB, 401))
solid('derm', lambda x, y: junction(x, y) - 0.0004, dermbot, xs, ys, 'derm')
solid('septa', lambda x, y: dermbot(x, y) - 0.0004, lambda x, y: armz(x, y) - 0.62, xs2, ys, 'septa')
# células de gordura empacotadas, achatadas no plano do corte
rr = random.Random(3); V = []; F = []; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=1); SV = [v.co.copy() for v in bm.verts]; SF = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
pts = []
for i in range(9000):
    p = Vector((rr.uniform(-XB, XB), rr.uniform(-0.01, 0.07), rr.uniform(-0.6, -0.25))); r = rr.uniform(0.014, 0.024)
    if all((p - q).length > (r + s) * 0.82 for q, s in pts[-400:]): pts.append((p, r))
for p, r in pts:
    o = len(V)
    for c in SV:
        q = p + Vector((c.x * r, c.y * r * 0.95, c.z * r * 0.85)); q.y = max(q.y, 0.0003); V.append(q)
    F += [[o + k for k in f] for f in SF]
mesh_obj('fat', V, F, 'fatcell')
print('FAT', len(pts))
# vasos: plexo horizontal + cortes de vasos; capilares nas papilas; folículo; nervo
def vessel(name, pts, r, mat='vessel', lumen=True):
    tube(name, pts, [r] * len(pts), mat, 16, None, None)
    ob = bpy.data.objects[name]
    for v in ob.data.vertices: v.co.y = max(v.co.y, 0.0002)
    if lumen:
        tube(name + 'L', pts, [r * 0.62] * len(pts), 'blood', 12, None, None); ob2 = bpy.data.objects[name + 'L']
        for v in ob2.data.vertices: v.co.y = max(v.co.y, 0.0006)
for k, (x, z, r) in enumerate([(-0.55, -0.12, 0.012), (-0.31, -0.17, 0.009), (-0.12, -0.09, 0.007), (0.18, -0.14, 0.011), (0.42, -0.08, 0.008), (0.63, -0.18, 0.012), (-0.7, -0.35, 0.014), (0.35, -0.4, 0.016), (-0.2, -0.45, 0.012)]):
    vessel('ves%d' % k, [(x + 0.01 * i, -0.06 + 0.04 * i, z - 0.002 * i) for i in range(6)], r)
for k, (x, z, r) in enumerate([(-0.07, -0.11, 0.006), (0.11, -0.075, 0.005), (0.085, -0.19, 0.008), (-0.12, -0.2, 0.007)]):
    vessel('vs%d' % k, [(x + 0.005 * i, -0.03 + 0.02 * i, z) for i in range(5)], r)
vessel('plexus', [(-XB + 0.05 * i, 0.012, -0.215 + 0.006 * math.sin(i * 0.7)) for i in range(int(2 * XB / 0.05) + 1)], 0.009)
for i in range(-23, 24):            # alças capilares dentro das papilas
    x = i * 0.034
    pts_ = [(x - 0.0045, 0.0, -0.066 + 0.0)] + [(x - 0.0045 * math.cos(a), 0.0, -0.034 - 0.006 * (1 - math.sin(a))) for a in np.linspace(0, math.pi, 10)] + [(x + 0.0045, 0.0, -0.066)]
    pts_ = [(p[0] + 0.0018 * math.sin(p[2] * 700 + i * 1.7), 0.0032, p[2]) for p in pts_]
    tube('cap%d' % (i + 23), pts_, [0.0019] * len(pts_), 'vessel', 8, None, None)
for k, (x, z) in enumerate([(-0.42, -0.14), (0.52, -0.2)]):
    tube('nerve%d' % k, [(x, -0.02 + 0.04 * i, z) for i in range(5)], [0.011] * 5, 'nerve', 18, None, None)
    for v in bpy.data.objects['nerve%d' % k].data.vertices: v.co.y = max(v.co.y, 0.0002)
fpts = [(0.62 - 0.07 * i / 10, 0.0, -0.33 * i / 10) for i in range(11)]
tube('follicle', fpts, [0.02] * 11, 'follicle', 16, None, None); tube('hairshaft', [(p[0], p[1] - 0.0, p[2] + 0.002) for p in fpts] + [(0.62 + 0.06, 0.0, 0.08)], [0.0045] * 12, 'vellus', 10, None, None)
for nm_ in ('follicle', 'hairshaft'):
    for v in bpy.data.objects[nm_].data.vertices: v.co.y = max(v.co.y, 0.0003 if nm_ == 'follicle' else 0.0007)
# superfície do braço (fora do bloco) e metade da frente (removida pelo corte)
xa = list(np.linspace(-12, 12, 161)); ya = list(np.linspace(-4.2, 4.2, 121))
V = []; F = []; idx = {}
for j, y in enumerate(ya):
    for i, x in enumerate(xa): idx[i, j] = len(V); V.append((x, y, armz(x, y)))
for j in range(len(ya) - 1):
    for i in range(len(xa) - 1):
        cx = (xa[i] + xa[i + 1]) / 2; cy = (ya[j] + ya[j + 1]) / 2
        if abs(cx) < XB and -YB < cy < YB: continue
        F.append((idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]))
arm = mesh_obj('arm', V, F, 'skin')
def skin_top(o):
    o.data.materials.append(bpy.data.materials['skin']); si = len(o.data.materials) - 1
    for f in o.data.polygons:
        if f.normal.z > 0.6 and f.center.z > armz(f.center.x, f.center.y) - 0.002: f.material_index = si
    vg = o.vertex_groups.new(name='top')
    for v in o.data.vertices: vg.add([v.index], 1.0 if (v.co.z > armz(v.co.x, v.co.y) - 0.001 and abs(v.co.y) > 0.05) else 0.0, 'REPLACE')
skin_top(bpy.data.objects['epid'])
front = solid('front', lambda x, y: armz(x, y), lambda x, y: armz(x, y) - 0.62, list(np.linspace(-XB, XB, 161)), list(np.linspace(-YB, 0, 121)), 'skin')
vgf = front.vertex_groups.new(name='top')
for v in front.data.vertices: vgf.add([v.index], 1.0 if (v.co.z > armz(v.co.x, v.co.y) - 0.001 and abs(v.co.y) > 0.05) else 0.0, 'REPLACE')
def vellus(o, count, vgname):
    o.data.materials.append(bpy.data.materials['vellus']); mi = len(o.data.materials)
    ps = o.modifiers.new('vel', 'PARTICLE_SYSTEM').particle_system; st = ps.settings; st.type = 'HAIR'; st.count = count; st.hair_length = 0.45; st.use_advanced_hair = True
    st.normal_factor = 0.05; st.tangent_factor = 0.0; st.object_align_factor = (0.1, 0.0, 0.0); st.factor_random = 0.03; st.radius_scale = 0.0016; st.root_radius = 1; st.tip_radius = 0.05
    st.material = mi; st.child_type = 'NONE'; st.render_step = 4; st.roughness_1 = 0.004; ps.vertex_group_density = vgname; ps.seed = count % 97; st.hair_length = 0.1
    return ps
vellus(front, 500, 'top'); vellus(bpy.data.objects['epid'], 500, 'top')
# pelos finos do antebraço (partículas, deitados para +X)
for o in (arm, front, bpy.data.objects['epid']):
    pass
vga = arm.vertex_groups.new(name='vd')
for v in arm.data.vertices: vga.add([v.index], 0.0 if (v.co.y < 0.3 and abs(v.co.x) < 3.0) else 1.0, 'REPLACE')
pk = arm.modifiers.new('vel', 'PARTICLE_SYSTEM').particle_system; pk.vertex_group_density = 'vd'; st = pk.settings; st.type = 'HAIR'; st.count = 9000; st.hair_length = 0.45; st.use_advanced_hair = True
st.normal_factor = 0.05; st.tangent_factor = 0.0; st.object_align_factor = (0.1, 0.0, 0.0); st.factor_random = 0.03; st.radius_scale = 0.0016; st.root_radius = 1; st.tip_radius = 0.05
arm.data.materials.append(bpy.data.materials['vellus']); st.material = 2; st.child_type = 'NONE'; st.render_step = 4; st.use_rotations = False
st.brownian_factor = 0.0; st.roughness_1 = 0.004; st.hair_length = 0.1
# veneno espalhando na derme (volume âmbar, achatado no corte)
m, nt, out = node_mat('venomdecal'); gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'; co_ = texco(nt, 'Object')
mpg = nt.nodes.new('ShaderNodeMapping'); mpg.inputs['Scale'].default_value = (1.0, 1.0, 1.0); nt.links.new(co_, mpg.inputs['Vector'])
nz_ = noise(nt, 2.5, 6, 0.65, co_); add_ = nt.nodes.new('ShaderNodeVectorMath'); add_.operation = 'MULTIPLY_ADD'; add_.inputs[1].default_value = (0.5, 0.5, 0.5)
nt.links.new(nz_.outputs['Color'], add_.inputs[0]); nt.links.new(mpg.outputs[0], add_.inputs[2]); nt.links.new(add_.outputs[0], gr.inputs['Vector'])
al = nt.nodes.new('ShaderNodeMapRange'); al.inputs['From Min'].default_value = 0.0; al.inputs['From Max'].default_value = 0.75; al.inputs['To Min'].default_value = 1.0; al.inputs['To Max'].default_value = 0.42; al.clamp = True; nt.links.new(gr.outputs['Fac'], al.inputs['Value'])
bb = P(nt, **{'Base Color': (1.0, 0.5, 0.05, 1), 'Roughness': 0.3, 'Emission Color': (1.0, 0.5, 0.06, 1), 'Emission Strength': 0.25, 'Subsurface Weight': 0.0})
tr_ = nt.nodes.new('ShaderNodeBsdfTransparent'); mx_ = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(al.outputs['Result'], mx_.inputs[0]); nt.links.new(bb.outputs[0], mx_.inputs[1]); nt.links.new(tr_.outputs[0], mx_.inputs[2])
nt.links.new(mx_.outputs[0], out.inputs[0]); m.blend_method = 'BLEND'
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=64, radius=1.0); Vd = [Vector((v.co.x, -0.0006, v.co.y)) for v in bm.verts]; Fd = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
vd = mesh_obj('venom', Vd, Fd, 'venomdecal')

# ---------------- mundo, luz e câmera ----------------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; wn = w.node_tree; bgn = wn.nodes['Background']
et = wn.nodes.new('ShaderNodeTexEnvironment'); et.image = bpy.data.images.load(os.path.join(DT, 'garden_env.png')); lpw = wn.nodes.new('ShaderNodeLightPath'); mxw = wn.nodes.new('ShaderNodeMixRGB'); mxw.inputs['Color1'].default_value = (0.86, 0.88, 0.84, 1)
wn.links.new(lpw.outputs['Is Camera Ray'], mxw.inputs['Fac']); wn.links.new(et.outputs['Color'], mxw.inputs['Color2']); wn.links.new(mxw.outputs[0], bgn.inputs['Color']); bgn.inputs['Strength'].default_value = 0.9
mpw = wn.nodes.new('ShaderNodeMapping'); tcw = wn.nodes.new('ShaderNodeTexCoord'); wn.links.new(tcw.outputs['Generated'], mpw.inputs['Vector']); wn.links.new(mpw.outputs[0], et.inputs['Vector']); mpw.inputs['Rotation'].default_value = (0, 0, 2.6)
bpy.ops.object.light_add(type='SUN', location=(0, 0, 5)); sun = bpy.context.object; sun.name = 'sun'; sun.data.energy = 3.6; sun.data.angle = math.radians(6); sun.data.color = (1.0, 0.86, 0.68)
sun.rotation_euler = Vector((0.55, 0.56, 0.62)).to_track_quat('Z', 'Y').to_euler()
bpy.ops.object.light_add(type='AREA', location=(-0.4, 0.6, 0.35)); rim = bpy.context.object; rim.name = 'rim'; rim.data.energy = 0.5; rim.data.size = 0.25; rim.data.color = (1.0, 0.93, 0.82)
bpy.ops.object.light_add(type='AREA', location=(0.5, -1.2, 0.4)); fil = bpy.context.object; fil.name = 'fill'; fil.data.energy = 1.2; fil.data.size = 0.9; fil.data.color = (0.92, 0.96, 1.0)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COL.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 24; cam.data.clip_start = 0.005; cam.data.clip_end = 200; cam.data.dof.use_dof = True
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('SPP', 24)); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 12
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.35
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = int(os.environ.get('PCT', 50))
sc.render.film_transparent = False
