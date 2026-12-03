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

if want('conc'):  # concreto aparente de forma (2.4 m): painéis 1.2 x 2.4, furos de tirante a cada 0.6 m
    N = 2048; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); px = 2.4 / N
    t = fbm(N, N, 201, [(380, 1), (90, .55), (18, .3), (3, .2), (1, .15)])
    c = np.ones((N, N, 3), np.float32) * col((112, 112, 114)) * (1 + 0.09 * t)[..., None]
    # tom por painel e veio de compensado
    pan = np.floor(xx * px / 1.2); c *= (1 + 0.035 * np.sin(pan * 7.31 + 1.0))[..., None]
    ply = gn(N, N, 0, 202, aniso=(60, 1.2)) * 0.5 + gn(N, N, 0, 203, aniso=(200, 3)) * 0.5
    c *= (1 + 0.025 * ply)[..., None]
    dx = np.minimum((xx * px) % 1.2, 1.2 - (xx * px) % 1.2); dy = np.minimum((yy * px) % 2.4, 2.4 - (yy * px) % 2.4)
    seam = 1 - sm(0.0015, 0.005, np.minimum(dx, dy)); lip = (1 - sm(0.005, 0.012, np.minimum(dx, dy))) * (1 - seam)
    c = blend(c, col((72, 72, 74)), seam * 0.85); c *= (1 + 0.06 * lip)[..., None]
    tx = (xx * px + 0.3) % 0.6 - 0.3; ty = (yy * px + 0.3) % 0.6 - 0.3; rr = np.sqrt(tx ** 2 + ty ** 2)
    hole = 1 - sm(0.012, 0.016, rr); ring = (1 - sm(0.016, 0.028, rr)) * (1 - hole)
    c = blend(c, col((38, 38, 40)), hole); c *= (1 - 0.12 * ring)[..., None]
    # escorrimento de ferrugem e de água a partir dos furos (para baixo = v menor)
    runs = np.zeros((N, N), np.float32)
    for hy in np.arange(0.3, 2.4, 0.6):
        for hx in np.arange(0.3, 2.4, 0.6):
            cx_, cy_ = int(hx / px), int(hy / px); L = int((0.08 + rng(int(hx * 100 + hy * 10)).random() * 0.3) / px)
            x0 = max(0, cx_ - 10); x1 = min(N, cx_ + 10); y0 = max(0, cy_ - L)
            prof = np.linspace(0, 1, cy_ - y0)[:, None] ** 1.5
            runs[y0:cy_, x0:x1] = np.maximum(runs[y0:cy_, x0:x1], prof * np.exp(-((np.arange(x0, x1) - cx_) / 4.0) ** 2)[None, :])
    runs = nd.gaussian_filter(runs, 1.5)
    c = blend(c, col((92, 66, 48)), np.clip(runs, 0, 1) * 0.55)
    bug = tileable_pits(N, 204, 1.2, 2.5); bug2 = tileable_pits(N, 205, 2.4, 2.7)
    c = blend(c, col((58, 58, 60)), bug * 0.8); c = blend(c, col((70, 70, 72)), bug2 * 0.6)
    streak = sm(0.4, 1.8, gn(N, N, 0, 206, aniso=(220, 6))) * sm(-0.2, 0.9, gn(N, N, 120, 207))
    c = blend(c, col((60, 62, 66)), streak * 0.35)
    eff = sm(1.2, 2.2, gn(N, N, 60, 208)) * sm(0.3, 1.0, gn(N, N, 6, 209)); c = blend(c, col((170, 168, 160)), eff * 0.25)
    rough = 0.86 + 0.06 * t / 3 - 0.3 * streak - 0.1 * seam
    save('conc', c, rough, 0, normal(t * 0.12 + ply * 0.04 - seam * 1.2 + lip * 0.15 - hole * 3 - bug * 0.9 - bug2 * 0.7, 1.2))

if want('concSmooth'):  # concreto pré-moldado liso (1 m)
    N = 1024; t = fbm(N, N, 211, [(200, 1), (40, .5), (6, .3), (1, .2)])
    c = np.ones((N, N, 3), np.float32) * col((128, 128, 128)) * (1 + 0.06 * t)[..., None]
    bug = tileable_pits(N, 212, 1.0, 2.6); c = blend(c, col((70, 70, 72)), bug * 0.7)
    wet = sm(0.0, 1.5, gn(N, N, 0, 213, aniso=(200, 8))); c = blend(c, col((80, 82, 86)), wet * 0.3)
    save('concSmooth', c, 0.6 - 0.25 * wet + 0.05 * t / 3, 0, normal(t * 0.05 - bug * 0.6, 1))

if want('floor'):  # piso de concreto alisado (2 m), manchas, riscos, umidade
    N = 2048; t = fbm(N, N, 221, [(300, 1), (70, .6), (14, .3), (2, .15)])
    c = np.ones((N, N, 3), np.float32) * col((84, 84, 86)) * (1 + 0.1 * t)[..., None]
    sw = gn(N, N, 0, 222, aniso=(2, 30)); c *= (1 + 0.02 * sw)[..., None]
    trow = np.abs(np.sin(fbm(N, N, 223, [(120, 1), (40, .4)]) * 9)); c *= (1 + 0.03 * (trow - 0.5))[..., None]
    sc = scratches(N, 224, 1600, 8, 90); c = blend(c, col((120, 120, 122)), sc * 0.45)
    cr = cracks(N, 225, 5, 500); c = blend(c, col((30, 30, 32)), cr * 0.8)
    st = sm(0.5, 2.0, gn(N, N, 90, 226)); c = blend(c, col((64, 60, 54)), st * 0.22)
    wet = sm(0.7, 1.6, fbm(N, N, 227, [(110, 1), (30, .4)])); c = blend(c, col((52, 53, 56)), wet * 0.28)
    joint = np.zeros((N, N), np.float32); joint[:3, :] = 1; joint[:, :3] = 1; joint = nd.gaussian_filter(joint, 1, mode='wrap')
    c = blend(c, col((36, 36, 38)), joint)
    rough = 0.55 + 0.1 * t / 3 + 0.1 * sc - 0.48 * wet + 0.3 * joint
    save('floor', c, rough, 0, normal(t * 0.06 + sw * 0.03 - cr * 1.0 - sc * 0.08 - joint * 1.2, 1))

if want('ceil'):
    N = 1024; t = fbm(N, N, 231, [(180, 1), (40, .5), (6, .3), (1, .2)])
    c = np.ones((N, N, 3), np.float32) * col((120, 120, 120)) * (1 + 0.08 * t)[..., None]
    st = sm(0.6, 1.8, gn(N, N, 60, 232)) ; ring = st - nd.gaussian_filter(st, 6, mode='wrap')
    c = blend(c, col((96, 86, 70)), st * 0.35); c *= (1 - 0.15 * np.clip(ring, 0, 1))[..., None]
    bug = tileable_pits(N, 233, 1.1, 2.6); c = blend(c, col((70, 70, 70)), bug * 0.6)
    save('ceil', c, 0.92, 0, normal(t * 0.08 - bug * 0.6, 1))

if want('yard'):  # pátio externo (8 m): placas de 4 m, juntas seladas, vassourado, rachaduras, poças, óleo
    N = 2048; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); px = 8.0 / N
    t = fbm(N, N, 241, [(400, 1), (100, .6), (20, .3), (3, .25), (1, .2)])
    c = np.ones((N, N, 3), np.float32) * col((96, 96, 98)) * (1 + 0.11 * t)[..., None]
    broom = gn(N, N, 0, 242, aniso=(0.6, 25)); c *= (1 + 0.04 * broom)[..., None]
    sl = np.floor(xx * px / 4) + 2 * np.floor(yy * px / 4); c *= (1 + 0.04 * np.sin(sl * 5.1 + 2))[..., None]
    d = np.minimum(np.minimum((xx * px) % 4, 4 - (xx * px) % 4), np.minimum((yy * px) % 4, 4 - (yy * px) % 4))
    jt = 1 - sm(0.006, 0.012, d); jlip = (1 - sm(0.012, 0.03, d)) * (1 - jt)
    c = blend(c, col((22, 22, 22)), jt); c *= (1 - 0.08 * jlip)[..., None]
    moss = jlip * sm(0.4, 1.4, gn(N, N, 20, 243)); c = blend(c, col((40, 48, 28)), moss * 0.7)
    cr = cracks(N, 244, 9, 700, 7, 2); c = blend(c, col((26, 26, 26)), cr * 0.9)
    oil = sm(1.6, 2.6, gn(N, N, 40, 245)); c = blend(c, col((48, 46, 44)), oil * 0.3)
    pud = nd.gaussian_filter(sm(0.5, 0.85, fbm(N, N, 246, [(160, 1), (50, .5), (12, .2)])), 4, mode='wrap')
    c = blend(c, col((60, 61, 64)), pud * 0.18)
    damp = sm(-0.4, 0.8, fbm(N, N, 247, [(250, 1)])); c *= (1 - 0.22 * damp)[..., None]
    rough = np.clip(0.62 + 0.08 * t / 3 + 0.06 * broom / 3 - 0.3 * damp - 0.6 * pud - 0.2 * oil + 0.2 * jt, 0.03, 1)
    save('yard', c, rough, 0, normal(t * 0.12 + broom * 0.05 - cr * 1.2 - jt * 2 - pud * (t * 0.12), 1.2))

if want('gravel'):  # brita (2 m)
    N = 1024; r = rng(251); im = Image.new('RGB', (N, N), (40, 40, 40)); hm = Image.new('L', (N, N), 0)
    dr = ImageDraw.Draw(im); dh = ImageDraw.Draw(hm)
    for i in range(9000):
        x, y = r.random() * N, r.random() * N; s = 3 + r.random() * 9; g = int(70 + r.random() * 90); tint = r.random() * 14 - 7
        pts = [(x + math.cos(a) * s * (0.7 + 0.5 * r.random()), y + math.sin(a) * s * (0.7 + 0.5 * r.random())) for a in np.linspace(0, 6.28, 7)[:-1] + r.random()]
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                pp = [(px_ + ox, py_ + oy) for px_, py_ in pts]
                dr.polygon(pp, fill=(int(g + tint), g, int(g - tint))); dh.polygon(pp, fill=int(120 + r.random() * 135))
    c = pil2arr(im); h = nd.gaussian_filter(pilL(hm), 1.4, mode='wrap')
    c *= (0.7 + 0.5 * h)[..., None]; c *= 0.8
    wet = sm(0.0, 1.0, gn(N, N, 40, 252))
    save('gravel', c, 0.75 - 0.4 * wet - 0.2 * h, 0, normal(h * 2.5, 1.5))

if want('barPaint'):  # aço pintado de amarelo-segurança (0.5 m), lascas, ferrugem, escorridos
    N = 1024; t = fbm(N, N, 261, [(60, 1), (12, .5), (2, .3)])
    c = np.ones((N, N, 3), np.float32) * col((196, 150, 24)) * (1 + 0.06 * t)[..., None]
    grime = sm(-0.3, 1.2, gn(N, N, 0, 262, aniso=(80, 4))); c = blend(c, col((120, 96, 40)), grime * 0.14)
    chip = sm(1.4, 1.7, fbm(N, N, 263, [(14, 1), (4, .5)]))
    rust = sm(0.2, 0.8, gn(N, N, 6, 264)) * chip
    c = blend(c, col((52, 52, 54)), chip); c = blend(c, col((112, 56, 24)), rust * 0.8)
    run = sm(0.8, 2.0, gn(N, N, 0, 265, aniso=(50, 1.5))) * sm(0.3, 1.2, gn(N, N, 30, 266)); c = blend(c, col((120, 64, 30)), run * 0.4)
    sc = scratches(N, 267, 400, 4, 40); c = blend(c, col((150, 140, 120)), sc * 0.5)
    rough = 0.42 + 0.1 * t / 3 + 0.3 * rust + 0.1 * grime
    metal = 0.85 * chip * (1 - rust)
    save('barPaint', c, rough, metal, normal(t * 0.03 - chip * 0.4 + rust * 0.2 - sc * 0.1, 1))

if want('pin'):  # pino interno de aço temperado (UV cilíndrico: u = 1 volta, v = 4/m): 6 estrias para ver o giro
    N = 512; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    c0, r_, h = brushed(N, 271, col((204, 206, 210)), 0.03)
    fl = (xx / N * 6) % 1; groove = 1 - sm(0.0, 0.07, np.minimum(fl, 1 - fl))
    mark = ((xx / N) < 0.06).astype(np.float32)
    c = blend(c0, col((70, 72, 76)), groove * 0.85); c = blend(c, col((150, 40, 30)), nd.gaussian_filter(mark, 1, mode='wrap') * 0.0)
    temper = sm(0.5, 1.5, gn(N, N, 0, 272, aniso=(60, 2))); c = blend(c, col((150, 120, 170)), temper * 0.18)
    save('pin', c, 0.2 + 0.25 * groove, 1, normal(-groove * 1.2 + h * 0.01, 1))

if want('steel'):
    c, r_, h = brushed(1024, 281, col((178, 180, 182)))
    smud = sm(0.5, 1.6, gn(1024, 1024, 40, 282)); sc = scratches(1024, 283, 500, 6, 60)
    c = blend(c, col((120, 118, 114)), smud * 0.3); c = blend(c, col((220, 222, 224)), sc * 0.4)
    save('steel', c, r_ + 0.15 * smud + 0.1 * sc, 1, normal(h * 0.03 - sc * 0.05, 1))

if want('steelDark'):  # aço pintado grafite (1 m)
    N = 1024; t = fbm(N, N, 291, [(1.2, 1), (3, .5)]); big = fbm(N, N, 292, [(80, 1), (20, .5)])
    c = np.ones((N, N, 3), np.float32) * col((54, 57, 60)) * (1 + 0.06 * big)[..., None]
    sc = scratches(N, 293, 600, 5, 60); c = blend(c, col((140, 142, 146)), sc * 0.45)
    chip = sm(1.6, 1.9, fbm(N, N, 294, [(10, 1), (3, .5)])); c = blend(c, col((96, 50, 26)), chip * 0.7)
    save('steelDark', c, 0.5 + 0.06 * big / 3 - 0.15 * sc + 0.3 * chip, 0.35 + 0.5 * sc, normal(t * 0.015 - sc * 0.1 - chip * 0.3, 1))

if want('steelDoor'):  # porta de aço (1.2 m): chapa com rebites e marcações
    N = 1024; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); px = 1.2 / N
    t = fbm(N, N, 301, [(1.2, 1), (3, .5)]); big = fbm(N, N, 302, [(80, 1), (20, .5)])
    c = np.ones((N, N, 3), np.float32) * col((62, 70, 76)) * (1 + 0.06 * big)[..., None]
    rx = (xx * px) % 0.15 - 0.075; ry = (yy * px) % 0.6 - 0.3; rv = np.sqrt(rx ** 2 + (np.minimum(np.abs(ry), 0.3) - 0.27) ** 2)
    riv = 1 - sm(0.006, 0.009, rv)
    sc = scratches(N, 303, 700, 5, 70); c = blend(c, col((150, 152, 156)), sc * 0.45)
    kick = sm(0.0, 0.02, -((yy * px) % 1.2 - 0.25)); c = blend(c, col((90, 90, 92)), kick * 0.3)
    save('steelDoor', c, 0.48 - 0.15 * sc + 0.05 * big / 3, 0.4 + 0.4 * sc, normal(t * 0.015 + riv * 1.5 - sc * 0.1, 1))

if want('galv'):  # aço galvanizado (1 m): cristais de zinco, oxidação branca
    N = 1024; r = rng(311); im = Image.new('L', (N, N), 128); dr = ImageDraw.Draw(im)
    for i in range(1800):
        x, y = r.random() * N, r.random() * N; s = 6 + r.random() * 26
        pts = [(x + math.cos(a) * s * (0.6 + 0.6 * r.random()), y + math.sin(a) * s * (0.6 + 0.6 * r.random())) for a in np.linspace(0, 6.28, 7)[:-1]]
        dr.polygon(pts, fill=int(95 + r.random() * 80))
    sp = pilL(im.filter(ImageFilter.GaussianBlur(0.6)))
    c = np.ones((N, N, 3), np.float32) * col((150, 154, 156)) * (0.85 + 0.3 * sp)[..., None]
    wr = sm(1.2, 2.0, gn(N, N, 8, 312)); c = blend(c, col((200, 200, 196)), wr * 0.5)
    dirt = sm(0.0, 1.5, gn(N, N, 0, 313, aniso=(100, 4))); c = blend(c, col((100, 96, 90)), dirt * 0.1)
    save('galv', c, 0.38 + 0.2 * (sp - 0.5) + 0.35 * wr + 0.1 * dirt, 1 - 0.6 * wr, normal((sp - 0.5) * 0.05 - wr * 0.1, 1))

if want('mattress'):  # colchão de vinil azul-acinzentado (1 m)
    N = 1024; t = fbm(N, N, 321, [(60, 1), (8, .5), (1, .3)])
    c = np.ones((N, N, 3), np.float32) * col((66, 78, 92)) * (1 + 0.07 * t)[..., None]
    cr = scratches(N, 322, 900, 3, 20, (80, 200)); c = blend(c, col((120, 128, 136)), cr * 0.3)
    st = sm(0.7, 1.8, gn(N, N, 50, 323)); c = blend(c, col((80, 74, 60)), st * 0.3)
    save('mattress', c, 0.55 + 0.1 * t / 3 + 0.2 * cr, 0, normal(t * 0.05 - cr * 0.3, 1))

if want('blanket'):  # cobertor de lã cinza (0.5 m)
    N = 1024; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    weave = np.sin(xx / N * 2 * math.pi * 120) * np.sin(yy / N * 2 * math.pi * 120)
    fz = gn(N, N, 0.8, 331); t = fbm(N, N, 332, [(80, 1), (16, .5)])
    c = np.ones((N, N, 3), np.float32) * col((92, 92, 90)) * (1 + 0.05 * weave + 0.06 * fz + 0.05 * t)[..., None]
    band = sm(0.0, 0.004, np.abs(((yy / N) % 0.5) - 0.25) - 0.02); c *= (0.8 + 0.2 * band)[..., None]
    save('blanket', c, 0.97, 0, normal(weave * 0.05 + fz * 0.05, 1))

if want('field'):  # capim baixo molhado (4 m)
    N = 1024; t = fbm(N, N, 341, [(200, 1), (40, .6), (6, .4), (1, .4)])
    c = np.ones((N, N, 3), np.float32) * col((38, 48, 26)) * (1 + 0.25 * t)[..., None]
    dry = sm(0.3, 1.3, gn(N, N, 60, 342)); c = blend(c, col((70, 64, 40)), dry * 0.45)
    blades = gn(N, N, 0, 343, aniso=(3, 0.6)); c *= (1 + 0.15 * blades)[..., None]
    save('field', c, 0.75 - 0.2 * sm(0, 1, t), 0, normal(blades * 0.2 + t * 0.1, 1))

if want('tree'):
    N = 1024; r = rng(351); im = Image.new('RGB', (N, N), (12, 18, 10)); dr = ImageDraw.Draw(im)
    for i in range(14000):
        x, y = r.random() * N, r.random() * N; s = 2 + r.random() * 6; g = r.random()
        dr.ellipse([x - s, y - s * 0.6, x + s, y + s * 0.6], fill=(int(18 + 30 * g), int(30 + 44 * g), int(14 + 20 * g)))
    c = pil2arr(im.filter(ImageFilter.GaussianBlur(0.6)))
    save('tree', c, 0.8, 0, normal(c.mean(2) * 3, 1))

if want('hazard'):  # faixa zebrada amarela e preta gasta (1 m)
    N = 1024; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    s = ((xx + yy) / N * 8) % 1; z = (s < 0.5).astype(np.float32); z = nd.gaussian_filter(z, 0.8, mode='wrap')
    c = blend(np.ones((N, N, 3), np.float32) * col((22, 22, 22)), col((200, 158, 22)), z)
    worn = sm(0.2, 1.2, fbm(N, N, 361, [(30, 1), (6, .5)])); c = blend(c, col((80, 80, 82)), worn * 0.55)
    sc = scratches(N, 362, 800, 5, 40); c = blend(c, col((110, 110, 110)), sc * 0.4)
    save('hazard', c, 0.5 + 0.3 * worn, 0, normal(-worn * 0.2, 1))

if want('paintY'):
    N = 512; worn = sm(0.0, 1.0, fbm(N, N, 371, [(20, 1), (5, .5)]))
    c = blend(np.ones((N, N, 3), np.float32) * col((196, 154, 30)), col((90, 90, 92)), worn * 0.6)
    save('paintY', c, 0.45 + 0.3 * worn, 0, normal(-worn * 0.2, 1))

if want('grate'):  # grelha de drenagem (0.6 m)
    N = 512; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    slot = (((xx / N * 12) % 1) > 0.35).astype(np.float32); slot = nd.gaussian_filter(slot, 1, mode='wrap')
    c = blend(np.ones((N, N, 3), np.float32) * col((8, 8, 8)), col((70, 62, 54)), slot)
    rust = sm(0.4, 1.4, gn(N, N, 8, 381)) * slot; c = blend(c, col((100, 52, 24)), rust * 0.6)
    save('grate', c, 0.6 + 0.3 * rust, 0.5 * slot * (1 - rust), normal(slot * 2, 1))

if want('ao'):
    import glob
    for f in glob.glob(os.path.join(os.path.dirname(OUT), 'bl', 'ao_*.png')):
        im = Image.open(f).convert('L'); n_ = os.path.basename(f)[3:-4]
        if im.width > 1024 and n_ not in ('walls', 'slab', 'yard', 'wall'): im = im.resize((1024, 1024), Image.LANCZOS)
        im.save(os.path.join(OUT, 'ao', n_ + '.webp'), quality=82)
    print('ao done')
