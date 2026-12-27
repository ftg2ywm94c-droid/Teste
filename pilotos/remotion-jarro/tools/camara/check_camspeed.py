"""Teste de velocidade da câmera do vídeo da câmara: mesma métrica de tools/check_camspeed.py (velocidade no quadro =
rotação/fov + translação/altura do quadro no alvo + zoom; suavizada; entre picos vizinhos mínimo ÷ menor pico tem que ficar
entre 10 % e 85 %). Lê a câmera de src/camara/roteiro.mjs via node. Uso: python3 tools/camara/check_camspeed.py"""
import json, subprocess, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks
js = "import('./src/camara/roteiro.mjs').then(R=>{const o=[];for(let f=0;f<Math.round(R.DURACAO*30);f++){const c=R.cam(f/30);o.push([...c.p,...c.a,c.fov])}console.log(JSON.stringify(o))})"
A = np.array(json.loads(subprocess.check_output(['node', '-e', js])))
FPS = 30; T = np.arange(len(A)) / FPS
E, TG, F = A[:, :3], A[:, 3:6], A[:, 6]
D = TG - E; dist = np.linalg.norm(D, axis=1); D = D / dist[:, None]
ang = np.arccos(np.clip(np.sum(D[1:] * D[:-1], 1), -1, 1))
v = (ang / np.radians(F[1:]) + np.linalg.norm(np.diff(E, axis=0), axis=1) / (dist[1:] * 2 * np.tan(np.radians(F[1:]) / 2)) + np.abs(np.diff(np.log(np.tan(np.radians(F) / 2))))) * FPS
v = np.concatenate([[v[0]], v]); vs = gaussian_filter1d(v, 3.0)
peaks, _ = find_peaks(vs, prominence=0.06 * vs.max(), distance=int(0.45 * FPS))
pares = []
for a, b in zip(peaks[:-1], peaks[1:]):
    j = a + int(np.argmin(vs[a:b + 1])); r = vs[j] / min(vs[a], vs[b])
    pares.append(dict(pico_a=round(T[a], 2), vale=round(T[j], 2), pico_b=round(T[b], 2), razao_pct=round(100 * r, 1), ok=bool(0.10 <= r <= 0.85)))
lentas = [round(T[i], 2) for i in range(0, len(vs) - FPS, 5) if vs[i:i + FPS].max() < 0.1 * np.median(vs[peaks])]
falhas = [p for p in pares if not p['ok']]
res = dict(lentas=lentas, picos=len(peaks), pares=len(pares), reprovados=len(falhas), menor_razao_pct=min(p['razao_pct'] for p in pares), maior_razao_pct=max(p['razao_pct'] for p in pares), janelas_1s_quase_paradas=len(lentas), falhas=falhas, pares_lista=pares)
json.dump(res, open('out/camara/camspeed.json', 'w'), indent=1)
print({k: v for k, v in res.items() if k != 'pares_lista'})
sys.exit(1 if falhas or lentas else 0)
