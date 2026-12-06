# Gera os mapas PBR (cor, rugosidade/metal, normal) de todos os materiais do cofre.
# Convenções: textura sem flipY (linha 0 = topo da face), normal estilo OpenGL.
import numpy as np, os, sys, math, json
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex'); os.makedirs(OUT, exist_ok=True)
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FC = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf' if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf') else FB
FS = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
ONLY = sys.argv[1:]

def rng(s): return np.random.default_rng(s)
def gn(h, w, sig, seed, aniso=None):
    a = rng(seed).standard_normal((h, w)).astype(np.float32)
    a = nd.gaussian_filter(a, aniso if aniso else sig, mode='wrap')
    return (a - a.mean()) / (a.std() + 1e-8)
def fbm(h, w, seed, octs):
    out = np.zeros((h, w), np.float32)
    for i, (s, amp) in enumerate(octs): out += gn(h, w, s, seed + i * 17) * amp
    return out / sum(a for _, a in octs)
def n01(a): return (a - a.min()) / (a.max() - a.min() + 1e-8)
def sm(a, b, x): k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
def col(rgb): return np.array(rgb, np.float32) / 255.0
def blend(base, c, m): return base * (1 - m[..., None]) + c[None, None, :] * m[..., None] if c.ndim == 1 else base * (1 - m[..., None]) + c * m[..., None]
def normal(hgt, s):
    dx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * 0.5 * s
    dy = (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) * 0.5 * s
    n = np.stack([-dx, dy, np.ones_like(hgt)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5
def save(name, c=None, rough=None, metal=None, nrm=None, q=86):
    if ONLY and name not in ONLY: return
    if c is not None:
        im = Image.fromarray((np.clip(c, 0, 1) ** (1 / 1.0) * 255 + 0.5).astype(np.uint8)); im.save(os.path.join(OUT, name + '_c.webp'), quality=q, method=6)
    if rough is not None:
        if np.isscalar(rough): rough = np.full(c.shape[:2], rough, np.float32)
        h, w = rough.shape; m = np.zeros((h, w), np.float32) + (0 if metal is None else metal) if np.isscalar(metal) or metal is None else metal
        a = np.stack([np.ones((h, w), np.float32), np.clip(rough, 0.02, 1), np.clip(m, 0, 1)], -1)
        Image.fromarray((a * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name + '_r.webp'), quality=90, method=6)
    if nrm is not None:
        Image.fromarray((np.clip(nrm, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name + '_n.webp'), quality=90, method=6)
    print('saved', name, flush=True)
def want(name): return not ONLY or name in ONLY
def pil2arr(im): return np.asarray(im.convert('RGB'), np.float32) / 255.0
def pilL(im): return np.asarray(im.convert('L'), np.float32) / 255.0

# ---------------------------------------------------------------- granito polido (piso 1.2 m, placas 0.6 m)
def granite(N, seed, dark=False):
    base = col((92, 88, 86)) if dark else col((178, 170, 160))
    c = np.ones((N, N, 3), np.float32) * base
    cloud = fbm(N, N, seed, [(N / 8, 1), (N / 32, .6)])
    c *= (1 + 0.06 * cloud)[..., None]
    # cristais: manchas pretas, brancas, cinzas e rosadas
    specs = [(3.0, 1.15, col((28, 27, 28)) if not dark else col((14, 14, 15)), 0.95),
             (2.2, 1.5, col((235, 232, 226)) if not dark else col((120, 118, 116)), 0.9),
             (4.5, 1.25, col((150, 120, 112)) if not dark else col((70, 60, 58)), 0.7),
             (1.4, 1.9, col((60, 58, 60)), 0.8), (7.0, 1.6, col((120, 116, 110)), 0.5)]
    hgt = np.zeros((N, N), np.float32)
    for i, (s, th, cc, a) in enumerate(specs):
        g = gn(N, N, s, seed + 100 + i); m = sm(th, th + 0.35, g) * a
        c = blend(c, cc, m); hgt += m * 0.15
    mica = sm(2.6, 2.9, gn(N, N, 0.8, seed + 300)); c = blend(c, col((250, 250, 245)), mica * 0.6)
    return c, hgt, mica
if want('floor'):
    N = 2048; c, hgt, mica = granite(N, 11)
    T = N // 2; yy, xx = np.mgrid[0:N, 0:N]
    for qy in range(2):
        for qx in range(2):
            f = 1 + (rng(qy * 2 + qx + 5).random() - 0.5) * 0.08; c[qy * T:(qy + 1) * T, qx * T:(qx + 1) * T] *= f
    d = np.minimum(np.minimum(xx % T, T - xx % T), np.minimum(yy % T, T - yy % T)).astype(np.float32)
    grout = 1 - sm(1.5, 3.2, d)
    c = blend(c, col((62, 58, 54)), grout * 0.9)
    edge = sm(3.2, 6, d) * (1 - sm(6, 12, d)); c *= (1 + 0.05 * edge)[..., None]
    smud = n01(fbm(N, N, 40, [(120, 1), (40, .5)])); scr = np.zeros((N, N), np.float32)
    im = Image.new('L', (N, N), 0); dr = ImageDraw.Draw(im); r = rng(41)
    for i in range(900):
        x, y = r.random() * N, r.random() * N; a = r.random() * 6.28; L = 10 + r.random() * 120
        dr.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], fill=int(40 + r.random() * 90), width=1)
    scr = pilL(im.filter(ImageFilter.GaussianBlur(0.6)))
    rough = 0.06 + 0.1 * smud ** 2 + 0.25 * scr + 0.7 * grout - 0.03 * mica
    hgt = hgt * 0.4 - grout * 2.0 - scr * 0.05
    save('floor', c, rough, 0, normal(hgt, 1.4))
if want('stoneDark'):
    N = 1024; c, hgt, mica = granite(N, 21, True)
    rough = 0.12 + 0.08 * n01(fbm(N, N, 22, [(60, 1)]))
    save('stoneDark', c, rough, 0, normal(hgt * 0.3, 1))

# ---------------------------------------------------------------- mármore branco (colunas, 2 m)
if want('marble'):
    N = 2048; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    turb = fbm(N, N, 51, [(N / 6, 1), (N / 20, .5), (N / 60, .25), (6, .1)])
    v1 = np.abs(np.sin((xx / N * 2 * math.pi * 2 + yy / N * 2 * math.pi * 3) + turb * 3.2))
    v2 = np.abs(np.sin((xx / N * 2 * math.pi * 5 - yy / N * 2 * math.pi * 2) + fbm(N, N, 57, [(N / 10, 1), (20, .3)]) * 4))
    vein = nd.gaussian_filter((1 - sm(0.0, 0.1, v1)) * 0.6 + (1 - sm(0.0, 0.045, v2)) * 0.35, 1.6, mode='wrap')
    soft = nd.gaussian_filter((1 - sm(0.0, 0.45, v1)) * 0.28, 6, mode='wrap')
    c = np.ones((N, N, 3), np.float32) * col((236, 234, 230))
    c *= (1 + 0.025 * fbm(N, N, 58, [(200, 1), (30, .4)]))[..., None]
    c = blend(c, col((150, 152, 158)), np.clip(vein, 0, 1)); c = blend(c, col((196, 196, 200)), soft)
    c = blend(c, col((214, 200, 178)), sm(1.2, 2.0, gn(N, N, 90, 59)) * 0.25)
    rough = 0.07 + 0.05 * n01(fbm(N, N, 60, [(100, 1)])) + 0.04 * vein
    save('marble', c, rough, 0, normal(vein * 0.05, 1))

# ---------------------------------------------------------------- reboco pintado (2 m)
if want('plaster'):
    N = 1024
    t = fbm(N, N, 61, [(60, .6), (14, .5), (3, .35), (1, .2)])
    c = np.ones((N, N, 3), np.float32) * col((226, 219, 205)); c *= (1 + 0.018 * t + 0.02 * fbm(N, N, 62, [(250, 1)]))[..., None]
    save('plaster', c, 0.82 + 0.06 * n01(t), 0, normal(t * 0.04, 1))

# ---------------------------------------------------------------- lambri de madeira (nogueira), mapa em coordenadas de mundo (repeat 0.5)
if want('wood'):
    W_, H_ = 2048, 2048; RP = 0.5
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
    uw = xx / W_ / RP                      # metros ao longo da parede
    zw = (1 - (yy / H_) / RP) % (1 / RP)   # altura em metros
    grain = fbm(H_, W_, 71, [(None, 1)]) if False else None
    g1 = gn(H_, W_, 0, 72, aniso=(1.2, 60)); g2 = gn(H_, W_, 0, 73, aniso=(4, 180)); g3 = gn(H_, W_, 0, 74, aniso=(0.6, 12))
    ring = np.sin(yy / 9.0 + g2 * 2.5 + g1 * 0.6)
    base = col((96, 60, 38)); c = np.ones((H_, W_, 3), np.float32) * base
    c *= (1 + 0.16 * ring + 0.1 * g1 * 0.5 + 0.06 * g3)[..., None]
    # painéis: trilho inferior 0.08-0.2, painel 0.2-0.98, trilho superior 0.98-1.12; montantes a cada 1 m (10 cm)
    pu = uw % 1.0
    stile = (pu < 0.1) | (pu > 0.995)
    rail = (zw < 0.2) | (zw > 0.98)
    frame_ = stile | rail
    # moldura chanfrada do painel
    du = np.minimum(np.abs(pu - 0.1), np.abs(pu - 0.995)); dz = np.minimum(np.abs(zw - 0.2), np.abs(zw - 0.98))
    dd = np.where(frame_, 1.0, np.minimum(du, dz))
    bevel = (1 - sm(0.0, 0.03, dd)) * (~frame_)
    hgt = np.where(frame_, 0.0, -0.6 + 0.6 * sm(0.0, 0.035, dd)) + np.where(frame_, 0, 0) - (1 - sm(0, 0.004, np.minimum(np.abs(pu - 0.1), np.abs(zw - 0.2)))) * 0.3
    # nos montantes o veio é vertical
    gv = gn(H_, W_, 0, 75, aniso=(40, 1.2)); ringv = np.sin(xx / 7.0 + gn(H_, W_, 0, 76, aniso=(120, 4)) * 2.5 + gv * 0.6)
    cv = np.ones((H_, W_, 3), np.float32) * base * (1 + 0.16 * ringv + 0.05 * gv)[..., None]
    c = np.where((stile & ~rail)[..., None], cv, c)
    c *= (1 - 0.18 * bevel)[..., None]
    c = c * 0.92 + 0.0
    rough = 0.32 + 0.12 * n01(g3) + 0.1 * bevel
    save('wood', c, rough, 0, normal(hgt * 6 + g3 * 0.08, 1))

# ---------------------------------------------------------------- forro acústico (1.2 m, placas 0.6 m)
if want('ceiling'):
    N = 1024; T = N // 2; yy, xx = np.mgrid[0:N, 0:N]
    t = fbm(N, N, 81, [(2, 1), (6, .6)])
    fis = (sm(1.4, 1.9, gn(N, N, 0, 82, aniso=(1.0, 4.0))) + sm(1.5, 2.0, gn(N, N, 0, 83, aniso=(4.0, 1.0)))) * 0.5
    c = np.ones((N, N, 3), np.float32) * col((232, 230, 225)) * (1 + 0.03 * t)[..., None]; c = blend(c, col((170, 168, 162)), np.clip(fis, 0, 1) * 0.7)
    d = np.minimum(np.minimum(xx % T, T - xx % T), np.minimum(yy % T, T - yy % T)).astype(np.float32)
    bar = 1 - sm(4, 5.5, d); c = blend(c, col((240, 240, 238)), bar)
    gap = (1 - sm(5.5, 7, d)) * sm(4, 5.5, d); c *= (1 - 0.35 * gap)[..., None]
    save('ceiling', c, 0.9 - 0.5 * bar, bar * 0.6, normal(-fis * 0.5 + bar * 1.5 - gap * 2, 1))

# ---------------------------------------------------------------- concreto aparente pintado (2.4 m; tábuas de 0.3 m, furos de tirante a cada 0.6 m)
if want('concrete'):
    N = 2048; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); px = 2.4 / N
    t = fbm(N, N, 91, [(300, 1), (60, .5), (8, .3), (1.5, .25)])
    c = np.ones((N, N, 3), np.float32) * col((176, 172, 164)) * (1 + 0.07 * t)[..., None]
    board = (yy * px) % 0.3; seam = 1 - sm(0.0, 0.004, np.minimum(board, 0.3 - board))
    grainB = gn(N, N, 0, 92, aniso=(0.8, 40)) * 0.5
    c *= (1 + 0.03 * grainB)[..., None]
    rows = np.floor(yy * px / 0.3); c *= (1 + 0.025 * np.sin(rows * 12.9898) )[..., None]
    c = blend(c, col((120, 116, 110)), seam * 0.8)
    tx = (xx * px) % 0.6 - 0.3; ty = (yy * px + 0.15) % 0.6 - 0.3; rr = np.sqrt(tx ** 2 + ty ** 2)
    hole = 1 - sm(0.011, 0.014, rr); ringh = (1 - sm(0.014, 0.02, rr)) * sm(0.011, 0.014, rr)
    c = blend(c, col((70, 68, 64)), hole); c *= (1 - 0.1 * ringh)[..., None]
    pores = sm(2.3, 2.8, gn(N, N, 1.0, 93)); c = blend(c, col((110, 106, 100)), pores * 0.7)
    stains = sm(0.6, 1.6, gn(N, N, 0, 94, aniso=(160, 20))) * sm(0.2, 1.0, gn(N, N, 50, 95)); c = blend(c, col((140, 134, 124)), stains * 0.25)
    save('concrete', c, 0.88 + 0.06 * t / 3, 0, normal(t * 0.15 - seam * 1.5 - hole * 3 - pores * 0.6 + grainB * 0.1, 1))

# ---------------------------------------------------------------- aço escovado (0.5 m)
def brushed(N, seed, base, lum=0.06):
    s1 = gn(N, N, 0, seed, aniso=(0.6, 40)); s2 = gn(N, N, 0, seed + 1, aniso=(0.5, 12)); s3 = gn(N, N, 0, seed + 2, aniso=(3, 300))
    c = np.ones((N, N, 3), np.float32) * base * (1 + lum * (0.6 * s1 + 0.3 * s2 + 0.5 * s3))[..., None]
    rough = 0.3 + 0.018 * s1 + 0.03 * s3
    return c, rough, (s1 * 0.6 + s2 * 0.4) * 0.5
if want('brushed'):
    c, r_, h = brushed(1024, 101, col((196, 198, 200))); save('brushed', c, r_, 1, normal(h * 0.03, 1))

# ---------------------------------------------------------------- painel de inox com juntas e parafusos (1.2 m)
if want('steelPanel'):
    N = 2048; px = 1.2 / N; c, r_, h = brushed(N, 111, col((182, 185, 188)), 0.025)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    dx = np.minimum(xx, N - xx) * px; dy = np.minimum(yy, N - yy) * px; d = np.minimum(dx, dy)
    seam = 1 - sm(0.0015, 0.0025, d); c = blend(c, col((40, 40, 42)), seam)
    sh = (1 - sm(0.0025, 0.006, d)) * sm(0.0015, 0.0025, d); c *= (1 - 0.12 * sh)[..., None]
    hgt = h * 0.03 - seam * 2 - sh * 0.5
    # parafusos escareados a cada 0.3 m nas bordas
    im = Image.new('L', (N, N), 0); dr = ImageDraw.Draw(im); slot = Image.new('L', (N, N), 0); ds = ImageDraw.Draw(slot)
    pts = []
    for k in range(4):
        for e in (0.025, 1.2 - 0.025):
            pts += [((k * 0.3 + 0.15), e), (e, (k * 0.3 + 0.15))]
    for (u, v) in pts:
        cx, cy = u / px, v / px; R_ = 0.007 / px
        dr.ellipse([cx - R_, cy - R_, cx + R_, cy + R_], fill=255)
        ds.line([(cx - R_ * 0.8, cy - R_ * 0.25), (cx + R_ * 0.8, cy + R_ * 0.25)], fill=255, width=max(2, int(0.0012 / px)))
        ds.line([(cx - R_ * 0.25, cy + R_ * 0.8), (cx + R_ * 0.25, cy - R_ * 0.8)], fill=255, width=max(2, int(0.0012 / px)))
    sc = pilL(im.filter(ImageFilter.GaussianBlur(1))); sl = pilL(slot.filter(ImageFilter.GaussianBlur(0.7)))
    c = blend(c, col((150, 152, 155)), sc * 0.6); c = blend(c, col((25, 25, 26)), sl * sc)
    hgt += sc * 0.8 - sl * 1.2
    save('steelPanel', c, r_ + 0.1 * sc, 1, normal(hgt, 1))

# ---------------------------------------------------------------- aço da porta: acabamento "engine turned" (espirais sobrepostas), 0.8 m
if want('steelDoor'):
    N = 2048; S = 128; RAD = 74; n = N // S
    idx = np.full((N, N), -1, np.int32); cxs = []; r = rng(121)
    yy, xx = np.mgrid[-RAD:RAD + 1, -RAD:RAD + 1]; disk = (xx ** 2 + yy ** 2) <= RAD ** 2
    ang = np.zeros((N, N), np.float32); rad = np.zeros((N, N), np.float32); rot = []
    k = 0
    for j in range(n):
        for i in range(n):
            cx, cy = i * S + (S // 2 if j % 2 else 0), j * S
            ys = (np.arange(-RAD, RAD + 1) + cy) % N; xs = (np.arange(-RAD, RAD + 1) + cx) % N
            sub_i = np.ix_(ys, xs)
            blk = idx[sub_i]; blk[disk] = k; idx[sub_i] = blk
            a = np.arctan2(yy, xx).astype(np.float32); rr = np.sqrt(xx ** 2 + yy ** 2).astype(np.float32)
            ba = ang[sub_i]; ba[disk] = a[disk]; ang[sub_i] = ba
            br = rad[sub_i]; br[disk] = rr[disk]; rad[sub_i] = br
            rot.append(r.random() * 0.4); k += 1
    rot = np.array(rot, np.float32)[idx]
    ringn = np.sin(rad * 1.9 + np.sin(rad * 0.37) * 3) * 0.5 + gn(N, N, 0.7, 122) * 0.3
    bow = np.cos(2 * (ang - 0.6 + rot))
    lum = 0.62 + 0.11 * bow + 0.025 * ringn
    edge = sm(RAD - 4, RAD, rad); lum -= 0.06 * edge
    c = np.stack([lum * 0.97, lum * 0.985, lum * 1.0], -1)
    wear = sm(1.0, 2.0, gn(N, N, 60, 123)) * 0.06; c *= (1 - wear)[..., None]
    rough = 0.2 + 0.08 * (1 - bow) * 0.5 + 0.04 * edge
    hgt = ringn * 0.02 + edge * 0.1
    save('steelDoor', np.clip(c, 0, 1), rough, 1, normal(hgt, 1))

# ---------------------------------------------------------------- aço escuro (gunmetal) com desgaste
if want('steelDark'):
    N = 1024; t = fbm(N, N, 131, [(1.2, 1), (3, .5)]); big = fbm(N, N, 132, [(80, 1), (20, .5)])
    c = np.ones((N, N, 3), np.float32) * col((58, 61, 64)) * (1 + 0.05 * big)[..., None]
    im = Image.new('L', (N, N), 0); dr = ImageDraw.Draw(im); r = rng(133)
    for i in range(500):
        x, y = r.random() * N, r.random() * N; a = r.random() * 6.28; L = 5 + r.random() * 60
        dr.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], fill=int(60 + r.random() * 150), width=1)
    scr = pilL(im.filter(ImageFilter.GaussianBlur(0.5)))
    c = blend(c, col((150, 152, 155)), scr * 0.5)
    save('steelDark', c, 0.42 + 0.06 * big / 3 - 0.15 * scr, 0.75 + 0.25 * scr, normal(t * 0.015 - scr * 0.1, 1))

# ---------------------------------------------------------------- cromado / pinos / latão
if want('chrome'):
    N = 512; im = Image.new('L', (N, N), 0); dr = ImageDraw.Draw(im); r = rng(141)
    for i in range(300):
        x, y = r.random() * N, r.random() * N; a = r.random() * 6.28; L = 3 + r.random() * 30
        dr.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], fill=int(40 + r.random() * 120), width=1)
    scr = pilL(im.filter(ImageFilter.GaussianBlur(0.4)))
    c = np.ones((N, N, 3), np.float32) * col((236, 238, 240))
    save('chrome', c, 0.05 + 0.2 * scr + 0.02 * n01(gn(N, N, 30, 142)), 1, normal(-scr * 0.05, 1))
if want('pin'):
    N = 512; c, r_, h = brushed(N, 151, col((210, 212, 214)), 0.04)
    oil = sm(0.8, 1.8, gn(N, N, 30, 152)); c *= (1 - 0.05 * oil)[..., None]
    save('pin', c, 0.16 + 0.05 * r_ - 0.08 * oil, 1, normal(h * 0.01, 1))
if want('lockBrass'):
    N = 512; c, r_, h = brushed(N, 161, col((196, 160, 96)), 0.05)
    pat = sm(0.8, 2.0, fbm(N, N, 162, [(20, 1), (4, .5)])); c = blend(c, col((120, 100, 60)), pat * 0.35)
    save('lockBrass', c, 0.3 + 0.15 * pat, 1, normal(h * 0.02, 1))

# ---------------------------------------------------------------- mostrador do segredo (0-99)
if want('dialFace'):
    N = 1024; im = Image.new('RGB', (N, N), (16, 16, 18)); dr = ImageDraw.Draw(im); C = N / 2
    f = ImageFont.truetype(FC, 34)
    for i in range(100):
        a = -math.pi / 2 + i / 100 * 2 * math.pi
        L = 0.075 if i % 10 == 0 else (0.05 if i % 5 == 0 else 0.03)
        r0, r1 = C * (0.985 - L), C * 0.985
        w = 5 if i % 10 == 0 else 3
        dr.line([(C + math.cos(a) * r0, C + math.sin(a) * r0), (C + math.cos(a) * r1, C + math.sin(a) * r1)], fill=(236, 234, 228), width=w)
        if i % 10 == 0:
            tx = str(i); rr = C * 0.845; x, y = C + math.cos(a) * rr, C + math.sin(a) * rr
            t_ = Image.new('RGBA', (90, 60), (0, 0, 0, 0)); dt = ImageDraw.Draw(t_); dt.text((45, 30), tx, font=f, fill=(236, 234, 228, 255), anchor='mm')
            t_ = t_.rotate(-math.degrees(a) - 90, resample=Image.BICUBIC, expand=True); im.paste(t_, (int(x - t_.width / 2), int(y - t_.height / 2)), t_)
    dr.ellipse([C - C * 0.995, C - C * 0.995, C + C * 0.995, C + C * 0.995], outline=(140, 140, 145), width=4)
    a = pil2arr(im); gl = n01(gn(N, N, 40, 171)); a *= (1 + 0.04 * gl)[..., None]
    paint = pilL(im)
    save('dialFace', a, 0.18 + 0.25 * paint, 0, normal(paint * 0.3, 1))
if want('dialKnurl'):  # UV cilíndrico: u = volta, v = 4/m
    W_, H_ = 1024, 256; xx = np.arange(W_)[None, :].repeat(H_, 0).astype(np.float32)
    rid = np.abs(np.sin(xx / W_ * math.pi * 120)); h = rid
    c = np.ones((H_, W_, 3), np.float32) * col((228, 230, 232)) * (0.85 + 0.15 * rid)[..., None]
    save('dialKnurl', c, 0.12 + 0.1 * (1 - rid), 1, normal(h * 1.2, 1))

# ---------------------------------------------------------------- relógios da trava de horário
if want('clockFace'):
    N = 512; im = Image.new('RGB', (N, N), (60, 62, 64)); dr = ImageDraw.Draw(im); C = N / 2
    dr.ellipse([6, 6, N - 6, N - 6], fill=(242, 239, 230)); dr.ellipse([6, 6, N - 6, N - 6], outline=(150, 152, 156), width=14)
    f = ImageFont.truetype(FB, 40)
    for i in range(60):
        a = -math.pi / 2 + i / 60 * 2 * math.pi; L = 0.1 if i % 5 == 0 else 0.04
        r0, r1 = C * (0.9 - L), C * 0.9
        dr.line([(C + math.cos(a) * r0, C + math.sin(a) * r0), (C + math.cos(a) * r1, C + math.sin(a) * r1)], fill=(20, 20, 22), width=6 if i % 5 == 0 else 2)
    for h_ in range(1, 13):
        a = -math.pi / 2 + h_ / 12 * 2 * math.pi; rr = C * 0.62
        dr.text((C + math.cos(a) * rr, C + math.sin(a) * rr), str(h_), font=f, fill=(20, 20, 22), anchor='mm')
    f2 = ImageFont.truetype(FB, 20); dr.text((C, C + C * 0.32), '144 H', font=f2, fill=(150, 30, 26), anchor='mm')
    save('clockFace', pil2arr(im), 0.25, 0, None)

# ---------------------------------------------------------------- teclas (atlas 3 x 4)
if want('keys'):
    W_, H_ = 768, 1024; im = Image.new('RGB', (W_, H_), (0, 0, 0)); dr = ImageDraw.Draw(im)
    lab = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '*', '0', '#']; f = ImageFont.truetype(FB, 120); fs = ImageFont.truetype(FR, 34)
    sub = ['', 'ABC', 'DEF', 'GHI', 'JKL', 'MNO', 'PQRS', 'TUV', 'WXYZ', '', '', '']
    base, rough_, hh = brushed(256, 181, col((200, 202, 205)), 0.05)
    tile = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8))
    for k, s_ in enumerate(lab):
        c_, r_ = k % 3, k // 3; x0, y0 = c_ * 256, r_ * 256
        im.paste(tile, (x0, y0))
        dr.rounded_rectangle([x0 + 4, y0 + 4, x0 + 251, y0 + 251], 22, outline=(120, 122, 126), width=8)
        dr.text((x0 + 128, y0 + 112), s_, font=f, fill=(18, 18, 20), anchor='mm')
        if sub[k]: dr.text((x0 + 128, y0 + 200), sub[k], font=fs, fill=(40, 40, 44), anchor='mm')
    a = pil2arr(im); ink = 1 - sm(0.2, 0.4, a.mean(-1))
    save('keys', a, 0.32 + 0.3 * ink, 1 - ink, normal(-ink * 1.0, 1))

# ---------------------------------------------------------------- cofres de aluguel (atlas 9 x 10 portinholas)
if want('depositBox'):
    W_, H_ = 4096, 2048; cw, ch = W_ / 9, H_ / 10
    c, r_, h = brushed(H_, 191, col((176, 150, 104)), 0.022)
    c = np.concatenate([c, c], 1)[:, :W_]; r_ = np.concatenate([r_, r_], 1)[:, :W_]; h = np.concatenate([h, h], 1)[:, :W_]
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
    lu = (xx % cw) / cw; lv = (yy % ch) / ch
    d = np.minimum(np.minimum(lu, 1 - lu) * cw, np.minimum(lv, 1 - lv) * ch)
    rim = 1 - sm(4, 14, d); c *= (1 - 0.25 * rim)[..., None]; c = blend(c, col((60, 50, 36)), 1 - sm(1, 4, d))
    # linha interna gravada
    inner = np.abs(d - 26); eng = 1 - sm(1.0, 2.2, inner); c *= (1 - 0.35 * eng)[..., None]
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); dr = ImageDraw.Draw(im); f = ImageFont.truetype(FC, 46)
    for i in range(9):
        for j in range(10):
            x0, y0 = i * cw, (9 - j) * ch; num = '%03d' % (100 + j * 9 + i + 1)
            px0, py0 = x0 + cw * 0.36, y0 + ch * 0.36
            dr.rounded_rectangle([px0, py0, px0 + cw * 0.22, py0 + ch * 0.28], 6, fill=(222, 214, 190), outline=(90, 80, 60), width=3)
            dr.text((px0 + cw * 0.11, py0 + ch * 0.14), num, font=f, fill=(30, 26, 22), anchor='mm')
            for dx_ in (0.8, 0.88):
                cx, cy = x0 + cw * dx_, y0 + ch * 0.54
                dr.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=(120, 96, 56))
    a = pil2arr(im)
    save('depositBox', a, r_ + 0.1 * rim, 1, normal(h * 0.02 - rim * 0.6 - eng * 0.6, 1))

# ---------------------------------------------------------------- dinheiro (cédulas fictícias), atlas: topo | lateral longa | lateral curta
def note(Wn, Hn, seed):
    im = Image.new('RGB', (Wn, Hn), (150, 176, 164)); dr = ImageDraw.Draw(im); r = rng(seed)
    a = np.ones((Hn, Wn, 3), np.float32) * col((156, 182, 170))
    yy, xx = np.mgrid[0:Hn, 0:Wn].astype(np.float32)
    g1 = np.sin(xx / 7 + np.sin(yy / 23) * 4) * np.sin(yy / 6 + np.sin(xx / 31) * 3)
    a *= (1 + 0.07 * g1)[..., None]
    cx, cy = Wn * 0.7, Hn * 0.5; rr = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2); an = np.arctan2(yy - cy, xx - cx)
    ros = (1 - sm(Hn * 0.28, Hn * 0.31, rr)) * (0.5 + 0.5 * np.sin(an * 24 + rr / 3)); a = blend(a, col((80, 120, 112)), ros * 0.55)
    a = blend(a, col((214, 220, 205)), (1 - sm(Hn * 0.05, Hn * 0.12, np.abs(xx - Wn * 0.2))) * 0.45)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
    f = ImageFont.truetype(FS, int(Hn * 0.34)); fs = ImageFont.truetype(FB, int(Hn * 0.09))
    dr.text((Wn * 0.07, Hn * 0.08), '100', font=f, fill=(40, 70, 66), anchor='la')
    dr.text((Wn * 0.95, Hn * 0.92), '100', font=ImageFont.truetype(FS, int(Hn * 0.2)), fill=(40, 70, 66), anchor='rb')
    dr.text((Wn * 0.45, Hn * 0.82), 'CEM UNIDADES', font=fs, fill=(48, 80, 74), anchor='mm')
    dr.rectangle([4, 4, Wn - 5, Hn - 5], outline=(70, 100, 92), width=3)
    return im
if want('cash'):
    W_, H_ = 2048, 1024; im = Image.new('RGB', (W_, H_), (200, 200, 190))
    nW, nH = 1024, 512
    for k in range(2):
        nt = note(nW, nH, 200 + k); im.paste(nt, (0, k * nH))
    dr = ImageDraw.Draw(im); fb = ImageFont.truetype(FB, 30)
    for k in range(2):  # cinta de papel
        x0 = int(nW * 0.405); dr.rectangle([x0, k * nH, x0 + int(nW * 0.19), (k + 1) * nH], fill=(226, 205, 120)); dr.line([(x0, k * nH), (x0, (k + 1) * nH)], fill=(170, 150, 80), width=3)
        dr.line([(x0 + int(nW * 0.19), k * nH), (x0 + int(nW * 0.19), (k + 1) * nH)], fill=(170, 150, 80), width=3)
        t_ = Image.new('RGBA', (nH, 60), (0, 0, 0, 0)); ImageDraw.Draw(t_).text((nH / 2, 30), '100 x 100', font=fb, fill=(110, 80, 30, 255), anchor='mm'); t_ = t_.rotate(90, expand=True); im.paste(t_, (x0 + int(nW * 0.095) - 30, k * nH), t_)
    a = pil2arr(im)
    # laterais: bordas de papel empilhadas (5 maços por altura)
    def edges(w, h, seed, strap, split):
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        lines = np.sin(yy * 1.7 + gn(h, w, 0, seed, aniso=(0.5, 30)) * 1.5) * 0.5 + 0.5
        e = np.ones((h, w, 3), np.float32) * col((176, 196, 184)) * (0.82 + 0.18 * lines)[..., None]
        lay = (yy / h * 5) % 1; sep = 1 - sm(0.0, 0.04, np.minimum(lay, 1 - lay)); e *= (1 - 0.45 * sep)[..., None]
        if strap: m = (np.abs(xx / w - 0.5) < 0.095).astype(np.float32); e = blend(e, col((226, 205, 120)), m * (1 - sep * 0.5))
        if split: e *= (1 - 0.5 * (1 - sm(0, 3, np.abs(xx - w / 2))))[..., None]
        return e
    a[512:1024, 1024:2048] = edges(1024, 512, 211, True, False)
    a[0:512, 1024:2048] = edges(1024, 512, 212, False, True)
    ink = 1 - sm(0.3, 0.6, a.mean(-1))
    save('cash', a, 0.78 - 0.1 * ink, 0, normal(gn(H_, W_, 0.8, 213) * 0.03, 1))

# ---------------------------------------------------------------- vergalhão nervurado com ferrugem (0.25 m)
if want('rebar'):
    N = 1024; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    rib = np.abs(np.sin((xx + yy) / N * math.pi * 25)); rib2 = np.abs(np.sin((xx - yy) / N * math.pi * 25))
    h = sm(0.75, 0.95, np.maximum(rib, rib2))
    rust = n01(fbm(N, N, 221, [(30, 1), (6, .6), (1.5, .4)]))
    c = blend(np.ones((N, N, 3), np.float32) * col((70, 64, 60)), col((128, 68, 34)), sm(0.35, 0.65, rust))
    c = blend(c, col((168, 100, 52)), sm(0.7, 0.9, rust) * 0.7)
    save('rebar', c, 0.75 - 0.25 * h, 0.5 * (1 - sm(0.35, 0.65, rust)), normal(h * 1.5 + rust * 0.2, 1))

# ---------------------------------------------------------------- piso do cofre: concreto polido com agregado (1.5 m)
if want('floorVault'):
    N = 2048; t = fbm(N, N, 231, [(200, 1), (40, .5)])
    c = np.ones((N, N, 3), np.float32) * col((98, 98, 98)) * (1 + 0.07 * t)[..., None]
    for i, (s, th, cc) in enumerate([(2.5, 1.6, (150, 146, 140)), (4, 1.8, (60, 58, 56)), (1.5, 2.0, (200, 198, 194)), (6, 1.9, (120, 112, 104))]):
        m = sm(th, th + 0.25, gn(N, N, s, 232 + i)); c = blend(c, col(cc), m)
    sm_ = n01(fbm(N, N, 240, [(100, 1)]))
    save('floorVault', c, 0.18 + 0.15 * sm_, 0, normal(t * 0.02, 1))

# ---------------------------------------------------------------- sensor sísmico (face)
if want('sensor'):
    N = 512; im = Image.new('RGB', (N, N), (196, 198, 196)); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([10, 10, N - 10, N - 10], 30, outline=(160, 162, 160), width=6)
    for k in range(9): dr.rounded_rectangle([90, 120 + k * 22, N - 90, 128 + k * 22], 4, fill=(70, 72, 72))
    dr.ellipse([N - 120, 40, N - 70, 90], fill=(40, 30, 30))
    f = ImageFont.truetype(FB, 30); dr.text((N / 2, 380), 'SENSOR SÍSMICO', font=f, fill=(40, 40, 44), anchor='mm')
    dr.text((N / 2, 420), 'ZONA 04', font=ImageFont.truetype(FR, 24), fill=(70, 70, 74), anchor='mm')
    a = pil2arr(im); a *= (1 + 0.02 * gn(N, N, 1, 251))[..., None]
    save('sensor', a, 0.6, 0, normal(-(1 - sm(0.2, 0.4, a.mean(-1))) * 0.5, 1))

# ---------------------------------------------------------------- canhão de névoa
if want('fogBox'):
    N = 1024; im = Image.new('RGB', (N, N), (226, 226, 222)); dr = ImageDraw.Draw(im)
    for k in range(10): dr.rounded_rectangle([90, 60 + k * 38, N - 90, 76 + k * 38], 8, fill=(40, 40, 42))   # laterais (metade de cima)
    y0 = 560
    dr.rectangle([60, y0 + 280, N - 60, y0 + 400], fill=(242, 196, 30))
    for k in range(-4, 30): dr.polygon([(60 + k * 40, y0 + 400), (100 + k * 40, y0 + 400), (160 + k * 40, y0 + 280), (120 + k * 40, y0 + 280)], fill=(25, 25, 25))
    dr.rectangle([60, y0 + 280, N - 60, y0 + 400], outline=(25, 25, 25), width=4)
    dr.rectangle([200, y0 + 300, N - 200, y0 + 380], fill=(242, 196, 30))
    f = ImageFont.truetype(FB, 40); dr.text((N / 2, y0 + 340), 'NÉVOA DE SEGURANÇA', font=f, fill=(20, 20, 20), anchor='mm')
    for k in range(6): dr.rounded_rectangle([120 + k * 130, y0 + 60, 200 + k * 130, y0 + 230], 10, fill=(50, 50, 52))
    a = pil2arr(im); a *= (1 + 0.02 * gn(N, N, 1, 261))[..., None]
    save('fogBox', a, 0.55, 0, normal(-(1 - sm(0.1, 0.3, a.mean(-1))) * 0.6, 1))

# ---------------------------------------------------------------- furadeira: plástico texturizado, borracha, bateria
if want('drillBody'):
    N = 512; t = gn(N, N, 0.8, 271); sc = sm(1.5, 2.5, gn(N, N, 0, 272, aniso=(0.6, 8)))
    c = np.ones((N, N, 3), np.float32) * col((26, 92, 118)) * (1 + 0.03 * t)[..., None]; c = blend(c, col((90, 120, 130)), sc * 0.4)
    save('drillBody', c, 0.42 + 0.05 * t, 0, normal(t * 0.06, 1))
if want('drillGrip'):
    N = 512; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    dia = np.abs(np.sin((xx + yy) / 14)) * np.abs(np.sin((xx - yy) / 14)); t = gn(N, N, 0.7, 281)
    c = np.ones((N, N, 3), np.float32) * col((30, 31, 32)) * (1 + 0.05 * t)[..., None]
    save('drillGrip', c, 0.8 - 0.1 * dia, 0, normal(dia * 0.8 + t * 0.05, 1))
if want('drillBat'):
    N = 512; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    rib = sm(0.6, 0.9, np.abs(np.sin(yy / 10))); c = np.ones((N, N, 3), np.float32) * col((44, 46, 48)) * (1 + 0.1 * rib)[..., None]
    save('drillBat', c, 0.55, 0, normal(rib * 0.6, 1))
if want('bit'):  # UV cilíndrico (u = volta, v = 1 a cada 5 cm): duas espirais
    N = 512; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    ph = (2 * (xx / N + yy / N)) % 1; land = sm(0.08, 0.14, ph) * (1 - sm(0.42, 0.5, ph))
    c = np.ones((N, N, 3), np.float32) * col((70, 72, 76)) + land[..., None] * (col((200, 202, 206)) - col((70, 72, 76)))
    save('bit', c, 0.25 + 0.2 * (1 - land), 1, normal(land * 3, 1))

# ---------------------------------------------------------------- bolsa de lona, alças e zíper
if want('bag'):
    N = 1024; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    w1 = np.abs(np.sin(xx * math.pi / 3)); w2 = np.abs(np.sin(yy * math.pi / 3)); weave = w1 * 0.5 + w2 * 0.5
    rip = 1 - sm(0, 1.4, np.minimum(xx % 34, yy % 34)); t = fbm(N, N, 291, [(40, 1), (8, .4)])
    c = np.ones((N, N, 3), np.float32) * col((22, 23, 25)) * (1 + 0.08 * t + 0.06 * weave + 0.25 * rip)[..., None]
    dust = sm(1.2, 2.2, gn(N, N, 25, 292)); c = blend(c, col((80, 78, 74)), dust * 0.15)
    save('bag', c, 0.72 + 0.1 * weave, 0, normal(weave * 0.25 + rip * 0.4, 1))
if want('strap'):
    N = 512; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); rib = np.abs(np.sin(xx / 3)) * 0.6 + np.abs(np.sin(yy / 2)) * 0.4
    c = np.ones((N, N, 3), np.float32) * col((34, 34, 36)) * (1 + 0.1 * rib)[..., None]
    save('strap', c, 0.7, 0, normal(rib * 0.4, 1))

# ---------------------------------------------------------------- luminária (difusor prismático)
if want('lamp'):
    N = 512; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    p = np.abs(np.sin(xx / 4)) * np.abs(np.sin(yy / 4)); c = np.ones((N, N, 3), np.float32) * (0.9 + 0.1 * p)[..., None] * col((255, 250, 240))
    save('lamp', c, None, None, None)

# ---------------------------------------------------------------- AO: PNG -> WebP
if want('ao'):
    import glob
    os.makedirs(os.path.join(OUT, 'ao'), exist_ok=True)
    for f in glob.glob(os.path.join(os.path.dirname(OUT), 'bl', 'ao_*.png')):
        im = Image.open(f).convert('L'); n_ = os.path.basename(f)[3:-4]
        if im.width > 1024 and n_ not in ('floor', 'cash', 'boxesL', 'boxesR', 'vaultWall', 'cladding'): im = im.resize((1024, 1024), Image.LANCZOS)
        im.save(os.path.join(OUT, 'ao', n_ + '.webp'), quality=82)
    print('ao done')
