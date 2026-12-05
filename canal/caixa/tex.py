# Gera os mapas PBR (cor, rugosidade/metal, normal) de todos os materiais da rua do caixa eletrônico.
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

# ======================= rua do caixa eletrônico (noite, chuva) =======================
def wetmask(N, seed, lo=0.5, hi=0.85, s=(160, 50, 12)):
    return nd.gaussian_filter(sm(lo, hi, fbm(N, N, seed, [(s[0], 1), (s[1], .5), (s[2], .2)])), 4, mode='wrap')
if want('asphalt'):  # asfalto molhado (4 m): agregado, remendos, trincas, poças, óleo
    N = 2048; px = 4.0 / N
    t = fbm(N, N, 401, [(300, 1), (60, .5), (8, .3)])
    agg = gn(N, N, 0.8, 402); stones = sm(1.4, 2.2, gn(N, N, 1.6, 403))
    c = np.ones((N, N, 3), np.float32) * col((38, 38, 40)) * (1 + 0.12 * t + 0.1 * agg)[..., None]
    c = blend(c, col((92, 90, 88)), stones * 0.55)
    patch = sm(1.2, 1.3, fbm(N, N, 404, [(260, 1), (80, .4)])); c = blend(c, col((26, 26, 28)), patch * 0.7)
    cr = cracks(N, 405, 14, 600, 6, 2); c = blend(c, col((12, 12, 12)), cr * 0.9)
    oil = sm(1.7, 2.6, gn(N, N, 50, 406)); c = blend(c, col((20, 19, 22)), oil * 0.5)
    pud = wetmask(N, 407, 0.45, 0.8)
    c *= (1 - 0.35 * pud)[..., None]
    rough = np.clip(0.55 + 0.1 * agg / 3 - 0.2 - 0.5 * pud - 0.15 * oil, 0.02, 1)
    save('asphalt', c, rough, 0, normal(t * 0.05 + agg * 0.08 + stones * 0.35 - cr * 0.8 - pud * (agg * 0.08 + stones * 0.35), 1.6))
if want('pavers'):  # calçada de placas de concreto 0.5 m (2 m), juntas, manchas, molhada
    N = 2048; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); px = 2.0 / N
    t = fbm(N, N, 411, [(200, 1), (40, .5), (4, .3), (1, .2)])
    c = np.ones((N, N, 3), np.float32) * col((112, 110, 106)) * (1 + 0.1 * t)[..., None]
    tile = np.floor(xx * px / 0.5) * 7 + np.floor(yy * px / 0.5) * 13; c *= (1 + 0.07 * np.sin(tile * 1.7))[..., None]
    d = np.minimum(np.minimum((xx * px) % 0.5, 0.5 - (xx * px) % 0.5), np.minimum((yy * px) % 0.5, 0.5 - (yy * px) % 0.5))
    jt = 1 - sm(0.003, 0.006, d); c = blend(c, col((30, 30, 30)), jt)
    gum = sm(2.2, 2.6, gn(N, N, 3, 412)); c = blend(c, col((60, 58, 56)), gum * 0.8)
    stain = sm(0.8, 2.0, gn(N, N, 60, 413)); c = blend(c, col((70, 66, 60)), stain * 0.35)
    pud = wetmask(N, 414, 0.55, 0.9); c *= (1 - 0.45 * pud - 0.2)[..., None]
    rough = np.clip(0.55 + 0.05 * t / 3 - 0.25 - 0.45 * pud + 0.3 * jt, 0.03, 1)
    save('pavers', c, rough, 0, normal(t * 0.04 - jt * 1.5 + gum * 0.3 - pud * t * 0.04, 1.2))
if want('brick'):  # tijolo aparente vermelho molhado (2 m): 0.23 x 0.075, argamassa, eflorescência, escorridos
    N = 2048; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); px = 2.0 / N
    X = xx * px; Y = yy * px; rh = 0.075; bw = 0.23
    row = np.floor(Y / rh); off = (row % 2) * bw / 2; bid = np.floor((X + off) / bw) + row * 37
    lx = (X + off) % bw; ly = Y % rh; m = 0.01
    mort = 1 - sm(0.0, 0.004, np.minimum(np.minimum(lx, bw - lx), np.minimum(ly, rh - ly)) - m * 0.5)
    hue = np.sin(bid * 12.9898) * 43758.5453; hue = hue - np.floor(hue)
    base = col((130, 52, 36)) * (0.78 + 0.35 * hue)[..., None] + col((40, 10, 0)) * ((np.sin(bid * 4.1) > 0.6) * 0.5)[..., None]
    t = fbm(N, N, 421, [(30, 1), (6, .6), (1.2, .4)])
    c = base * (1 + 0.12 * t)[..., None]
    c = blend(c, col((120, 116, 108)), mort * 0.95)
    eff = sm(0.6, 1.8, fbm(N, N, 422, [(120, 1), (30, .5)])) * sm(0.6, 1.0, 1 - yy / N); c = blend(c, col((170, 165, 155)), eff * 0.3)
    drip = sm(0.4, 1.4, gn(N, N, 0, 423, aniso=(200, 2))); c *= (1 - 0.25 * drip)[..., None]
    c *= 0.72
    rough = np.clip(0.75 + 0.05 * t / 3 - 0.35 * drip - 0.15 + 0.1 * mort, 0.08, 1)
    save('brick', c, rough, 0, normal(-mort * 3 + t * 0.15, 1.4))
    save('brickDark', c * col((0.55, 0.6, 0.68)) * 255 / 255 * 0.7, rough, 0, normal(-mort * 3 + t * 0.15, 1.4))
if want('curb'):  # meio-fio de concreto (1 m), quinas gastas
    N = 1024; t = fbm(N, N, 431, [(120, 1), (20, .5), (2, .3)])
    c = np.ones((N, N, 3), np.float32) * col((128, 126, 120)) * (1 + 0.14 * t)[..., None]
    dirt = sm(0.2, 1.4, gn(N, N, 30, 432)); c = blend(c, col((60, 58, 54)), dirt * 0.5); c *= 0.7
    save('curb', c, np.clip(0.6 - 0.2 * dirt, 0.1, 1), 0, normal(t * 0.1, 1))
if want('granite'):  # granito cinza polido (1 m)
    N = 1024; r = rng(441)
    g1 = sm(1.2, 1.8, gn(N, N, 1.2, 442)); g2 = sm(1.4, 2.0, gn(N, N, 0.8, 443)); g3 = gn(N, N, 6, 444)
    c = np.ones((N, N, 3), np.float32) * col((120, 118, 118)) * (1 + 0.1 * g3)[..., None]
    c = blend(c, col((30, 30, 32)), g1 * 0.9); c = blend(c, col((200, 196, 190)), g2 * 0.6); c = blend(c, col((120, 80, 70)), sm(1.8, 2.3, gn(N, N, 1, 445)) * 0.6)
    save('granite', c * 0.8, 0.14 + 0.05 * g1, 0, normal(g3 * 0.01, 1))
if want('stone'):  # pedra/concreto claro de cornija (1 m)
    N = 1024; t = fbm(N, N, 451, [(100, 1), (14, .5), (1.5, .4)])
    c = np.ones((N, N, 3), np.float32) * col((150, 144, 132)) * (1 + 0.12 * t)[..., None]
    drip = sm(0.4, 1.4, gn(N, N, 0, 452, aniso=(120, 2))); c *= (1 - 0.3 * drip)[..., None]; c *= 0.75
    save('stone', c, np.clip(0.7 - 0.3 * drip, 0.1, 1), 0, normal(t * 0.12, 1))
if want('safePaint'):  # aço do cofre pintado (martelado verde-grafite, 1 m)
    N = 1024; h = fbm(N, N, 461, [(3, 1), (1.2, .6)]); big = fbm(N, N, 462, [(60, 1)])
    c = np.ones((N, N, 3), np.float32) * col((52, 60, 58)) * (1 + 0.08 * h + 0.05 * big)[..., None]
    sc = scratches(N, 463, 300, 5, 40); c = blend(c, col((150, 152, 150)), sc * 0.5)
    save('safePaint', c, 0.42 + 0.06 * h / 3 - 0.15 * sc, 0.2 + 0.6 * sc, normal(h * 0.06 - sc * 0.1, 1))
if want('shutter'):  # porta de enrolar galvanizada (1 m): gomos de 8 cm, grafite leve, sujeira
    N = 1024; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    v = (yy / N * 12.5) % 1; prof_ = np.sin(v * 2 * np.pi) * 0.5 + 0.5
    t = fbm(N, N, 471, [(40, 1), (4, .4)])
    c = np.ones((N, N, 3), np.float32) * col((128, 132, 134)) * (0.75 + 0.35 * prof_ + 0.06 * t)[..., None]
    rust = sm(1.5, 2.2, fbm(N, N, 472, [(20, 1), (4, .5)])) * sm(0.5, 1.0, yy / N); c = blend(c, col((110, 70, 40)), rust * 0.6)
    dirt = sm(0.0, 1.0, yy / N) * 0.35; c *= (1 - dirt)[..., None]
    save('shutter', c * 0.8, 0.45 + 0.3 * rust, 0.8 - 0.6 * rust, normal(prof_ * 0.6 + t * 0.02, 2))
if want('cassette'):  # cassete de dinheiro (plástico cinza texturizado + metal, 0.5 m)
    N = 512; h = gn(N, N, 0.7, 481); c = np.ones((N, N, 3), np.float32) * col((70, 74, 80)) * (1 + 0.05 * h)[..., None]
    save('cassette', c, 0.55 + 0.04 * h, 0, normal(h * 0.05, 1))
if want('notesEdge'):  # borda das cédulas empilhadas (genéricas, sem desenho real): listras finas de papel
    N = 1024; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    lines = 0.5 + 0.5 * np.sin(xx * 2.3 + gn(N, N, 0, 491, aniso=(0.5, 30)) * 2); w = gn(N, N, 4, 492)
    c = np.ones((N, N, 3), np.float32) * col((196, 204, 186)) * (0.82 + 0.15 * lines + 0.04 * w)[..., None]
    tint = (np.sin(xx * 0.05) > 0.7)[..., None] * col((-30, -10, 10)); c = c + tint
    save('notesEdge', c, 0.85, 0, normal(lines * 0.4, 1.5))
if want('tire'):  # borracha do pneu com sulcos (0.5 m)
    N = 512; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    tread = ((np.abs(((xx / N * 16) % 1) - 0.5) < 0.12) | (np.abs(((yy / N * 6 + xx / N * 3) % 1) - 0.5) < 0.06)).astype(np.float32)
    h = gn(N, N, 1, 501); c = np.ones((N, N, 3), np.float32) * col((26, 26, 27)) * (1 + 0.1 * h)[..., None] * (1 - 0.4 * tread)[..., None]
    save('tire', c, 0.85 - 0.3 * tread * 0, 0, normal(-tread * 1.0 + h * 0.03, 2))
if want('poleGrey'):  # poste de aço pintado (1 m), ferrugem na base
    N = 512; t = fbm(N, N, 511, [(30, 1), (3, .5)]); c = np.ones((N, N, 3), np.float32) * col((70, 74, 78)) * (1 + 0.08 * t)[..., None]
    sc = scratches(N, 512, 120, 4, 30); c = blend(c, col((120, 80, 50)), sc * 0.5)
    save('poleGrey', c, 0.45 + 0.1 * sc, 0.3, normal(t * 0.03, 1))
if want('paintW'):  # tinta branca de faixa gasta (1 m)
    N = 512; t = fbm(N, N, 521, [(8, 1), (2, .5)]); wear = sm(0.6, 1.4, fbm(N, N, 522, [(30, 1), (6, .5)]))
    c = np.ones((N, N, 3), np.float32) * col((200, 198, 190)) * (1 + 0.05 * t)[..., None]; c = blend(c, col((40, 40, 42)), wear * 0.8); c *= 0.75
    save('paintW', c, 0.3 + 0.2 * wear, 0, normal(t * 0.05, 1))
if want('binGreen'):
    N = 512; t = fbm(N, N, 531, [(20, 1), (2, .5)]); c = np.ones((N, N, 3), np.float32) * col((32, 70, 48)) * (1 + 0.08 * t)[..., None]
    sc = scratches(N, 532, 200, 4, 40); c = blend(c, col((150, 150, 150)), sc * 0.4)
    save('binGreen', c, 0.4 + 0.2 * sc, 0.1, normal(t * 0.03 - sc * 0.1, 1))
if want('ao'):
    import glob
    for f in glob.glob(os.path.join(os.path.dirname(OUT), 'bl', 'ao_*.png')):
        im = Image.open(f).convert('L'); n_ = os.path.basename(f)[3:-4]
        if im.width > 1024 and n_ not in ('facade', 'side', 'road'): im = im.resize((1024, 1024), Image.LANCZOS)
        im.save(os.path.join(OUT, 'ao', n_ + '.webp'), quality=82)
    print('ao done')
