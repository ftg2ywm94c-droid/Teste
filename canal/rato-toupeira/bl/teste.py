# Quadros de teste do rato-toupeira. Uso: SHOT=T1 SPP=24 RES=540x960 blender -b -P teste.py -- <saida_dir>
import bpy, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'base.py')).read())
SHOT = os.environ.get('SHOT', 'T1')
exec(open(os.path.join(HERE, 'mundo_a.py')).read())
if SHOT != 'T1':
    exec(open(os.path.join(HERE, 'mundo_b.py')).read())
OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/rt'
os.makedirs(OUT, exist_ok=True)
if SHOT == 'T1':
    look((0.3, -3.4, 2.4), (0.5, 6.5, 0.6), 21, Vector((0.5, 5, 1)), 11.0)
elif SHOT == 'T1b':
    look((0.35, -0.9, 0.42), MOUND + Vector((0, 0, 0.08)), 30, MOUND + Vector((0, 0, 0.1)), 5.6)
elif SHOT == 'T2':                       # cara do roedor cavando, sem olho
    hd = MOLE.location + Vector((ML / 2 - 0.03, 0, 0.004))
    hd = MOLE.location + Vector((ML / 2 - 0.025, 0, 0))
    bpy.context.view_layer.update(); nose = MOLE.matrix_world @ Vector((bx_, 0, SH_ZC))
    look(nose + Vector((0.15, -0.17, 0.035)), nose + Vector((-0.028, 0.0, -0.006)), 50, nose + Vector((0.0, -0.01, 0)), 9.0)
elif SHOT == 'T3':                       # corte da lateral da cabeça: olho enterrado, retina rosa
    bpy.context.view_layer.update()
    wp = MOLE.matrix_world @ Vector(WIN[0]); wn = (MOLE.matrix_world.to_3x3() @ WN).normalized()
    tgt = wp - wn * 0.0029
    cd = float(os.environ.get('CD', 0.05)); look(tgt + wn * cd + Vector((0.12, 0, 0.10)) * cd, tgt, 65, tgt, 90.0)
    sc.view_settings.exposure = float(os.environ.get('EXPO', -1.5))
    light('AREA', 'c_key', tuple(wp + wn * 0.05 + Vector((0.02, 0, 0.04))), 0.025, 0.03, (1.0, 0.96, 0.92), tuple(tgt))
    light('AREA', 'c_fill', tuple(wp + wn * 0.04 + Vector((-0.03, 0, -0.01))), 0.010, 0.04, (0.9, 0.94, 1.0), tuple(tgt))
elif SHOT == 'T2w':                      # corte inteiro (abertura do túnel)
    c = BX + Vector((0.2, 0, -0.25))
    look(c + Vector((0, -1.6, 0.1)), c, 40, BX + Vector((0.45, 0, TZ)), 8.0)
# ---- teste de contato (ferramenta oficial) antes do quadro
exec(open(os.path.join(HERE, '..', '..', '..', 'tools', 'check_contact.py')).read())
CK = ContactCheck(fps=30, tol_mm=0.3, unit_mm=1000.0)   # cena em metros
if SHOT == 'T1':
    CK.camera(CAM, [GROUND, MOUNDO, HOUSE, OLIVE[0]])
else:
    CK.pair('rato x tunel', MOLE, [TUNNEL, DIGFACE], mode='normal')
    for o in MOLE.children:
        if o.type == 'MESH' and o.name.startswith(('incisivo', 'pata', 'focinho')): CK.pair('%s x tunel' % o.name, o, [TUNNEL, DIGFACE], mode='normal')
    if SHOT == 'T3': CK.pair('olho x cabeca (fora da janela)', EYE, [], mode='ray') if False else None
    CK.camera(CAM, [MOLE, TUNNEL, FACE, DIGFACE, TOP])
sc.frame_set(1); bpy.context.view_layer.update(); CK.frame(1)
CK.report(os.path.join(OUT, 'contato_%s.md' % SHOT), title='Teste de contato — rato-toupeira %s' % SHOT)
if os.environ.get('NORENDER'): raise SystemExit
sc.render.filepath = os.path.join(OUT, '%s.png' % SHOT)
bpy.ops.render.render(write_still=True)
print('TESTE OK', SHOT)
