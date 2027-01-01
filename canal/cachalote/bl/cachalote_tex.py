# Pinta as texturas da pele do cachalote (mapa UV do corpo: u = ao longo do corpo, rabo→focinho; v = volta da seção).
# Gera tex/cachalote_cor.png, tex/cachalote_altura.png, tex/cachalote_rugosidade.png (16 bits na altura).
# Desenho (referência: fotos de cachalote adulto):
#   - rugas de "ameixa seca": rede irregular de sulcos, mais alongados ao longo do corpo, fortes atrás da cabeça e nos
#     flancos, fracas na frente da cabeça (lisa e esticada);
#   - cor cinza-escura amarronzada com manchas grandes; barriga e região da boca mais claras (lábio branco);
#   - cicatrizes de lula na cabeça: grupos de riscos finos paralelos (bicos/garras) e anéis de ventosa; algumas
#     cicatrizes mais velhas desbotadas pelo corpo;
#   - rugosidade: mais lisa e molhada na cabeça, mais áspera nos sulcos.
# Uso (dentro do Blender, numpy disponível):  exec(open('cachalote_tex.py').read()); pinta_texturas(dir)
import numpy as np, math, os

def _upsample(g, H, W):
    """bilinear de uma grade pequena para HxW (periódica em v = eixo 0)."""
    gh, gw = g.shape
    yy = np.linspace(0, gh, H, endpoint=False); xx = np.linspace(0, gw - 1, W)
    y0 = np.floor(yy).astype(int); fy = (yy - y0)[:, None]; y1 = (y0 + 1) % gh
    x0 = np.floor(xx).astype(int); x1 = np.minimum(x0 + 1, gw - 1); fx = (xx - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0]; b = g[y0][:, x1]; c = g[y1][:, x0]; d = g[y1][:, x1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy

def _fbm(rng, H, W, cells_v, cells_u, oct=5, gain=0.5):
    out = np.zeros((H, W), np.float32); amp = 1.0; tot = 0.0
    for o in range(oct):
        cv, cu = int(cells_v * 2 ** o), int(cells_u * 2 ** o)
        out += amp * _upsample(rng.random((cv, cu + 1)).astype(np.float32), H, W); tot += amp; amp *= gain
    return out / tot

def _sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def pinta_texturas(outdir, L_body=16.0, C_body=7.2, W=4096, H=1024, seed=7, x_of_u=None, alveolos=()):
    """L_body: comprimento (m) coberto por u; C_body: perímetro médio (m) coberto por v. x_of_u(u) -> x local (m)."""
    os.makedirs(outdir, exist_ok=True); rng = np.random.default_rng(seed)
    u = np.linspace(0, 1, W)[None, :].repeat(H, 0); v = np.linspace(0, 1, H, endpoint=False)[:, None].repeat(W, 1)
    X = x_of_u(u) if x_of_u else u * L_body - 10.8           # x local do corpo (m)
    # ---------------- rugas: rede irregular (ridged + domain warp), alongada ao longo do corpo
    cu = L_body / 0.55; cv = C_body / 0.30                     # células ~55 cm x 30 cm na escala base
    wu = _fbm(rng, H, W, cv / 2, cu / 2, 4) - 0.5; wv = _fbm(rng, H, W, cv / 2, cu / 2, 4) - 0.5
    def ridged(cells_v, cells_u, oct):
        n = np.zeros((H, W), np.float32); amp = 1.0; tot = 0
        for o in range(oct):
            g = rng.random((int(cells_v * 2 ** o), int(cells_u * 2 ** o) + 1)).astype(np.float32)
            f = _upsample(g, H, W)
            n += amp * (1 - np.abs(2 * f - 1)) ** 2; tot += amp; amp *= 0.55
        return n / tot
    # sulcos: campo distorcido -> linhas onde o valor cruza 0.5 (rede de "ameixa seca")
    base = _fbm(rng, H, W, cv * 1.0, cu * 1.6, 5)
    warp = np.roll(base, 0, 0)
    f = np.sin((base * 14.0 + wu * 3.0 + wv * 1.5) * math.pi)          # faixas onduladas e quebradas
    sulco = 1 - np.abs(f) ** 0.35                                       # sulco estreito, crista larga
    fino = ridged(cv * 3.0, cu * 4.0, 3)
    peso = _sstep(2.6, 0.6, X) * 0.85 + 0.15                            # forte no corpo, fraca na frente da cabeça
    peso *= 1 - 0.6 * _sstep(-8.0, -10.5, X)                            # mais lisa no pedúnculo
    alt = 0.5 + 0.5 * (-(sulco * 0.75 + fino * 0.25) * peso) + 0.25 * peso
    # caroços grandes (forma não perfeita)
    alt += (_fbm(rng, H, W, 6, 20, 3) - 0.5) * 0.25
    # ---------------- cicatrizes: riscos paralelos e anéis na cabeça
    scar = np.zeros((H, W), np.float32)
    def risco(u0, v0, ang, comp, n_par=4, esp_m=0.012, gap_m=0.035):
        du = math.cos(ang) * comp / L_body; dv = math.sin(ang) * comp / C_body
        nu, nv = -math.sin(ang) * gap_m / L_body, math.cos(ang) * gap_m / C_body
        for k in range(n_par):
            ou, ov = u0 + nu * k, v0 + nv * k
            steps = int(max(abs(du) * W, abs(dv) * H) * 1.5) + 2
            t = np.linspace(0, 1, steps)
            pu = ((ou + du * t) * (W - 1)).astype(int); pv = (((ov + dv * t) % 1) * H).astype(int) % H
            ok = (pu >= 0) & (pu < W); pu, pv = pu[ok], pv[ok]
            fade = np.sin(t[ok] * math.pi) ** 0.5 * (0.6 + 0.4 * rng.random())
            r = max(1, int(esp_m / C_body * H))
            for dy in range(-r, r + 1):
                np.maximum.at(scar, ((pv + dy) % H, pu), fade * (1 - abs(dy) / (r + 1)))
    def anel(u0, v0, rad_m, esp_m=0.006):
        cu_, cv_ = int(u0 * W), int(v0 * H); ru = rad_m / L_body * W; rv = rad_m / C_body * H
        y0, y1 = cv_ - int(rv) - 3, cv_ + int(rv) + 4; x0, x1 = max(0, cu_ - int(ru) - 3), min(W, cu_ + int(ru) + 4)
        yy = np.arange(y0, y1)[:, None]; xx = np.arange(x0, x1)[None, :]
        th_ = np.arctan2((yy - cv_) / rv, (xx - cu_) / ru); f1, f2, f3 = rng.uniform(0, 2 * math.pi, 3)
        rr_ = 1 + 0.14 * np.sin(3 * th_ + f1) + 0.07 * np.sin(5 * th_ + f2)          # contorno torto, não círculo perfeito
        d = np.sqrt(((xx - cu_) / ru) ** 2 + ((yy - cv_) / rv) ** 2) / rr_
        arco = np.clip(0.4 + 1.4 * np.sin(th_ + f3), 0, 1)                            # anel incompleto (falha num lado)
        ring = np.clip(1 - np.abs(d - 1) * rad_m / esp_m, 0, 1) * arco * (0.5 + 0.5 * rng.random())
        scar[yy % H, xx] = np.maximum(scar[yy % H, xx], ring)
    u_head0 = (0.3 + 10.8) / L_body
    for _ in range(45):                                             # cabeça: muitos grupos de riscos
        risco(rng.uniform(u_head0, 0.995), rng.random(), rng.uniform(-math.pi, math.pi), rng.uniform(0.25, 1.2),
              n_par=int(rng.integers(2, 6)), esp_m=rng.uniform(0.006, 0.014), gap_m=rng.uniform(0.02, 0.05))
    for _ in range(80):                                            # anéis de ventosa
        anel(rng.uniform(u_head0, 0.99), rng.random(), rng.uniform(0.012, 0.035))
    for _ in range(25):                                             # cicatrizes velhas pelo corpo
        risco(rng.uniform(0.2, u_head0), rng.random(), rng.uniform(-math.pi, math.pi), rng.uniform(0.3, 1.0), n_par=2, esp_m=0.01)
    scar = np.clip(scar, 0, 1)
    alt -= scar * 0.10                                              # cicatriz levemente afundada
    alt = np.clip(alt, 0, 1)
    # ---------------- cor
    mot = _fbm(rng, H, W, 5, 18, 5); mot2 = _fbm(rng, H, W, 20, 70, 4)
    c_esc = np.array([0.050, 0.045, 0.043]); c_cla = np.array([0.085, 0.077, 0.070]); c_marrom = np.array([0.095, 0.072, 0.055])
    t = _sstep(0.30, 0.75, mot)[..., None]
    col = c_esc * (1 - t) + c_cla * t
    tb = _sstep(0.45, 0.75, mot2)[..., None] * 0.2; col = col * (1 - tb) + c_marrom * tb
    # barriga (v perto de 0,75 = embaixo) mais clara; boca: lábio branco na faixa de baixo da cabeça
    ang = v * 2 * math.pi; baixo = np.clip(-np.sin(ang), 0, 1)
    tbar = (_sstep(0.55, 0.95, baixo) * _sstep(-7.5, -3.0, X) * (1 - _sstep(0.0, 1.0, X)) * 0.6)[..., None]
    col = col * (1 - tbar) + np.array([0.22, 0.21, 0.20]) * tbar
    tboca = (_sstep(0.94, 0.995, baixo) * _sstep(0.0, 0.8, X) * (1 - _sstep(4.5, 4.9, X)))[..., None]
    col = col * (1 - tboca) + np.array([0.55, 0.53, 0.50]) * tboca
    # sujeira/escurecido dentro dos sulcos, cicatrizes claras
    sul = ((1 - alt) * peso)[..., None]; col *= (1 - 0.18 * np.clip(sul * 1.6 - 0.3, 0, 1))
    col = col * (1 - scar[..., None] * 0.5) + np.array([0.21, 0.20, 0.19]) * scar[..., None] * 0.5
    col *= (0.9 + 0.2 * mot2[..., None])
    rough = np.clip(0.35 + 0.30 * (1 - alt) * peso + 0.10 * mot2 - 0.10 * _sstep(1.0, 4.0, X) + 0.1 * scar, 0.2, 0.85)
    # alvéolos: covas ovais no céu da boca onde os dentes de baixo encaixam (alveolos = [(u, v, raio_m)])
    alv = np.zeros((H, W), np.float32)
    for (ua, va, ra) in alveolos:
        cu_, cv_ = ua * W, va * H; ru = ra * 1.3 / L_body * W; rv = ra / C_body * H
        y0, y1 = int(cv_ - rv) - 3, int(cv_ + rv) + 4; x0, x1 = max(0, int(cu_ - ru) - 3), min(W, int(cu_ + ru) + 4)
        yy = np.arange(y0, y1)[:, None]; xx = np.arange(x0, x1)[None, :]
        d = np.sqrt(((xx - cu_) / ru) ** 2 + ((yy - cv_) / rv) ** 2)
        alv[yy % H, xx] = np.maximum(alv[yy % H, xx], _sstep(1.0, 0.55, d))
    out = dict(cor=np.clip(col, 0, 1).astype(np.float32), alt=alt.astype(np.float32), rug=rough.astype(np.float32), alv=alv)
    # recorte do meio do corpo (sem cicatrizes da cabeça) para mandíbula, nadadeiras e pálpebra: ~2,2 x 2,2 m, 1024 px
    u0, u1 = int(0.30 * W), int(0.4375 * W); v0, v1 = int(0.30 * H), int(0.60 * H)
    def _rs(a2):
        a2 = a2[v0:v1, u0:u1]; hh, ww = a2.shape[:2]
        yi = np.linspace(0, hh - 1, 1024); xi = np.linspace(0, ww - 1, 1024)
        y0_ = np.floor(yi).astype(int); y1_ = np.minimum(y0_ + 1, hh - 1); fy = (yi - y0_)[:, None]
        x0_ = np.floor(xi).astype(int); x1_ = np.minimum(x0_ + 1, ww - 1); fx = (xi - x0_)[None, :]
        if a2.ndim == 3: fy, fx = fy[..., None], fx[..., None]
        return ((a2[y0_][:, x0_] * (1 - fx) + a2[y0_][:, x1_] * fx) * (1 - fy) + (a2[y1_][:, x0_] * (1 - fx) + a2[y1_][:, x1_] * fx) * fy).astype(np.float32)
    for k in ('cor', 'alt', 'rug'): out[k + '_tile'] = _rs(out[k])
    return out

def salva_blender(maps, outdir):
    import bpy
    paths = {}
    for k, arr in maps.items():
        H, W = arr.shape[:2]
        name = 'cachalote_' + k; im = bpy.data.images.get(name)
        if im: bpy.data.images.remove(im)
        im = bpy.data.images.new(name, W, H, alpha=False)
        if arr.ndim == 2: rgba = np.dstack([arr, arr, arr, np.ones_like(arr)])
        else: rgba = np.dstack([arr, np.ones(arr.shape[:2], np.float32)])
        if k.startswith('cor'): rgba[..., :3] = np.where(rgba[..., :3] <= 0.0031308, rgba[..., :3] * 12.92, 1.055 * rgba[..., :3] ** (1 / 2.4) - 0.055)   # sRGB
        im.pixels.foreach_set(rgba.astype(np.float32).ravel())
        p = os.path.join(outdir, name + '.png')
        im.filepath_raw = p; im.file_format = 'PNG'; im.save(); paths[k] = p
    return paths
