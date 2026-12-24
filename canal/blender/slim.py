import json, struct, sys, io
from PIL import Image
src, dst, big = sys.argv[1], sys.argv[2], int(sys.argv[3])
b = open(src, 'rb').read()
L = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + L]); o = 20 + L
BL = struct.unpack('<I', b[o:o + 4])[0]; bin_ = b[o + 8:o + 8 + BL]
views = [bin_[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']] for v in j['bufferViews']]
for im in j['images']:
    data = views[im['bufferView']]; I = Image.open(io.BytesIO(data)); I.load()
    lim = big if 'diffuse' in im['name'] and ('skinned' in im['name'] or 'male' in im['name'] and 'suit' not in im['name']) else 1024
    if 'normal' in im['name']: lim = 512
    if max(I.size) > lim: I = I.resize((lim, lim * I.size[1] // I.size[0]), Image.LANCZOS)
    mode = sys.argv[4] if len(sys.argv) > 4 else ''
    if 'suit' in im['name'] and 'diffuse' in im['name'] and mode:
        import numpy as np, colorsys
        a = np.asarray(I.convert('RGB')).astype(np.float32) / 255; mx = a.max(2); mn = a.min(2); sat = (mx - mn) / np.maximum(mx, 1e-4)
        if mode == 'tweed':
            m = (mx < 0.42) & (sat < 0.22); rng = np.random.default_rng(3); nz = rng.normal(0, 0.035, mx.shape)
            g = np.clip(mx * 1.35 + 0.2 + nz, 0, 1)[..., None] * np.array([0.98, 0.99, 1.02]); a = np.where(m[..., None], g, a)
        if mode == 'darkjeans':
            m = (a[..., 2] > a[..., 0] + 0.06) & (sat > 0.18); l = a.mean(2, keepdims=True); a = np.where(m[..., None], l * 0.38 * np.array([1.0, 1.02, 1.08]), a)
            m2 = (a[..., 0] > a[..., 1] + 0.12); l = a.mean(2, keepdims=True); a = np.where(m2[..., None], l * 0.5, a)
        if mode == 'orange':
            m = (a[..., 2] > a[..., 0] + 0.06) & (sat > 0.15); l = a.mean(2, keepdims=True); a = np.where(m[..., None], np.clip(l * 1.55 * np.array([1.0, 0.42, 0.12]) + 0.02, 0, 1), a)
        if mode == 'police':   # farda azul-marinho: toda a roupa vira azul escuro, mantendo dobras e costuras
            l = a.mean(2, keepdims=True); a = np.clip(l * 0.85 * np.array([0.36, 0.45, 0.78]) + 0.01, 0, 1)
        if mode == 'black':    # roupa preta/grafite
            l = a.mean(2, keepdims=True); a = np.clip(l * 0.42 * np.array([1.0, 1.0, 1.04]) + 0.012, 0, 1)
        I = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    if im['name'].endswith('_eye'):
        import numpy as np
        rgba = np.asarray(I.convert('RGBA')).astype(np.float32) / 255; a = rgba[..., :3]; mx = a.max(2); mn = a.min(2); sat = (mx - mn) / np.maximum(mx, 1e-4)
        tint = np.array([0.45, 0.56, 0.66]) if mode == 'darkjeans' else np.array([0.66, 0.47, 0.32])
        l = a.mean(2, keepdims=True); k = np.clip((sat - 0.25) / 0.2, 0, 1)[..., None]
        rgba[..., :3] = a * (1 - k) + np.clip(l * tint * 1.7, 0, 1) * k
        I = Image.fromarray((np.clip(rgba, 0, 1) * 255).astype(np.uint8), 'RGBA')
    out = io.BytesIO(); alpha = I.mode in ('RGBA', 'LA') and I.getextrema()[-1][0] < 250
    (I.convert('RGBA') if alpha else I.convert('RGB')).save(out, 'WEBP', quality=86, method=5)
    views[im['bufferView']] = out.getvalue(); im['mimeType'] = 'image/webp'
    print(im['name'], I.size, alpha, len(out.getvalue()))
nb = bytearray()
for i, v in enumerate(j['bufferViews']):
    while len(nb) % 4: nb.append(0)
    v['byteOffset'] = len(nb); v['byteLength'] = len(views[i]); nb += views[i]
while len(nb) % 4: nb.append(0)
j['buffers'][0]['byteLength'] = len(nb)
js = json.dumps(j, separators=(',', ':')).encode()
while len(js) % 4: js += b' '
out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(nb)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(nb), 0x004E4942) + nb
open(dst, 'wb').write(out); print('SIZE', dst, len(out))
