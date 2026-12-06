# Mão (personagem MPFB) que raspa o ferrão com a unha. Executado dentro de anim.py.
# Só a mão e o antebraço ficam; escala em cm (mundo da cena). Indicador estendido, outros dedos fechados.
import bmesh
_GLB = os.path.join(HERE, '..', 'assets', 'mao_s.glb')
if not os.path.exists(_GLB): _GLB = os.path.join(HERE, '..', '..', 'blender', 'chars', 'mao_s.glb')
_before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(_GLB))
_new = [o for o in bpy.data.objects if o not in _before]
HRIG = [o for o in _new if o.type == 'ARMATURE'][0]; HME = [o for o in _new if o.name == 'Human' or o.name.startswith('Human.0')][0]
for o in _new:
    if o not in (HRIG, HME): bpy.data.objects.remove(o, do_unlink=True)
for o in (HRIG, HME):
    for c in o.users_collection: c.objects.unlink(o)
    COL.objects.link(o)
# recorta: só vértices da mão direita e do antebraço
_keep = {g.index for g in HME.vertex_groups if g.name.endswith('_r') and any(k in g.name for k in ('lowerarm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky'))}
bm = bmesh.new(); bm.from_mesh(HME.data); dl = bm.verts.layers.deform.active
# a malha MPFB traz geometria auxiliar (cubos de articulação, dentes, língua...) em ilhas soltas: fica só a maior ilha (o corpo)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.verts.ensure_lookup_table()
_seen, _isl = set(), []
for v0 in bm.verts:
    if v0 in _seen: continue
    st, comp = [v0], []; _seen.add(v0)
    while st:
        x = st.pop(); comp.append(x)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in _seen: _seen.add(y); st.append(y)
    _isl.append(comp)
_isl.sort(key=len)
bmesh.ops.delete(bm, geom=[v for comp in _isl[:-1] for v in comp], context='VERTS')
bad = [v for v in bm.verts if sum(w for gi, w in v[dl].items() if gi in _keep) < 0.5]
bmesh.ops.delete(bm, geom=bad, context='VERTS'); bm.to_mesh(HME.data); bm.free()
# escala 100 (m -> cm) aplicada nos dados
bpy.ops.object.select_all(action='DESELECT'); HRIG.select_set(True); HME.select_set(True); bpy.context.view_layer.objects.active = HRIG
HRIG.scale = (100, 100, 100); bpy.context.view_layer.update(); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
# materiais: pele procedural igual à do braço (sem vermelhidão) e unha
_sk = bpy.data.materials['skin'].copy(); _sk.name = 'skin_hand'; _sk.node_tree.nodes['REDV'].outputs[0].default_value = 0.0
m, nt, out = node_mat('nail'); b = P(nt, **{'Base Color': (*L3((0.78, 0.52, 0.47)), 1), 'Roughness': 0.25, 'Coat Weight': 0.4, 'Coat Roughness': 0.08,
                                         'Subsurface Weight': 0.3, 'Subsurface Radius': (1.0, 0.35, 0.25), 'Subsurface Scale': 0.05, 'Specular IOR Level': 0.4})
nt.links.new(b.outputs[0], out.inputs[0])
_mats = HME.data.materials
for i, mm in enumerate(list(_mats)):
    _mats[i] = bpy.data.materials['nail'] if (mm and 'nail' in mm.name) else _sk
for poly in HME.data.polygons: poly.use_smooth = True
# a unha é uma camada separada colada na pele: afasta um pouco para fora (sem briga de superfícies)
_nm = {i for i, mm in enumerate(HME.data.materials) if mm.name == 'nail'}
bm = bmesh.new(); bm.from_mesh(HME.data); bm.normal_update()
_nvs = {v for f in bm.faces if f.material_index in _nm for v in f.verts}
for v in _nvs: v.co += v.normal * 0.04             # 0,4 mm (escala já em cm)
bm.to_mesh(HME.data); bm.free()
_sub = HME.modifiers.new('sub', 'SUBSURF'); _sub.levels = 1; _sub.render_levels = 2
# referências no espaço de descanso (= espaço local do rig)
_bn = HRIG.data.bones
_h01, _t03 = _bn['index_01_r'].head_local.copy(), _bn['index_03_r'].tail_local.copy()
HRIG.matrix_world = Matrix.Identity(4)
for pb in HRIG.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = Quaternion(); pb.location = (0, 0, 0)
bpy.context.view_layer.update()
_ev = HME.evaluated_get(bpy.context.evaluated_depsgraph_get()); _em = _ev.to_mesh(); _MH = HME.matrix_world.copy()
_EV = [_MH @ v.co for v in _em.vertices]; _ev.to_mesh_clear()
_gi = HME.vertex_groups['index_03_r'].index
_tipv = [_EV[v.index] for v in HME.data.vertices if any(g.group == _gi and g.weight > 0.5 for g in v.groups)]
_nailmats = {i for i, mm in enumerate(HME.data.materials) if mm.name == 'nail'}
_nv = set()
for poly in HME.data.polygons:
    if poly.material_index in _nailmats: _nv.update(poly.vertices)
_nail_i = [i for i in _nv if (_EV[i] - _t03).length < 2.0]; _nailv = [_EV[i] for i in _nail_i]
_tip_i = [v.index for v in HME.data.vertices if any(g.group == _gi and g.weight > 0.5 for g in v.groups)]
print('HANDDBG', len(_tipv), len(_nailv), min(((_EV[i] - _t03).length for i in _nv), default=-1))
_Dr = (_t03 - _h01).normalized()
_nc = sum(_nailv, Vector()) / len(_nailv)
_axp = _h01 + _Dr * (_nc - _h01).dot(_Dr); _Nr = (_nc - _axp); _Nr = (_Nr - _Dr * _Nr.dot(_Dr)).normalized()   # lado da unha (dorso)
_edge_i = max(_nail_i, key=lambda i: (_EV[i] - _h01).dot(_Dr)); _edge = _EV[_edge_i]                                                        # borda livre da unha
print('HAND tipverts', len(_tipv), 'nailverts', len(_nailv))
def _R(D, N):
    D = D.normalized(); N = (N - D * N.dot(D)).normalized(); S = D.cross(N)
    return Matrix((D, N, S)).transposed()
_Rr = _R(_Dr, _Nr)
# pose dos dedos: indicador estendido, os outros fechados
HRIG.rotation_mode = 'QUATERNION'
for pb in HRIG.pose.bones: pb.rotation_mode = 'QUATERNION'
def _curl(name, a, axis=None):
    pb = HRIG.pose.bones.get(name)
    if not pb: return
    L = _Dr.cross(_Nr).normalized()
    ax = (pb.bone.matrix_local.to_3x3().inverted() @ L).normalized()
    pb.rotation_quaternion = Quaternion(ax, -a)
for f in ('middle', 'ring', 'pinky'):
    for j, a in ((1, 1.2), (2, 1.4), (3, 0.9)): _curl('%s_0%d_r' % (f, j), a)
for j, a in ((1, 0.3), (2, 0.5), (3, 0.4)): _curl('thumb_0%d_r' % j, a)
def _posed():
    HRIG.matrix_world = Matrix.Identity(4); bpy.context.view_layer.update()
    ev = HME.evaluated_get(bpy.context.evaluated_depsgraph_get()); em = ev.to_mesh(); MH = HME.matrix_world.copy()
    E = {i: MH @ em.vertices[i].co for i in [_edge_i] + _tip_i[::3]}; ev.to_mesh_clear(); return E
def hand_place(C, Dw, Nw, flex, E=None):
    """Põe a borda da unha no ponto C, com o dedo na direção Dw e o dorso da unha virado para Nw."""
    _curl('index_02_r', 0.5 * flex); _curl('index_03_r', 0.6 * flex); _curl('index_01_r', 0.0)
    if E is None: E = _posed()
    R = (_R(Dw, Nw) @ _Rr.inverted()).to_4x4()
    M = Matrix.Translation(C) @ R @ Matrix.Translation(-E[_edge_i])
    HRIG.matrix_world = M
    return M, E
def hand_low(M, E):
    return min(((M @ v).z - armz((M @ v).x, (M @ v).y)) for i, v in E.items() if i != _edge_i)
HAND = True
def hand_state(t):
    vis = T_NAIL - 0.1 < t < 40.6
    HME.hide_render = not vis
    if not vis: return
    Dw = Vector((0.3, -0.55, -1.0)).normalized(); Nw = Vector((0.0, -1.0, 0.0))     # vem por trás e raspa em direção à câmera
    # trajetória da borda da unha: entra em arco, recua (antecipação), raspa na pele, segue um pouco e sobe (follow-through)
    a = sstep(T_NAIL, T_SCR - 0.6, t)
    start = Vector((-1.5, 4.5, 6.0)); ready = Vector((0.0, 0.35, 0.35))
    C = start.lerp(ready, a) + Vector((0, 0, 0.9 * math.sin(a * math.pi)))
    back = win(t, T_SCR - 0.6, T_SCR - 0.2, T_SCR - 0.05, T_SCR + 0.25)
    C.y += 0.18 * back; C.z = lerp(C.z, 0.0, sstep(T_SCR - 0.5, T_SCR - 0.05, t))
    s = sstep(T_SCR, T_OUT - 0.2, t); C.y -= 1.1 * s                       # raspa da esquerda para a direita
    lift = sstep(T_OUT - 0.3, T_OUT + 1.2, t); C.y -= 0.2 * lift; C.z += 3.0 * lift * lift; C.y += 1.5 * lift * lift
    flex = 0.12 * sstep(T_SCR - 0.1, T_SCR + 0.3, t) * (1 - lift) - 0.05 * back
    M, E = hand_place(C, Dw, Nw, flex)
    contact = sstep(T_SCR - 0.5, T_SCR - 0.05, t) * (1 - sstep(T_OUT - 0.3, T_OUT, t))
    low = hand_low(M, E)
    if contact > 0.5 or low < 0.004:                             # encosta na pele sem atravessar
        hand_place(C + Vector((0, 0, 0.004 - low)), Dw, Nw, flex, E)
