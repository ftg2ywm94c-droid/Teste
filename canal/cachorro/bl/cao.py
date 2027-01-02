# Cachorro do Raio-X Curioso — vira-lata caramelo brasileiro (~20 kg, ~50 cm na cernelha), modelado no Blender por código.
# Nada baixado: corpo por modificador Skin sobre um esqueleto (vira o rig), pelo curto em fios (partículas + Principled Hair),
# focinho escuro, orelhas semi-eretas, olhos com córnea. Eixos: X para a frente, Z para cima, Y para o lado (esquerda = +Y).
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

P = {'nariz': ((0.462, 0, 0.620), 0.02, 0.02)}


def _mat(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; return m


def mat_pele_cao():
    """Pele por baixo do pelo: caramelo, com o focinho e a ponta das orelhas escuros (máscara por distância ao nariz)."""
    m = _mat('PeleCao'); nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'escuro'
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (0.42, 0.20, 0.08, 1); r.color_ramp.elements[1].color = (0.05, 0.03, 0.025, 1)
    L(at.outputs['Fac'], r.inputs[0]); L(r.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.6; b.inputs['Subsurface Weight'].default_value = 0.15
    return m


def mat_pelo():
    """Pelo curto caramelo (melanina + vermelhidão), escurecendo no focinho (atributo 'escuro' passado aos fios)."""
    m = _mat('PeloCao'); nt = m.node_tree; N = nt.nodes; L = nt.links.new
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    h = N.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'MELANIN'
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'escuro'
    mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.58; mr.inputs['To Max'].default_value = 0.95
    L(at.outputs['Fac'], mr.inputs['Value']); L(mr.outputs['Result'], h.inputs['Melanin'])
    h.inputs['Melanin Redness'].default_value = 0.88; h.inputs['Roughness'].default_value = 0.38; h.inputs['Radial Roughness'].default_value = 0.55
    h.inputs['Random Color'].default_value = 0.12; h.inputs['Random Roughness'].default_value = 0.2
    L(h.outputs[0], N['Material Output'].inputs['Surface'])
    return m


# seções (centro x, y, z, raio lateral, raio vertical) — medidas de um vira-lata médio (~50 cm na cernelha, ~20 kg)
TRONCO = [(-0.335, 0, 0.465, 0.050, 0.055), (-0.300, 0, 0.463, 0.088, 0.092), (-0.250, 0, 0.458, 0.096, 0.100), (-0.170, 0, 0.452, 0.090, 0.092),
          (-0.080, 0, 0.452, 0.085, 0.090), (0.010, 0, 0.440, 0.096, 0.118), (0.090, 0, 0.428, 0.104, 0.140), (0.160, 0, 0.440, 0.100, 0.130),
          (0.205, 0, 0.490, 0.084, 0.100), (0.238, 0, 0.545, 0.074, 0.082), (0.262, 0, 0.592, 0.066, 0.070), (0.285, 0, 0.628, 0.045, 0.045), (0.300, 0, 0.645, 0.015, 0.015)]
CABECA = [(0.250, 0, 0.628, 0.010, 0.010), (0.262, 0, 0.632, 0.045, 0.045), (0.285, 0, 0.652, 0.066, 0.063), (0.318, 0, 0.660, 0.064, 0.060), (0.350, 0, 0.652, 0.052, 0.050),
          (0.382, 0, 0.638, 0.040, 0.040), (0.415, 0, 0.628, 0.033, 0.034), (0.443, 0, 0.622, 0.027, 0.027), (0.462, 0, 0.620, 0.016, 0.015)]
def _pata_f(s): return [(0.160, s * 0.015, 0.495, 0.012, 0.012), (0.158, s * 0.045, 0.470, 0.045, 0.050), (0.150, s * 0.064, 0.440, 0.054, 0.060), (0.136, s * 0.070, 0.365, 0.042, 0.046),
                        (0.115, s * 0.072, 0.285, 0.031, 0.033), (0.120, s * 0.073, 0.190, 0.023, 0.024), (0.125, s * 0.073, 0.098, 0.019, 0.020), (0.133, s * 0.073, 0.048, 0.021, 0.021),
                        (0.150, s * 0.073, 0.024, 0.025, 0.021), (0.170, s * 0.073, 0.017, 0.019, 0.016)]
def _pata_t(s): return [(-0.250, s * 0.015, 0.490, 0.012, 0.012), (-0.248, s * 0.045, 0.465, 0.060, 0.065), (-0.240, s * 0.064, 0.440, 0.072, 0.078), (-0.205, s * 0.074, 0.345, 0.058, 0.063),
                        (-0.172, s * 0.080, 0.285, 0.040, 0.042), (-0.220, s * 0.077, 0.205, 0.026, 0.028), (-0.275, s * 0.075, 0.140, 0.020, 0.021), (-0.270, s * 0.075, 0.075, 0.018, 0.019),
                        (-0.260, s * 0.075, 0.034, 0.021, 0.020), (-0.240, s * 0.075, 0.021, 0.023, 0.019), (-0.220, s * 0.075, 0.016, 0.017, 0.015)]
CAUDA = [(-0.290, 0, 0.470, 0.010, 0.010), (-0.300, 0, 0.473, 0.025, 0.025), (-0.320, 0, 0.478, 0.027, 0.027), (-0.372, 0, 0.476, 0.021, 0.021), (-0.418, 0, 0.436, 0.016, 0.016),
         (-0.446, 0, 0.372, 0.012, 0.012), (-0.456, 0, 0.318, 0.008, 0.008), (-0.458, 0, 0.300, 0.003, 0.003)]


def _catmull(pts, n):
    out = []
    for i in range(len(pts) - 1):
        p0 = pts[max(0, i - 1)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(len(pts) - 1, i + 2)]
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3) for a, b, c, d in zip(p0, p1, p2, p3)))
    out.append(pts[-1]); return out


def _loft(bm, secs, seg=28, n=6):
    S = _catmull(secs, n); rings = []; side = None; fs = []
    for i, (x, y, z, ry, rz) in enumerate(S):
        a = Vector(S[max(0, i - 1)][:3]); b = Vector(S[min(len(S) - 1, i + 1)][:3]); t = (b - a).normalized()
        if side is None:                      # primeiro anel: lado = horizontal (Y para tronco/cabeça; para patas, perpendicular ao plano x-z)
            ref = Vector((0, 1, 0)); side = (ref - t * ref.dot(t)).normalized()
        else:                                 # transporte paralelo: o anel não torce nas curvas (joelho, jarrete, pescoço)
            side = (side - t * side.dot(t)).normalized()
        upv = t.cross(side).normalized()
        c = Vector((x, y, z))
        rings.append([bm.verts.new(c + side * (ry * math.cos(2 * math.pi * k / seg)) + upv * (rz * math.sin(2 * math.pi * k / seg))) for k in range(seg)])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(seg): bm.faces.new((r0[k], r0[(k + 1) % seg], r1[(k + 1) % seg], r1[k]))
    f0 = bm.faces.new(rings[0][::-1]); f1 = bm.faces.new(rings[-1])


def corpo():
    bm = bmesh.new()
    for secs in [TRONCO, CABECA, _pata_f(1), _pata_f(-1), _pata_t(1), _pata_t(-1), CAUDA]: _loft(bm, secs)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('CaoBase'); bm.to_mesh(me); ob = bpy.data.objects.new('Cao', me); bpy.context.collection.objects.link(ob)
    # fusão orgânica por campo de distância (SDF): une as partes e arredonda as emendas (filete), como músculo e pele de verdade
    g = bpy.data.node_groups.new('FundeCao', 'GeometryNodeTree')
    g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = g.nodes; L = g.links.new; gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    ms = N.new('GeometryNodeMeshToSDFGrid'); ms.inputs['Voxel Size'].default_value = 0.0025; ms.inputs['Band Width'].default_value = 8
    fi = N.new('GeometryNodeSDFGridFillet'); fi.inputs['Iterations'].default_value = int(os.environ.get('CAO_FILETE', 14))
    mn = N.new('GeometryNodeSDFGridMean'); mn.inputs['Width'].default_value = 1; mn.inputs['Iterations'].default_value = 2
    gm = N.new('GeometryNodeGridToMesh'); gm.inputs['Threshold'].default_value = 0.0; gm.inputs['Adaptivity'].default_value = 0.0
    sm_ = N.new('GeometryNodeSetShadeSmooth')
    L(gi.outputs[0], ms.inputs['Mesh']); L(ms.outputs[0], fi.inputs['Grid']); L(fi.outputs[0], mn.inputs['Grid']); L(mn.outputs[0], gm.inputs['Grid'])
    smat = N.new('GeometryNodeSetMaterial'); smat.inputs['Material'].default_value = mat_pele_cao()
    L(gm.outputs[0], sm_.inputs[0]); L(sm_.outputs[0], smat.inputs[0]); L(smat.outputs[0], go.inputs[0])
    md = ob.modifiers.new('Funde', 'NODES'); md.node_group = g        # funde as emendas (peito-pata, pescoço-cabeça)
    return ob


def aplicar(ob):
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    for m in list(ob.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)


def orelhas(cao):
    """Orelhas semi-eretas de vira-lata: aba triangular em concha, terço de cima dobrado para a frente; 2,5 mm de espessura."""
    obs = []; H, W0, nu, nv = 0.085, 0.066, 9, 14
    for s in (1, -1):
        bm = bmesh.new(); G = []
        for j in range(nv + 1):
            v = j / nv; row = []
            for i in range(nu + 1):
                u = i / nu * 2 - 1
                w = W0 * (1 - v) ** 0.85 / 2
                x = u * w                                              # largura (ao longo de x local)
                yc = 0.010 * (1 - u * u) * (1 - 0.6 * v)               # concha (para dentro = +y local)
                z = v * H
                f = max(0.0, min(1.0, (v - 0.55) / 0.25)); f = f * f * (3 - 2 * f)
                if f > 0:                                              # dobra para a frente no terço de cima
                    th = math.radians(75) * f; z0 = 0.55 * H; dz = z - z0
                    z, yc = z0 + dz * math.cos(th), yc + dz * math.sin(th)
                row.append(bm.verts.new((x, yc, z)))
            G.append(row)
        for j in range(nv):
            for i in range(nu): bm.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]))
        me = bpy.data.meshes.new('Orelha'); bm.to_mesh(me); o = bpy.data.objects.new('Orelha' + ('E' if s > 0 else 'D'), me); bpy.context.collection.objects.link(o)
        so = o.modifiers.new('Esp', 'SOLIDIFY'); so.thickness = 0.0025; so.offset = 0
        su = o.modifiers.new('Sub', 'SUBSURF'); su.levels = 2
        # na cabeça: base no alto do crânio, inclinada para fora; a parte de dentro da concha olha para a frente
        o.location = (0.298, s * 0.040, 0.690)
        o.rotation_euler = (math.radians(s * 12), 0, math.radians(180 + s * 55) if s > 0 else math.radians(s * 55 + 180 + 0))
        if s < 0: o.scale = (1, -1, 1)
        o.data.materials.append(mat_pele_cao()); obs.append(o)
    return obs


def olhos():
    obs = []
    me_ = _mat('Olho'); b = me_.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.09, 0.045, 0.02, 1)
    b.inputs['Roughness'].default_value = 0.02; b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Coat Roughness'].default_value = 0.0
    for s in (1, -1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0120, segments=32, ring_count=16, location=(0.345, s * 0.042, 0.668))
        o = bpy.context.object; o.name = 'Olho' + ('E' if s > 0 else 'D'); o.data.materials.append(me_); bpy.ops.object.shade_smooth(); obs.append(o)
    return obs


def nariz():
    m = _mat('Trufa'); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.025, 0.02, 0.02, 1); b.inputs['Roughness'].default_value = 0.35
    nz = m.node_tree.nodes.new('ShaderNodeTexVoronoi'); nz.inputs['Scale'].default_value = 900
    bp = m.node_tree.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; bp.inputs['Distance'].default_value = 0.0004
    m.node_tree.links.new(nz.outputs['Distance'], bp.inputs['Height']); m.node_tree.links.new(bp.outputs[0], b.inputs['Normal'])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.017, segments=32, ring_count=16, location=(0.466, 0, 0.624)); o = bpy.context.object
    o.scale = (0.8, 1.1, 0.85); o.name = 'Trufa'; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o


def mascara_escura(ob):
    """Atributo 'escuro' (0–1): focinho e nariz escuros, um pouco nas orelhas e na ponta da cauda (vira-lata caramelo de focinho preto)."""
    me = ob.data; at = me.attributes.get('escuro') or me.attributes.new('escuro', 'FLOAT', 'POINT')
    nz = Vector(P['nariz'][0])
    for i, v in enumerate(me.vertices):
        p = ob.matrix_world @ v.co; d = (p - nz).length
        e = max(0.0, min(1.0, (0.085 - d) / 0.05))
        if p.x < -0.44: e = max(e, 0.4)
        at.data[i].value = e


def pelo(ob):
    ps = ob.modifiers.new('Pelo', 'PARTICLE_SYSTEM').particle_system; st = ps.settings
    st.type = 'HAIR'; st.count = int(os.environ.get('CAO_FIOS', 60000)); st.hair_length = 0.012; st.use_advanced_hair = True
    st.emit_from = 'FACE'; st.use_even_distribution = True
    def put(k, v):
        if hasattr(st, k): setattr(st, k, v)
        else: print('pelo: sem', k)
    put('child_type', 'INTERPOLATED'); put('child_percent', 4); put('rendered_child_count', 12); put('child_length', 1.0)
    put('clump_factor', 0.15); put('roughness_1', 0.002); put('roughness_endpoint', 0.0015)
    put('root_radius', 0.18); put('tip_radius', 0.04); put('radius_scale', 0.001)
    put('factor_random', 0.0008); put('normal_factor', 0.0035)
    # pelo deitado para trás e para baixo (cachorro de pelo curto)
    put('use_rotations', True); put('rotation_mode', 'NOR_TAN'); put('object_align_factor', (-0.0055, 0.0, -0.0028))
    put('material_slot', 'PeloCao')
    return ps


def construir():
    cao = corpo(); aplicar(cao)
    cao.data.materials.append(mat_pele_cao()); cao.data.materials.append(mat_pelo())
    mascara_escura(cao); pelo(cao)
    return dict(corpo=cao, orelhas=orelhas(cao), olhos=olhos(), nariz=nariz())
