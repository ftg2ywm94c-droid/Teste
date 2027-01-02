# Flecha — mundo W3: o ombro esquerdo em corte transversal, escala real (1 unidade = 1 m).
# Eixo da flecha = +X (atravessa o quadro de lado a lado); a pele fica em x = 0 (virada para -X); o corte é o plano y = 0,
# virado para a câmera (-Y). Camadas ao longo de +X: epiderme, derme, gordura, deltoide (fibras verticais), osso no fundo.
# Vasos verticais no plano do corte: artéria (vermelho vivo), veia (vinho), artéria — cada um com parede translúcida própria.
# Estado: pull (m que a flecha voltou), open (0–1 vasos se soltando da haste), sangue (0–1 sangue escapando pelo canal).
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import flecha_obj as F

DEPTH = 0.062                    # ponta 6,2 cm dentro da pele (igual ao W2)
R_SH = F.R_SHAFT
LAY = [('Epiderme', 0.0, 0.0016), ('Derme', 0.0016, 0.0045), ('Gordura', 0.0045, 0.0150), ('Musculo', 0.0150, 0.0820), ('Osso', 0.0820, 0.1100)]
ZH = 0.10; YD = 0.045           # meia altura do bloco e profundidade atrás do corte
ROLL = 30.0                      # giro da ponta: uma lâmina aponta para a câmera (fora do tecido), as outras duas entram no tecido
VASOS = [('Arteria1', 0.0215, 0.0026, 'art'), ('Veia', 0.0345, 0.0032, 'vei'), ('Arteria2', 0.0485, 0.0022, 'art')]


def _m(name):
    m = bpy.data.materials.get(name)
    if m: return m, False
    m = bpy.data.materials.new(name); m.use_nodes = True; return m, True


def _L(nt, a, b): nt.links.new(a, b)


def mat_tecido(name, c1, c2, rough, sss, sss_r, scale, fiber=False, lobulo=False, poroso=False, wet=0.0):
    m, new = _m(name)
    if not new: return m
    nt = m.node_tree; N = nt.nodes; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord')
    if fiber:          # fibras verticais (Z) com variação: textura de ondas esticada + ruído
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 0.05); _L(nt, tc.outputs['Object'], mp.inputs[0])
        wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = scale
        wv.inputs['Distortion'].default_value = 3.0; wv.inputs['Detail'].default_value = 4; _L(nt, mp.outputs[0], wv.inputs['Vector'])
        vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 260
        mp2 = N.new('ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (1, 1, 0.035); _L(nt, tc.outputs['Object'], mp2.inputs[0]); _L(nt, mp2.outputs[0], vo.inputs['Vector'])
        fe = N.new('ShaderNodeMapRange'); fe.inputs['From Min'].default_value = 0.0; fe.inputs['From Max'].default_value = 0.06; _L(nt, vo.outputs['Distance'], fe.inputs['Value'])
        mx = N.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'; _L(nt, wv.outputs['Fac'], mx.inputs[0]); _L(nt, fe.outputs['Result'], mx.inputs[1])
        src = mx.outputs[0]
    elif lobulo:       # gordura em lóbulos (Voronoi)
        vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = scale; _L(nt, tc.outputs['Object'], vo.inputs['Vector'])
        src = vo.outputs['Distance']
    else:
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 6; _L(nt, tc.outputs['Object'], nz.inputs['Vector'])
        src = nz.outputs['Fac']
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    if lobulo: cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[1].position = 0.12
    _L(nt, src, cr.inputs[0]); _L(nt, cr.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Subsurface Weight'].default_value = sss
    b.inputs['Subsurface Radius'].default_value = sss_r; b.inputs['Subsurface Scale'].default_value = 0.004
    if wet: b.inputs['Coat Weight'].default_value = wet * 0.35; b.inputs['Coat Roughness'].default_value = 0.25
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6 if not poroso else 0.8; bp.inputs['Distance'].default_value = 0.0003
    if poroso:
        vo2 = N.new('ShaderNodeTexVoronoi'); vo2.inputs['Scale'].default_value = 900; _L(nt, tc.outputs['Object'], vo2.inputs['Vector']); _L(nt, vo2.outputs['Distance'], bp.inputs['Height'])
    else: _L(nt, src, bp.inputs['Height'])
    _L(nt, bp.outputs[0], b.inputs['Normal'])
    return m


def materiais():
    if os.environ.get('TEX_ANTIGA') != '1':      # texturas caprichadas do corpo por dentro (Bruno, 02/01/2027), as mesmas do tiro
        import sys as _s; _s.path.insert(0, '/home/user/Teste/canal/tiro/bl'); import tecidos as T
        M_ = T.materiais(LAY)
        M_.update(art=T.parede('ParedeArteriaR', (0.78, 0.20, 0.17), 0.16), vei=T.parede('ParedeVeiaR', (0.26, 0.10, 0.24), 0.10),
                  Sangue=T.sangue('SangueArterialR', (0.42, 0.012, 0.014)), SangueV=T.sangue('SangueVenosoR', (0.17, 0.008, 0.028)))
        return M_
    return dict(
        Epiderme=mat_tecido('Epiderme', (0.78, 0.55, 0.45), (0.86, 0.64, 0.53), 0.45, 0.5, (0.004, 0.0015, 0.001), 1800),
        Derme=mat_tecido('Derme', (0.86, 0.48, 0.48), (0.93, 0.60, 0.58), 0.5, 0.6, (0.004, 0.0012, 0.0008), 1200, wet=0.25),
        Gordura=mat_tecido('Gordura', (0.98, 0.80, 0.30), (0.92, 0.70, 0.22), 0.35, 0.55, (0.006, 0.004, 0.0015), 650, lobulo=True, wet=0.4),
        Musculo=mat_tecido('Musculo', (0.30, 0.018, 0.020), (0.55, 0.06, 0.055), 0.42, 0.25, (0.004, 0.0008, 0.0005), 1600, fiber=True, wet=0.55),
        Osso=mat_tecido('Osso', (0.88, 0.82, 0.68), (0.95, 0.91, 0.80), 0.55, 0.2, (0.003, 0.002, 0.0015), 900, poroso=True),
        art=mat_vaso('ParedeArteria', (0.75, 0.18, 0.16)), vei=mat_vaso('ParedeVeia', (0.40, 0.10, 0.20)),
        Sangue=mat_sangue('SangueArterial', (0.40, 0.012, 0.012)), SangueV=mat_sangue('SangueVenoso', (0.20, 0.008, 0.02)))


def mat_vaso(name, c):
    m, new = _m(name)
    if not new: return m
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = 0.22
    b.inputs['Subsurface Weight'].default_value = 0.8; b.inputs['Subsurface Radius'].default_value = (0.003, 0.0008, 0.0006); b.inputs['Subsurface Scale'].default_value = 0.003
    b.inputs['Coat Weight'].default_value = 0.15; b.inputs['Coat Roughness'].default_value = 0.2
    b.inputs['Specular IOR Level'].default_value = 0.25; b.inputs['Roughness'].default_value = 0.4
    return m


def mat_sangue(name, c):
    m, new = _m(name)
    if not new: return m
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = 0.06
    b.inputs['Coat Weight'].default_value = 0.8; b.inputs['Coat Roughness'].default_value = 0.03
    b.inputs['Subsurface Weight'].default_value = 0.35; b.inputs['Subsurface Radius'].default_value = (0.002, 0.0004, 0.0003)
    return m


def _box(name, x0, x1, z0, z1, y0, y1, mat, segx=1, segz=1, fx0=None, fx1=None):
    """Caixa fechada com fatias em Z (e em X na face do corte); fx0/fx1(z) = deslocamento dos limites em x (borda ondulada)."""
    fx0 = fx0 or (lambda z: 0.0); fx1 = fx1 or (lambda z: 0.0)
    bm = bmesh.new(); zs = np.linspace(z0, z1, segz + 1); us = np.linspace(0, 1, segx + 1)
    G = {}
    for yi, y in enumerate((y0, y1)):
        for i, z in enumerate(zs):
            xa, xb = x0 + fx0(z), x1 + fx1(z)
            for j, u in enumerate(us): G[(yi, i, j)] = bm.verts.new((xa + (xb - xa) * u, y, z))
    nz, nx = segz, segx
    for i in range(nz):
        for j in range(nx):
            bm.faces.new((G[(0, i, j)], G[(0, i, j + 1)], G[(0, i + 1, j + 1)], G[(0, i + 1, j)]))     # frente (corte)
            bm.faces.new((G[(1, i, j)], G[(1, i + 1, j)], G[(1, i + 1, j + 1)], G[(1, i, j + 1)]))     # fundo
        bm.faces.new((G[(0, i, 0)], G[(0, i + 1, 0)], G[(1, i + 1, 0)], G[(1, i, 0)]))                 # lado x0
        bm.faces.new((G[(0, i, nx)], G[(1, i, nx)], G[(1, i + 1, nx)], G[(0, i + 1, nx)]))             # lado x1
    for j in range(nx):
        bm.faces.new((G[(0, 0, j)], G[(1, 0, j)], G[(1, 0, j + 1)], G[(0, 0, j + 1)]))                 # baixo
        bm.faces.new((G[(0, nz, j)], G[(0, nz, j + 1)], G[(1, nz, j + 1)], G[(1, nz, j)]))             # cima
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return F._obj(name, bm, [mat], smooth=False)


def construir(pull=0.0, open_=0.0, sangue=0.0, seed=3):
    """Monta o ombro em corte no estado pedido. Devolve dict com os objetos."""
    sc = bpy.context.scene; M = materiais(); obs = {}
    # canal do ferimento: cilindro da haste + fenda da lâmina que está no plano do corte (vertical, para cima), até a ponta atual
    tip = DEPTH - pull
    def onda(xb, z):
        if xb <= 0.0 or xb >= LAY[-1][2]: return 0.0
        a = 0.0004 if xb < 0.005 else 0.0016
        return a * (math.sin(z * 55 + xb * 700) + 0.45 * math.sin(z * 160 + xb * 1900) + 0.25 * math.sin(z * 410 + xb * 300))
    for name, x0, x1 in LAY:
        ob = _box(name, x0, x1, -ZH, ZH, 0.0, YD, M[name], segx=6, segz=120, fx0=lambda z, a=x0: onda(a, z), fx1=lambda z, b=x1: onda(b, z)); obs[name] = ob
    # superfície da pele levemente curva (ombro): desloca a face externa em x conforme z
    for name in ('Epiderme',):
        for v in obs[name].data.vertices:
            pass
    # recorte do canal (booleano): haste (raio + 0,15 mm) até a ponta + fendas das lâminas (largura cresce quando a flecha volta)
    slit_w = 0.0015 + 0.0020 * min(1.0, pull / 0.03)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=0.0044, radius2=0.0044, depth=0.4)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'Y'))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(DEPTH + 0.0006 - 0.2, 0, 0))
    canal = F._obj('Canal', bm, [M['Derme']]); canal.hide_render = True; canal.display_type = 'WIRE'
    cutters = [canal]
    for k in range(3):                                           # as 3 fendas que as lâminas cortaram (até a ponta mais funda: 6,2 cm)
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(DEPTH + 0.004, slit_w, F.BH_R - R_SH + 0.0004), verts=bm.verts)
        bmesh.ops.translate(bm, verts=bm.verts, vec=((DEPTH + 0.004) / 2 - 0.004, 0, R_SH + (F.BH_R - R_SH) / 2))
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(120 * k + ROLL), 3, 'X'))
        c = F._obj('Fenda%d' % k, bm, [M['Derme']]); c.hide_render = True; c.display_type = 'WIRE'; cutters.append(c)
    for name, x0, x1 in LAY:
        if x0 > DEPTH + 0.002: continue
        for c in cutters:
            md = obs[name].modifiers.new('B_' + c.name, 'BOOLEAN'); md.object = c; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    # vasos cortados ao comprido pelo plano do corte: na face aparecem as duas bordas da parede (meia-cana com espessura)
    # e a luz cheia de sangue com menisco. Perto da haste a ponta se achata e fecha contra o metal (rolha);
    # quando a flecha volta (open_) a ponta se solta, abre em boca e o sangue sai.
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(0.4, 0.2, 0.4), verts=bm.verts); bmesh.ops.translate(bm, verts=bm.verts, vec=(0.05, -0.1003, 0))
    corte = F._obj('CaixaCorte', bm, [M['Derme']]); corte.hide_render = True; corte.display_type = 'WIRE'
    obs['vasos'] = []
    def sstep(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)
    for name, x, r, kind in VASOS:
        r_loc = 0.0044 if (tip - 0.058) < x < tip else R_SH
        ph = (sum(map(ord, name)) % 7) * 0.9
        for sgn in (1, -1):
            gap = r_loc + 0.00025 + open_ * 0.0024
            zs = np.concatenate([np.linspace(0, 1, 40) ** 2 * 0.012, np.linspace(0.0125, ZH - gap, 50)])
            def larg(z):                     # meia-largura do vaso ao longo de z (a partir da ponta); contínua em open_ (animação)
                fech = r * (0.30 + 0.70 * sstep(z / (3.2 * r)) ** 0.7)       # achatado e fechado na ponta
                aber = r * (1.0 + 0.25 * (1 - sstep(z / (2.5 * r))))
                return fech + (aber - fech) * open_
            def cx(z): return x + 0.0010 * math.sin((z + gap) * sgn * 38 + ph) * sstep(z / 0.010)
            for part in ('parede', 'luz'):
                bm = bmesh.new(); rows = []
                ns = 14
                for z in zs:
                    w = larg(z); c = cx(z); row = []
                    for k in range(ns + 1):
                        u = k / ns
                        if part == 'parede':                     # meia-cana externa (parede) bem rasa, na frente do tecido
                            xx = c + (u * 2 - 1) * w; yy = -0.00018 - 0.00035 * math.sqrt(max(0.0, 1 - (u * 2 - 1) ** 2))
                        else:                                     # sangue dentro: mais estreito, menisco abaulado para fora
                            wf = w * 0.74 if z > 2.0 * r else w * 0.74 * sstep(z / (2.0 * r)) ** 0.5
                            wi = wf + (w * 0.74 - wf) * open_
                            xx = c + (u * 2 - 1) * wi; yy = -0.00030 - 0.00050 * math.sqrt(max(0.0, 1 - (u * 2 - 1) ** 2)) * (1 + 0.6 * open_ * (1 - sstep(z / (3 * r))))
                        row.append(bm.verts.new((xx, yy, sgn * (gap + z))))
                    rows.append(row)
                # tampa da ponta: fecha arredondando (rolha) — os vértices da primeira linha se juntam no meio
                for i in range(len(rows) - 1):
                    for k in range(ns):
                        f = (rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k])
                        bm.faces.new(f if sgn > 0 else tuple(reversed(f)))
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                mat = M[kind] if part == 'parede' else M['Sangue' if kind == 'art' else 'SangueV']
                ob = F._obj('%s_%s_%s' % (name, part, 'cima' if sgn > 0 else 'baixo'), bm, [mat])
                obs['vasos'].append(ob)
    # camiseta por fora da pele (tecido branco, furo rasgado em volta da haste)
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=40, size=0.5)
    for v in bm.verts: v.co = Vector((-0.0025, YD * (v.co.x + 0.5), ZH * 2 * v.co.y))
    cam_ = F._obj('CamisetaCorte', bm, [F.mat_plastico('TecidoBranco', (0.85, 0.85, 0.84), 0.9, 0.1)])
    cam_.modifiers.new('Esp', 'SOLIDIFY').thickness = 0.0012
    md = cam_.modifiers.new('Furo', 'BOOLEAN'); md.object = canal; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    obs['camiseta'] = cam_
    # a flecha (mesma do W1/W2), ponta em x = tip
    arrow = F.flecha(); arrow.location = (tip, 0, 0); arrow.rotation_euler = (math.radians(ROLL), 0, 0); obs['flecha'] = arrow
    # sangue: represado (rolha) = gotas paradas nas pontas dos vasos e na fenda; escapando (sangue>0) = filete pelo canal até a pele e para fora
    obs['sangue'] = []
    rng = np.random.default_rng(seed)
    mb = bpy.data.metaballs.new('SangueMeta'); mb.resolution = 0.06; mb.render_resolution = 0.04; mb.threshold = 0.6
    K = 100.0
    def gota(co, r, sz=(1, 1, 1)):           # elipsoide achatado (sangue espalha, não é bola)
        e = mb.elements.new(); e.type = 'ELLIPSOID'; e.co = co; e.radius = r; e.size_x, e.size_y, e.size_z = sz
    for name, x, r, kind in VASOS:           # sangue represado: poça achatada na ponta de cada vaso, espremida contra a haste
        r_loc = 0.0044 if (tip - 0.058) < x < tip else R_SH
        for sgn in (1, -1):
            if open_ < 0.15:
                gota((x, -0.0005, sgn * (r_loc + 0.0010 + open_ * 0.0024)), r * 1.5, (1.25, 0.28, 0.55))
            else:                              # aberto: a boca do vaso despeja no canal (mais gotas conforme abre)
                for j in range(max(1, int(round(6 * min(1.0, open_))))):
                    gota((x - 0.0012 * j, -0.0005, sgn * (r_loc + 0.0012 + 0.0016 * (1 - j / 6))), r * (1.1 - 0.08 * j), (1.0, 0.25, 0.55))
    if sangue > 0:                             # escorre pelo canal, em direção à pele, colado na haste (filme contínuo)
        x = VASOS[-1][1]; x_fim = VASOS[-1][1] - (VASOS[-1][1] + 0.001) * min(1.0, sangue / 0.6)   # avança com o tempo
        while x > x_fim:
            for sgn in (1, -1):
                gota((x, -0.0005, sgn * (R_SH + 0.0011 + rng.normal(0, 0.00015))), 0.0013 + 0.0004 * rng.random(), (1.6, 0.25, 0.5))
            x -= 0.0012
        # sai pela boca do ferimento e escorre para baixo pela pele/camiseta (gravidade): coluna contínua que afina
        z = -(R_SH + 0.0015)
        n_esc = int(round(40 * min(1.0, max(0.0, (sangue - 0.6) / 0.4))))    # sai pela boca e escorre (gravidade) depois que o filme chega na pele
        for k in range(n_esc):
            u = k / 39
            gota((-0.0034 - 0.0004 * math.sin(u * 5), -0.0006, z - 0.035 * u), 0.0016 * (1 - 0.45 * u), (0.7, 0.35, 1.4))
        if n_esc >= 40: gota((-0.0034, -0.0006, z - 0.037), 0.0019, (0.8, 0.5, 1.0))     # gota pendurada na ponta do filete
    if sangue < 0.58:                          # sangue represado em volta da haste: encurta a partir do fundo enquanto escapa
        bm = bmesh.new(); L_ = (tip - 0.010 - 0.0065) * (1.0 - sangue / 0.6)
        bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=0.0043, radius2=0.0043, depth=L_)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'Y'))
        bmesh.ops.translate(bm, verts=bm.verts, vec=(0.0065 + L_ / 2, 0, 0))
        man = F._obj('SangueRepresado', bm, [M['SangueV']])
        md = man.modifiers.new('Corte', 'BOOLEAN'); md.object = corte; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
        obs['sangue'].append(man)
    for e in mb.elements: e.co = Vector(e.co) * K; e.radius *= K
    mo = bpy.data.objects.new('Sangue', mb); mo.scale = (1 / K,) * 3; sc.collection.objects.link(mo); mb.materials.append(M['Sangue']); obs['sangue'].append(mo)
    return obs


def luzes_e_fundo(center=(0.03, 0, 0)):
    sc = bpy.context.scene; C = Vector(center)
    w = bpy.data.worlds.new('Dentro'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.20, 0.16, 0.14, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
    def area(name, loc, size, energy, color):
        l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = energy; l.color = color
        o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = C + Vector(loc)
        o.rotation_euler = (C - o.location).to_track_quat('-Z', 'Y').to_euler(); return o
    area('Key', (-0.30, -0.22, 0.34), 0.25, 6.0, (1.0, 0.93, 0.85))
    area('Fill', (0.34, -0.20, -0.18), 0.35, 2.2, (0.86, 0.90, 1.0))
    area('Dentro', (0.06, -0.10, 0.12), 0.10, 0.8, (1.0, 0.86, 0.74))
    area('Rim', (-0.10, 0.10, 0.30), 0.15, 3.0, (1.0, 0.95, 0.9))
    # fundo: plano quente desfocado atrás e acima do bloco (nunca preto)
    m = bpy.data.materials.new('FundoW3'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.42, 0.30, 0.25, 1)
    b.inputs['Roughness'].default_value = 1.0
    bpy.ops.mesh.primitive_plane_add(size=2.0, location=(0.0, 0.25, 0.0), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(m)
