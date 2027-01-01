# Fim comum dos mundos novos: configuração do Cycles + laço de render. Precisa de CAM, state(t) e LBL definidos antes.
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('SPP', 16)); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03; sc.cycles.max_bounces = 8; sc.cycles.transparent_max_bounces = 16; sc.cycles.transmission_bounces = 8
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = float(os.environ.get('EXPO', EXPO0))
RES = os.environ.get('RES', '540x960').split('x'); sc.render.resolution_x, sc.render.resolution_y = int(RES[0]), int(RES[1]); sc.render.resolution_percentage = 100
sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', 4))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if len(argv) >= 2:
    f0, f1 = int(argv[0]), int(argv[1]); stp = int(argv[2]) if len(argv) > 2 else 1
    OUTA = os.environ.get('OUTA', '/tmp/jx'); os.makedirs(OUTA, exist_ok=True)
    TT = os.environ.get('TT')
    frames = [int(round(float(x) * 30)) for x in TT.split(',')] if TT else range(f0, f1, stp)
    for f in frames:
        fp = os.path.join(OUTA, 'f_%04d.png' % f)
        if os.path.exists(fp) and not os.environ.get('FORCE'): continue
        LBL.clear(); state(f / 30); sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
        json.dump(LBL, open(os.path.join(OUTA, 'l_%04d.json' % f), 'w'))
