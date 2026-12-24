# Jararaca: materiais mais realistas (pedido do Bruno, 15/12). Executado no fim de trilha.py e corte.py.
# Reconstrói pelo nome só os materiais que existem na cena; não muda geometria nem animação.
import bpy, math
MATS = bpy.data.materials

def _wet(nt, **kw):
    d = {'Roughness': 0.2, 'Specular IOR Level': 0.5, 'Coat Weight': 0.6, 'Coat Roughness': 0.08}; d.update(kw); return P(nt, **d)

# ---- presa: marfim translúcido, base amarelada, sulcos finos ao longo do comprimento, esmalte brilhante ----
if 'fang' in MATS:
    m, nt, out = node_mat('fang'); co = texco(nt)
    mot = noise(nt, 18, 6, 0.6, co)
    col = ramp(nt, mot.outputs['Fac'], [(0.3, (0.9, 0.86, 0.74)), (0.6, (0.94, 0.92, 0.85)), (0.8, (0.97, 0.95, 0.9))]).outputs['Color']
    gr = nt.nodes.new('ShaderNodeTexWave'); gr.bands_direction = 'X'; gr.inputs['Scale'].default_value = 6.0; gr.inputs['Distortion'].default_value = 1.5; gr.inputs['Detail'].default_value = 3; nt.links.new(co, gr.inputs['Vector'])
    col = mixc(nt, 0.12, col, ramp(nt, gr.outputs['Fac'], [(0.0, (0.8, 0.76, 0.66)), (1.0, (1, 1, 1))]).outputs['Color'], 'MULTIPLY')
    b = P(nt, **{'Roughness': 0.16, 'Subsurface Weight': 0.6, 'Subsurface Radius': (1.0, 0.85, 0.6), 'Subsurface Scale': 0.02, 'Transmission Weight': 0.15,
                 'Coat Weight': 0.9, 'Coat Roughness': 0.04, 'Specular IOR Level': 0.6})
    nt.links.new(col, b.inputs['Base Color'])
    h = math_(nt, 'MULTIPLY_ADD', gr.outputs['Fac'], 0.3, noise(nt, 140, 5, 0.6, co).outputs['Fac'])
    nt.links.new(bump(nt, h, 0.12, 0.002).outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])

# ---- gordura: lóbulos amarelos de tamanhos variados, septos finos rosados e translúcidos, adipócitos, superfície úmida ----
if 'septa' in MATS:
    m, nt, out = node_mat('septa'); co = texco(nt)
    wp = nt.nodes.new('ShaderNodeTexNoise'); wp.inputs['Scale'].default_value = 1.5; wp.inputs['Detail'].default_value = 3; nt.links.new(co, wp.inputs['Vector'])
    cw = mixc(nt, 0.08, co, wp.outputs['Color'], 'LINEAR_LIGHT')                    # distorce as bordas: lóbulos irregulares
    lob = nt.nodes.new('ShaderNodeTexVoronoi'); lob.feature = 'DISTANCE_TO_EDGE'; lob.inputs['Scale'].default_value = 5.5; lob.inputs['Randomness'].default_value = 1.0; nt.links.new(cw, lob.inputs['Vector'])
    lobc = nt.nodes.new('ShaderNodeTexVoronoi'); lobc.inputs['Scale'].default_value = 5.5; lobc.inputs['Randomness'].default_value = 1.0; nt.links.new(cw, lobc.inputs['Vector'])
    sub = nt.nodes.new('ShaderNodeTexVoronoi'); sub.feature = 'DISTANCE_TO_EDGE'; sub.inputs['Scale'].default_value = 16; sub.inputs['Randomness'].default_value = 1.0; nt.links.new(cw, sub.inputs['Vector'])
    adi = nt.nodes.new('ShaderNodeTexVoronoi'); adi.feature = 'DISTANCE_TO_EDGE'; adi.inputs['Scale'].default_value = 70; adi.inputs['Randomness'].default_value = 1.0; nt.links.new(co, adi.inputs['Vector'])
    base = ramp(nt, lobc.outputs['Color'], [(0.0, (0.95, 0.74, 0.34)), (0.5, (0.99, 0.85, 0.48)), (1.0, (1.0, 0.91, 0.62))]).outputs['Color']
    base = mixc(nt, 0.35, base, ramp(nt, adi.outputs['Distance'], [(0.0, (0.86, 0.68, 0.42)), (0.1, (1, 1, 1))]).outputs['Color'], 'MULTIPLY')
    base = mixc(nt, 0.25, base, ramp(nt, sub.outputs['Distance'], [(0.0, (0.88, 0.66, 0.46)), (0.05, (1, 1, 1))]).outputs['Color'], 'MULTIPLY')
    sep = ramp(nt, lob.outputs['Distance'], [(0.0, (1, 1, 1)), (0.022, (1, 1, 1)), (0.05, (0, 0, 0))]).outputs['Color']
    capn = ramp(nt, noise(nt, 40, 4, 0.5, co).outputs['Fac'], [(0.45, (0.86, 0.6, 0.56)), (0.62, (0.72, 0.2, 0.2))]).outputs['Color']   # capilares nos septos
    col = mixc(nt, sep, base, capn)
    b = _wet(nt, **{'Roughness': 0.22, 'Subsurface Weight': 0.85, 'Subsurface Radius': (1.0, 0.75, 0.35), 'Subsurface Scale': 0.05, 'Coat Weight': 0.55})
    nt.links.new(col, b.inputs['Base Color'])
    dome = ramp(nt, lob.outputs['Distance'], [(0.0, (0, 0, 0)), (0.25, (1, 1, 1))]).outputs['Color']
    h = math_(nt, 'MULTIPLY_ADD', adi.outputs['Distance'], 0.6, math_(nt, 'MULTIPLY_ADD', sub.outputs['Distance'], 0.8, dome))
    nt.links.new(bump(nt, h, 0.45, 0.02).outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])

# ---- fáscia: lâmina branco-prateada, fina e brilhante, com fibras cruzadas ----
if 'fascia' in MATS:
    m, nt, out = node_mat('fascia'); co = texco(nt)
    wf = nt.nodes.new('ShaderNodeTexWave'); wf.bands_direction = 'X'; wf.inputs['Scale'].default_value = 2.5; wf.inputs['Distortion'].default_value = 6; wf.inputs['Detail'].default_value = 4; nt.links.new(co, wf.inputs['Vector'])
    col = ramp(nt, wf.outputs['Fac'], [(0.0, (0.9, 0.85, 0.84)), (1.0, (0.95, 0.93, 0.91))]).outputs['Color']
    b = _wet(nt, **{'Roughness': 0.25, 'Subsurface Weight': 0.6, 'Subsurface Radius': (1, 0.8, 0.7), 'Subsurface Scale': 0.02, 'Coat Weight': 0.7})
    nt.links.new(col, b.inputs['Base Color']); nt.links.new(bump(nt, wf.outputs['Fac'], 0.2, 0.004).outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])

# ---- vasinhos: parede translúcida, cor com variação (mais escuro onde é mais grosso) ----
if 'vessel' in MATS:
    m, nt, out = node_mat('vessel'); co = texco(nt)
    col = ramp(nt, noise(nt, 6, 5, 0.6, co).outputs['Fac'], [(0.3, (0.48, 0.04, 0.06)), (0.6, (0.66, 0.09, 0.09)), (0.8, (0.76, 0.18, 0.16))]).outputs['Color']
    b = _wet(nt, **{'Roughness': 0.2, 'Subsurface Weight': 0.8, 'Subsurface Radius': (1, 0.2, 0.15), 'Subsurface Scale': 0.03, 'Coat Weight': 0.8})
    nt.links.new(col, b.inputs['Base Color']); nt.links.new(bump(nt, noise(nt, 60, 5, 0.6, co).outputs['Fac'], 0.15, 0.003).outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])

# ---- pele da perna: menos laranja, manchinhas de vermelhidão, sardas, canela mais seca ----
if 'legskin' in MATS:
    ntl = MATS['legskin'].node_tree
    bsl = [n for n in ntl.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    for n in ntl.nodes:                                     # tom base: multiplica com bege rosado, não laranja
        if n.type == 'MIX_RGB' and n.blend_type == 'MULTIPLY' and abs(n.inputs[2].default_value[0] - L3((0.78, 0.5, 0.36))[0]) < 1e-4:
            n.inputs[2].default_value = (*L3((0.9, 0.72, 0.62)), 1); n.inputs[0].default_value = 0.45
    lk = bsl.inputs['Base Color'].links[0]; src = lk.from_socket; ntl.links.remove(lk); co = texco(ntl)
    blot = noise(ntl, 0.9, 4, 0.55, co)
    red_ = ramp(ntl, blot.outputs['Fac'], [(0.35, (1, 1, 1)), (0.7, (0.93, 0.78, 0.76))]).outputs['Color']
    c = mixc(ntl, 0.8, src, red_, 'MULTIPLY')
    fr = ntl.nodes.new('ShaderNodeTexVoronoi'); fr.inputs['Scale'].default_value = 3.2; fr.inputs['Randomness'].default_value = 1.0; ntl.links.new(co, fr.inputs['Vector'])
    frm = math_(ntl, 'MULTIPLY', ramp(ntl, fr.outputs['Distance'], [(0.0, (1, 1, 1)), (0.06, (0, 0, 0))]).outputs['Color'], math_(ntl, 'GREATER_THAN', fr.outputs['Color'], 0.82))
    c = mixc(ntl, math_(ntl, 'MULTIPLY', frm, 0.45), c, (0.55, 0.34, 0.24))
    ntl.links.new(c, bsl.inputs['Base Color'])
    bsl.inputs['Coat Weight'].default_value = 0.06; bsl.inputs['Specular IOR Level'].default_value = 0.38
    bsl.inputs['Sheen Weight'].default_value = 0.15; bsl.inputs['Sheen Roughness'].default_value = 0.6

# ---- meia: canelado de verdade (~2,5 mm), fios felpudos, encardida embaixo ----
if 'sock' in MATS:
    m, nt, out = node_mat('sock'); co = texco(nt)
    rib = nt.nodes.new('ShaderNodeTexWave'); rib.wave_type = 'RINGS'; rib.rings_direction = 'Z'; rib.inputs['Scale'].default_value = 3.0; nt.links.new(co, rib.inputs['Vector'])
    fz = noise(nt, 60, 8, 0.7, co); sz = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co, sz.inputs[0])
    dirt = nt.nodes.new('ShaderNodeMapRange'); dirt.inputs['From Min'].default_value = -1.0; dirt.inputs['From Max'].default_value = -3.5; nt.links.new(sz.outputs['Z'], dirt.inputs['Value'])
    col = ramp(nt, fz.outputs['Fac'], [(0.35, (0.84, 0.84, 0.82)), (0.65, (0.93, 0.93, 0.91))]).outputs['Color']
    col = mixc(nt, math_(nt, 'MULTIPLY', dirt.outputs['Result'], 0.5), col, (0.7, 0.64, 0.55), 'MULTIPLY')
    b = P(nt, **{'Roughness': 0.95, 'Sheen Weight': 0.8, 'Sheen Roughness': 0.4})
    nt.links.new(col, b.inputs['Base Color'])
    nt.links.new(bump(nt, math_(nt, 'MULTIPLY_ADD', fz.outputs['Fac'], 0.3, rib.outputs['Fac']), 0.35, 0.05).outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])

# ---- tênis: malha mescla (fileiras de pontos), faixa escura, poeira de trilha perto da sola ----
if 'upper' in MATS:
    m, nt, out = node_mat('upper'); co = texco(nt); sz = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co, sz.inputs[0])
    rows = nt.nodes.new('ShaderNodeTexWave'); rows.bands_direction = 'Z'; rows.inputs['Scale'].default_value = 2.6; rows.inputs['Distortion'].default_value = 0.6; nt.links.new(co, rows.inputs['Vector'])
    cols = nt.nodes.new('ShaderNodeTexWave'); cols.bands_direction = 'X'; cols.inputs['Scale'].default_value = 3.4; cols.inputs['Distortion'].default_value = 0.6; nt.links.new(co, cols.inputs['Vector'])
    loop = math_(nt, 'MULTIPLY', rows.outputs['Fac'], cols.outputs['Fac'])
    mel = noise(nt, 14, 6, 0.7, co)
    col = ramp(nt, mel.outputs['Fac'], [(0.35, (0.72, 0.73, 0.75)), (0.5, (0.84, 0.84, 0.85)), (0.68, (0.93, 0.93, 0.93))]).outputs['Color']
    col = mixc(nt, 0.3, col, ramp(nt, loop, [(0.0, (0.75, 0.75, 0.77)), (0.6, (1, 1, 1))]).outputs['Color'], 'MULTIPLY')
    band = nt.nodes.new('ShaderNodeMapRange'); band.inputs['From Min'].default_value = 4.25; band.inputs['From Max'].default_value = 4.0; nt.links.new(sz.outputs['Z'], band.inputs['Value'])
    col = mixc(nt, band.outputs['Result'], col, (0.3, 0.31, 0.34))
    toe = nt.nodes.new('ShaderNodeMapRange'); toe.inputs['From Min'].default_value = 15.5; toe.inputs['From Max'].default_value = 16.0; nt.links.new(sz.outputs['X'], toe.inputs['Value'])
    col = mixc(nt, math_(nt, 'MULTIPLY', toe.outputs['Result'], 0.7), col, (0.3, 0.31, 0.34))
    dz = nt.nodes.new('ShaderNodeMapRange'); dz.inputs['From Min'].default_value = 6.0; dz.inputs['From Max'].default_value = 2.5; nt.links.new(sz.outputs['Z'], dz.inputs['Value'])
    dm = math_(nt, 'MULTIPLY', dz.outputs['Result'], ramp(nt, noise(nt, 2.2, 6, 0.65, co).outputs['Fac'], [(0.35, (0.2, 0.2, 0.2)), (0.7, (0.75, 0.75, 0.75))]).outputs['Color'])
    col = mixc(nt, dm, col, (0.6, 0.5, 0.38), 'MULTIPLY')
    b = P(nt, **{'Roughness': 0.85, 'Sheen Weight': 0.5, 'Sheen Roughness': 0.45})
    nt.links.new(col, b.inputs['Base Color'])
    nt.links.new(bump(nt, math_(nt, 'MULTIPLY_ADD', mel.outputs['Fac'], 0.2, loop), 0.45, 0.06).outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
# sola de borracha: levemente amarelada, poros finos, terra grudada na parte de baixo
if 'sole' in MATS:
    m, nt, out = node_mat('sole'); co = texco(nt); sz = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co, sz.inputs[0])
    col = ramp(nt, noise(nt, 3, 5, 0.6, co).outputs['Fac'], [(0.3, (0.88, 0.86, 0.8)), (0.7, (0.94, 0.93, 0.9))]).outputs['Color']
    dz = nt.nodes.new('ShaderNodeMapRange'); dz.inputs['From Min'].default_value = 1.6; dz.inputs['From Max'].default_value = 0.2; nt.links.new(sz.outputs['Z'], dz.inputs['Value'])
    dm = math_(nt, 'MULTIPLY', dz.outputs['Result'], ramp(nt, noise(nt, 4, 6, 0.7, co).outputs['Fac'], [(0.3, (0.1, 0.1, 0.1)), (0.65, (0.9, 0.9, 0.9))]).outputs['Color'])
    col = mixc(nt, dm, col, (0.52, 0.42, 0.3), 'MULTIPLY')
    b = P(nt, **{'Roughness': 0.62, 'Specular IOR Level': 0.4, 'Sheen Weight': 0.1})
    nt.links.new(col, b.inputs['Base Color']); nt.links.new(bump(nt, noise(nt, 90, 4, 0.5, co).outputs['Fac'], 0.12, 0.01).outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
# boca da cobra: mucosa rosa-acinzentada úmida (não rosa de plástico)
if 'mouth' in MATS:
    m, nt, out = node_mat('mouth'); co = texco(nt)
    col = ramp(nt, noise(nt, 8, 6, 0.6, co).outputs['Fac'], [(0.3, (0.7, 0.48, 0.5)), (0.7, (0.84, 0.62, 0.62))]).outputs['Color']
    b = _wet(nt, **{'Roughness': 0.18, 'Subsurface Weight': 0.7, 'Subsurface Radius': (1, 0.4, 0.4), 'Subsurface Scale': 0.05, 'Coat Weight': 0.7})
    nt.links.new(col, b.inputs['Base Color']); nt.links.new(bump(nt, noise(nt, 30, 6, 0.6, co).outputs['Fac'], 0.3, 0.01).outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
# sangue: vermelho profundo, translúcido nas bordas, brilho úmido (não plástico)
if 'blood' in MATS:
    m, nt, out = node_mat('blood'); co = texco(nt)
    b = P(nt, **{'Base Color': (*L3((0.46, 0.015, 0.025)), 1), 'Roughness': 0.06, 'Subsurface Weight': 0.6, 'Subsurface Radius': (1, 0.08, 0.06), 'Subsurface Scale': 0.05,
                 'Transmission Weight': 0.15, 'IOR': 1.36, 'Coat Weight': 0.3, 'Coat Roughness': 0.04, 'Specular IOR Level': 0.5})
    nt.links.new(bump(nt, noise(nt, 40, 3, 0.5, co).outputs['Fac'], 0.04, 0.002).outputs['Normal'], b.inputs['Normal']); nt.links.new(b.outputs[0], out.inputs[0])
print('REALISMO OK')
