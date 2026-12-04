# Gera os mapas PBR (cor, rugosidade/metal, normal) do rio congelado: gelo, neve, casca, pedra, agulhas, capim.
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

def brushed(N, seed, base, lum=0.06):
    s1 = gn(N, N, 0, seed, aniso=(0.6, 40)); s2 = gn(N, N, 0, seed + 1, aniso=(0.5, 12)); s3 = gn(N, N, 0, seed + 2, aniso=(3, 300))
    c = np.ones((N, N, 3), np.float32) * base * (1 + lum * (0.6 * s1 + 0.3 * s2 + 0.5 * s3))[..., None]
    rough = 0.3 + 0.018 * s1 + 0.03 * s3
    return c, rough, (s1 * 0.6 + s2 * 0.4) * 0.5
# ======================= presídio =======================
def scratches(N, seed, n, lmin, lmax, val=(60, 160), w=1, blur=0.5):
    im = Image.new('L', (N, N), 0); dr = ImageDraw.Draw(im); r = rng(seed)
    for i in range(n):
        x, y = r.random() * N, r.random() * N; a = r.random() * 6.28; L = lmin + r.random() * (lmax - lmin)
        dr.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], fill=int(val[0] + r.random() * (val[1] - val[0])), width=w)
    return pilL(im.filter(ImageFilter.GaussianBlur(blur)))
def cracks(N, seed, n, L=200, step=6, width=1):
    im = Image.new('L', (N, N), 0); dr = ImageDraw.Draw(im); r = rng(seed)
    for i in range(n):
        x, y = r.random() * N, r.random() * N; a = r.random() * 6.28
        pts = [(x, y)]
        for k in range(int(L / step)):
            a += (r.random() - .5) * 0.7; x += math.cos(a) * step; y += math.sin(a) * step; pts.append((x, y))
            if r.random() < 0.04:
                bx, by, ba = x, y, a + (r.random() - .5) * 2
                bp = [(bx, by)]
                for j in range(int(L / step / 3)): ba += (r.random() - .5) * 0.8; bx += math.cos(ba) * step; by += math.sin(ba) * step; bp.append((bx, by))
                dr.line(bp, fill=150, width=1)
        dr.line(pts, fill=255, width=width)
    return pilL(im.filter(ImageFilter.GaussianBlur(0.7)))
def tileable_pits(N, seed, sig, th):
    return sm(th, th + 0.4, gn(N, N, sig, seed))

os.makedirs(os.path.join(OUT, 'ao'), exist_ok=True)
def voronoi_edges(N, seed, n, jitter=0.0):
    r = rng(seed); pts = r.random((n, 2)) * N
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    d1 = np.full((N, N), 1e9, np.float32); d2 = np.full((N, N), 1e9, np.float32)
    for ox in (-N, 0, N):
        for oy in (-N, 0, N):
            for p in pts:
                d = np.hypot(xx - p[0] - ox, yy - p[1] - oy)
                m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); d1 = np.where(m, d, d1)
    return d2 - d1
if want('ice'):   # gelo de rio (4 m): gelo negro transparente, rachaduras brancas, bolhas presas, pó de neve
    N = 2048; f = fbm(N, N, 1, [(260, 1), (90, .5), (30, .25)]); f2 = fbm(N, N, 2, [(60, 1), (14, .4), (4, .2)])
    e = voronoi_edges(N, 5, 26)
    warp = gn(N, N, 40, 9) * 6
    big = sm(4.5, 0.0, np.roll(e, 3, 1) + warp * 0.3)          # rachaduras poligonais grandes
    fine = cracks(N, 11, 60, L=380, step=7, width=1)             # trincas finas
    deep = blend(np.ones((N, N, 3)) * col((10, 26, 34)), col((28, 62, 74)), n01(f) ** 1.5)
    deep = blend(deep, col((6, 14, 20)), sm(0.4, 0.9, n01(f2)) * 0.5)
    c = deep.copy()
    # bolhas de ar presas: pontinhos brancos em grupos
    r_ = rng(21); bub = np.zeros((N, N), np.float32)
    for k in range(900):
        x, y = r_.integers(0, N, 2); s = r_.random() ** 3 * 3 + 0.6
        if n01(f)[y, x] < 0.45: continue
        yy, xx = np.ogrid[-8:9, -8:9]; spot = np.exp(-(xx * xx + yy * yy) / (2 * s * s))
        ys, xs = (np.arange(-8, 9) + y) % N, (np.arange(-8, 9) + x) % N; bub[np.ix_(ys, xs)] = np.maximum(bub[np.ix_(ys, xs)], spot)
    c = blend(c, col((190, 215, 228)), bub * 0.8)
    crack = np.clip(big * 0.85 + fine * 0.9, 0, 1)
    c = blend(c, col((200, 222, 235)), crack * 0.85)
    snow = sm(0.55, 0.8, n01(fbm(N, N, 31, [(220, 1), (60, .6), (10, .3)]) + 0.25 * crack))
    dust = sm(0.5, 0.75, n01(f2)) * 0.25
    c = blend(c, col((222, 232, 242)) * (0.92 + 0.08 * n01(f2))[..., None], np.clip(snow + dust, 0, 1))
    rough = 0.05 + 0.03 * n01(f2) + 0.25 * crack + 0.6 * np.clip(snow + dust, 0, 1)
    h = -crack * 0.8 + snow * 1.5 + 0.15 * f2 * snow
    save('ice', c, rough, 0, normal(h, 2.0))
if want('snow'):   # neve da margem (2 m): grãos, ondulação do vento, cristais
    N = 1024; f = fbm(N, N, 41, [(120, 1), (40, .5), (8, .25)]); wind = gn(N, N, 0, 43, aniso=(3, 24)); grain = gn(N, N, 0.7, 44)
    c = np.ones((N, N, 3), np.float32) * col((232, 238, 246)) * (0.9 + 0.06 * n01(f) + 0.02 * grain)[..., None]
    c = blend(c, col((196, 210, 228)), sm(0.6, 0.9, n01(f)) * 0.35)
    spark = (rng(45).random((N, N)) > 0.9985).astype(np.float32); spark = nd.gaussian_filter(spark, 0.6) * 4
    rough = np.clip(0.62 + 0.08 * grain - 0.4 * np.clip(spark, 0, 1), 0.15, 1)
    save('snow', np.clip(c + np.clip(spark, 0, 1)[..., None] * 0.15, 0, 1), rough, 0, normal(f * 1.2 + wind * 0.5 + grain * 0.15, 1.6))
if want('bark'):   # casca de pinheiro (1 m): placas avermelhadas com fendas fundas verticais
    N = 1024; e = voronoi_edges(N, 51, 60); pl = gn(N, N, 0, 52, aniso=(30, 4)); fiber = gn(N, N, 0, 53, aniso=(12, 1))
    fis = sm(5, 0, e * np.array([1.0])[0] + pl * 2)
    c = np.ones((N, N, 3), np.float32) * col((92, 58, 42)) * (0.8 + 0.25 * n01(pl) + 0.05 * fiber)[..., None]
    c = blend(c, col((28, 20, 16)), fis * 0.9); c = blend(c, col((120, 110, 92)), sm(0.6, 0.9, n01(gn(N, N, 30, 54))) * 0.3)
    save('bark', c, 0.85 + 0.1 * fis, 0, normal(-fis * 3 + n01(pl) * 1.5 + fiber * 0.2, 2.5))
if want('rock'):   # pedra cinza com líquen (1 m)
    N = 512; f = fbm(N, N, 61, [(40, 1), (10, .5), (2, .3)]); li = sm(0.62, 0.8, n01(gn(N, N, 18, 62)))
    c = np.ones((N, N, 3), np.float32) * col((88, 88, 90)) * (0.75 + 0.45 * n01(f))[..., None]; c = blend(c, col((120, 128, 80)), li * 0.6)
    save('rock', c, 0.8, 0, normal(f * 2, 2.0))
if want('needle'):   # agulhas de pinheiro (0.5 m): fios finos escuros
    N = 512; s = gn(N, N, 0, 71, aniso=(0.5, 6)); s2 = gn(N, N, 0, 72, aniso=(6, 0.5))
    k = sm(0.2, 1.0, np.maximum(s, s2)); c = blend(np.ones((N, N, 3)) * col((12, 28, 18)), col((40, 72, 44)), k)
    save('needle', c, 0.8, 0, normal(np.maximum(s, s2) * 1.5, 2.0))
if want('reed'):
    N = 256; s = gn(N, N, 0, 81, aniso=(0.5, 20)); c = blend(np.ones((N, N, 3)) * col((120, 96, 60)), col((170, 146, 100)), n01(s))
    save('reed', c, 0.75, 0, normal(s, 1))
if want('ao'):
    import glob
    for f in glob.glob(os.path.join(os.path.dirname(OUT), 'bl', 'ao_*.png')):
        im = Image.open(f).convert('L'); n_ = os.path.basename(f)[3:-4]
        if im.width > 1024 and n_ not in ('bankS', 'bankN', 'ice', 'pines'): im = im.resize((1024, 1024), Image.LANCZOS)
        im.save(os.path.join(OUT, 'ao', n_ + '.webp'), quality=82)
    print('ao done')
