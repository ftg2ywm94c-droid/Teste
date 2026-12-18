# Cola o desenho do personagem (PNG, cor exata, chapado) por cima do render da cena, sem passar pelo AgX.
# Para cada pixel (4x4 subamostras = borda suave) lança o raio da câmera, acha o ponto no plano do personagem e lê o PNG.
# Uso: python3 compor.py <render.png>   (lê <render>_desenho.json gravado pelo esquina.py)
import json, sys, numpy as np
from PIL import Image
out = sys.argv[1]; J = json.load(open(out[:-4] + "_desenho.json"))
W, H = J["res"]; C = np.array(J["cam"]); Pm = np.array(J["plano"]); inv = np.linalg.inv(Pm)
spr = np.asarray(Image.open(J["sprite"]).convert("RGBA")).astype(np.float32) / 255.0; SH, SW = spr.shape[:2]
base = np.asarray(Image.open(out).convert("RGB")).astype(np.float32) / 255.0
tv = np.tan(J["angulo"] / 2); N = 4
acc = np.zeros((H, W, 4), np.float32)
ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
O = inv @ np.append(C[:3, 3], 1.0)
for i in range(N):
    for j in range(N):
        px = xs + (j + 0.5) / N; py = ys + (i + 0.5) / N
        dc = np.stack([(px / W * 2 - 1) * tv * W / H, (1 - py / H * 2) * tv, -np.ones_like(px)], -1)
        dw = dc @ C[:3, :3].T; dl = dw @ inv[:3, :3].T
        t = -O[1] / dl[..., 1]; P = O[:3] + t[..., None] * dl
        u = P[..., 0] / J["w"] + 0.5; v = P[..., 2] / J["h"] + 0.5
        ok = (t > 0) & (u >= 0) & (u < 1) & (v >= 0) & (v < 1)
        sx = np.clip((u * SW).astype(int), 0, SW - 1); sy = np.clip(((1 - v) * SH).astype(int), 0, SH - 1)
        s = spr[sy, sx] * ok[..., None]
        acc[..., :3] += s[..., :3] * s[..., 3:]; acc[..., 3] += s[..., 3]
acc /= N * N
res = acc[..., :3] + base * (1 - acc[..., 3:])
Image.fromarray((np.clip(res, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out)
print("compor ok", out)
