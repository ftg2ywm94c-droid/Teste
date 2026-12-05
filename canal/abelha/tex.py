# Texturas: pele macro (cor quente, poros, sulcos), corte transversal da pele, asas.
import numpy as np, os
from PIL import Image, ImageDraw, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex'); os.makedirs(D, exist_ok=True)
rg = np.random.default_rng(5)
def fbm(n, oct=6, seed=0, base=4):
    r = np.random.default_rng(seed); out = np.zeros((n, n), np.float32); amp = 1; tot = 0
    for o in range(oct):
        s = base * 2 ** o; g = r.random((s + 1, s + 1)).astype(np.float32); g[-1] = g[0]; g[:, -1] = g[:, 0]
        im = np.array(Image.fromarray(g[:-1, :-1]).resize((n, n), Image.BICUBIC)) if False else None
        x = np.linspace(0, s, n, endpoint=False); i0 = x.astype(int); f = x - i0; f = f * f * (3 - 2 * f)
        a = g[i0][:, i0] * (1 - f)[None, :] + g[i0][:, (i0 + 1)] * f[None, :]
        b = g[i0 + 1][:, i0] * (1 - f)[None, :] + g[i0 + 1][:, (i0 + 1)] * f[None, :]
        v = a * (1 - f)[:, None] + b * f[:, None]; out += v * amp; tot += amp; amp *= 0.5
    return out / tot
def save(a, name, mode='RGB', q=90):
    Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8), mode).save(os.path.join(D, name + '.webp'), quality=q)
def normal_from(h, strength):
    gy, gx = np.gradient(h); n = np.dstack([-gx * strength, -gy * strength, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * 0.5 + 0.5
# ---------- pele (1 tile = 0,8 cm) ----------
N = 2048
# sulcos em losango (linhas da pele) + poros + manchas
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
warp = fbm(N, 5, 1, 4) * 0.08
def lines(ang, per, w):
    u = (xx + warp) * np.cos(ang) + (yy + warp * 0.7) * np.sin(ang); d = np.abs(((u * per) % 1) - 0.5); return np.clip(1 - d / w, 0, 1) ** 2
fur_ = np.maximum(lines(0.52, 7, 0.09) * (0.6 + 0.4 * fbm(N, 3, 2, 8)), lines(-0.6, 6, 0.08) * (0.6 + 0.4 * fbm(N, 3, 3, 8)))
fur_ = np.maximum(fur_, lines(1.4, 3, 0.05) * 0.6)
pores = np.zeros((N, N), np.float32); im = Image.new('L', (N, N), 0); dr = ImageDraw.Draw(im)
for i in range(900):
    x, y = rg.random(2) * N; r = 2 + rg.random() * 3; dr.ellipse([x - r, y - r, x + r, y + r], fill=int(160 + 90 * rg.random()))
pores = np.array(im.filter(ImageFilter.GaussianBlur(1.6))).astype(np.float32) / 255
micro = fbm(N, 7, 4, 16)
h = 0.55 * micro - 0.9 * fur_ - 1.0 * pores
save(normal_from(h, 22), 'skin_n')
c0 = np.array([0.78, 0.46, 0.32]); c1 = np.array([0.86, 0.55, 0.38]); red = np.array([0.80, 0.36, 0.28]); frk = np.array([0.62, 0.38, 0.24])
m = fbm(N, 5, 7, 3)[..., None]; col = c0 + (c1 - c0) * m
col = col + (red - col) * (np.clip(fbm(N, 4, 8, 6) - 0.55, 0, 1) * 1.2)[..., None]
col = col * (1 - 0.18 * fur_[..., None]) * (1 - 0.35 * pores[..., None])
freck = np.clip((fbm(N, 4, 9, 20) - 0.72) * 6, 0, 1)[..., None]; col = col + (frk - col) * freck * 0.5
save(col ** 1.0, 'skin_c')
save(np.dstack([0.45 + 0.25 * fur_ + 0.2 * pores] * 3), 'skin_r')
# ---------- corte transversal: x de -1 a 1 cm (4096 px), profundidade 0 a 0,6 cm (1228 px) ----------
W, H = 4096, 1228; PX = 2048.0
img = Image.new('RGB', (W, H)); d = ImageDraw.Draw(img)
X = np.arange(W) / PX - 1
rid = lambda x: 0.03 + 0.012 * (0.5 + 0.5 * np.cos(x * 2 * np.pi / 0.032)) ** 1.6 + 0.002 * np.sin(x * 2 * np.pi / 0.013 + 1)   # junção derme-epiderme
arr = np.zeros((H, W, 3), np.float32); Y = (np.arange(H) / PX)[:, None]
ep = rid(X)[None, :]
fiber = fbm(1024, 6, 11, 8); fiber = np.array(Image.fromarray(fiber).resize((W, H))).astype(np.float32)
str_ = np.array(Image.fromarray((fbm(1024, 5, 12, 32) * 255).astype(np.uint8)).resize((W // 8, H))).astype(np.float32) / 255
str_ = np.array(Image.fromarray((str_ * 255).astype(np.uint8)).resize((W, H))).astype(np.float32) / 255
dermA = np.array([0.93, 0.58, 0.55]); dermB = np.array([0.98, 0.72, 0.66])
derm = dermA + (dermB - dermA) * (0.5 + 0.5 * np.sin((Y * 90 + fiber * 9 + X[None, :] * 7)))[..., None] * 0.8
derm *= (0.9 + 0.2 * str_[..., None])
fatT = np.broadcast_to(Y > 0.22 + 0.01 * np.sin(X[None, :] * 9), (H, W))
arr[:] = derm
# epiderme
epi = np.array([0.96, 0.78, 0.62]); basal = np.array([0.72, 0.45, 0.32]); horn = np.array([0.98, 0.9, 0.74])
cells = fbm(1024, 2, 13, 96); cells = np.array(Image.fromarray(cells).resize((W, H))).astype(np.float32)
m_ep = np.broadcast_to(Y < ep, (H, W)); arr[m_ep] = (epi * (0.9 + 0.2 * cells[..., None]))[m_ep]
m_b = np.broadcast_to((Y < ep) & (Y > ep - 0.006), (H, W)); arr[m_b] = (basal * (0.9 + 0.2 * cells[..., None]))[m_b]
m_h = np.broadcast_to(Y < 0.006, (H, W)); hc = np.broadcast_to(horn * (0.92 + 0.12 * np.sin(Y * 3000)[..., None]), (H, W, 3)); arr[m_h] = hc[m_h]
# gordura: células poligonais amarelas com septos
fat = np.array([0.99, 0.86, 0.5]); sept = np.array([0.95, 0.66, 0.6])
from scipy.spatial import cKDTree
pts = np.column_stack([rg.random(2600) * W, 0.2 * PX + rg.random(2600) * (H - 0.2 * PX)])
tr = cKDTree(pts); gy_, gx_ = np.mgrid[0:H, 0:W]; q = np.column_stack([gx_.ravel(), gy_.ravel()])
dd, ii = tr.query(q, k=2); edge = (dd[:, 1] - dd[:, 0]).reshape(H, W)
fc = fat * (0.92 + 0.12 * fbm(1024, 3, 14, 12)[np.minimum(gy_ * 1024 // H, 1023), np.minimum(gx_ * 1024 // W, 1023)][..., None])
fcol = np.where((edge < 5)[..., None], sept, fc)
arr[fatT] = fcol[fatT]
img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(img)
def P(x, y): return ((x + 1) * PX, y * PX)
# alças capilares nas papilas
for k in range(-31, 32):
    x = k * 0.032 + 0.008
    pts_ = [P(x - 0.0045 + 0.001 * np.sin(t * 6), 0.062 - 0.03 * np.sin(t * np.pi / 2) ** 0.7) for t in np.linspace(0, 1, 8)]
    pts_ += [P(x + 0.0045 + 0.001 * np.sin(t * 5), 0.032 + 0.03 * t ** 1.4) for t in np.linspace(0, 1, 8)]
    d.line(pts_, fill=(186, 34, 50), width=5, joint='curve')
for i in range(1400):
    x0 = -1.05 + rg.random() * 2.1; y0 = 0.07 + rg.random() * 0.14; L_ = 0.04 + rg.random() * 0.1; a0 = rg.normal(0, 0.12)
    pts_ = []
    for t in np.linspace(0, 1, 14):
        pts_.append(P(x0 + L_ * t * np.cos(a0), y0 + L_ * t * np.sin(a0) + 0.004 * np.sin(t * 9 + i)))
    c = int(rg.random() * 30); d.line(pts_, fill=(244 - c, 168 - c, 160 - c), width=int(4 + rg.random() * 5), joint='curve')
# plexo de vasos (cortes de vasos), nervos
for i in range(70):
    x = -1 + rg.random() * 2; y = 0.07 + rg.random() * 0.14 if i < 50 else 0.24 + rg.random() * 0.3; r = (0.006 + rg.random() * 0.01)
    if i % 4 == 3:
        cx, cy = P(x, y); R_ = r * PX; d.ellipse([cx - R_, cy - R_ * 0.7, cx + R_, cy + R_ * 0.7], fill=(250, 226, 150), outline=(220, 180, 100), width=3)
        for j in range(5):
            a = j * 1.25; d.ellipse([cx + R_ * .5 * np.cos(a) - R_ * .25, cy + R_ * .35 * np.sin(a) - R_ * .2, cx + R_ * .5 * np.cos(a) + R_ * .25, cy + R_ * .35 * np.sin(a) + R_ * .2], fill=(236, 200, 120))
    else:
        cx, cy = P(x, y); R_ = r * PX; d.ellipse([cx - R_, cy - R_ * 0.75, cx + R_, cy + R_ * 0.75], fill=(176, 28, 44), outline=(140, 20, 34), width=4)
        d.ellipse([cx - R_ * .55, cy - R_ * .4, cx + R_ * .55, cy + R_ * .4], fill=(120, 14, 26))
# vaso horizontal
d.line([P(-1, 0.21), P(-0.3, 0.2), P(0.3, 0.215), P(1, 0.205)], fill=(180, 30, 46), width=26)
# folículo piloso com glândula sebácea, e glândula sudorípara enovelada
for fx in (-0.62, 0.71):
    d.line([P(fx, 0.0), P(fx - 0.06, 0.3)], fill=(150, 96, 66), width=40); d.line([P(fx, 0.0), P(fx - 0.06, 0.3)], fill=(88, 52, 30), width=12)
    cx, cy = P(fx - 0.06, 0.31); d.ellipse([cx - 34, cy - 30, cx + 34, cy + 30], fill=(150, 90, 60))
    cx, cy = P(fx - 0.01, 0.08); d.ellipse([cx, cy - 50, cx + 110, cy + 40], fill=(240, 214, 160), outline=(210, 170, 120), width=4)
for sx in (-0.3, 0.38):
    cx, cy = P(sx, 0.255)
    for j in range(16):
        a = j * 0.8; d.ellipse([cx + 60 * np.cos(a) - 18, cy + 34 * np.sin(a * 1.3) - 14, cx + 60 * np.cos(a) + 18, cy + 34 * np.sin(a * 1.3) + 14], fill=(205, 120, 170), outline=(160, 80, 130), width=3)
    d.line([P(sx, 0.24), P(sx + 0.02, 0.12), P(sx - 0.01, 0.05), P(sx, 0.0)], fill=(205, 130, 170), width=9)
img = img.filter(ImageFilter.GaussianBlur(1.0))
img.save(os.path.join(D, 'section_c.webp'), quality=90)
# ---------- asas: membrana transparente com nervuras ----------
def wingtex(name, hind):
    W2, H2 = 1024, 512; im = Image.new('RGBA', (W2, H2), (235, 240, 245, 34)); dr = ImageDraw.Draw(im)
    def L(pts, w): dr.line([(x * W2, y * H2) for x, y in pts], fill=(70, 46, 28, 235), width=w, joint='curve')
    if not hind:
        L([(0, .5), (.35, .78), (.62, .86), (.78, .84)], 9); L([(0, .5), (.3, .62), (.55, .7), (.72, .74)], 6)
        L([(0, .5), (.25, .48), (.5, .5), (.68, .56)], 5); L([(0, .5), (.22, .36), (.45, .33), (.6, .38)], 5)
        L([(.55, .7), (.62, .6), (.68, .56)], 4); L([(.45, .33), (.5, .45), (.5, .5)], 4); L([(.6, .38), (.66, .48), (.68, .56)], 4)
        L([(.62, .86), (.72, .78), (.72, .74)], 4); L([(.3, .62), (.25, .48)], 4); L([(.68, .56), (.72, .74)], 4)
    else:
        L([(0, .5), (.4, .7), (.7, .75)], 7); L([(0, .5), (.35, .5), (.55, .52)], 5); L([(.35, .5), (.4, .7)], 4); L([(0, .5), (.3, .35)], 4)
    a = np.array(im).astype(np.float32); n = fbm(512, 4, 21 + hind, 8); n = np.array(Image.fromarray(n).resize((W2, H2))).astype(np.float32)
    a[..., 0] += (n - .5) * 40; a[..., 2] += (.5 - n) * 40
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(D, name + '.webp'), quality=92)
wingtex('wingF_c', 0); wingtex('wingH_c', 1)
print('ok', os.listdir(D))
