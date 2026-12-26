"""Teste de câmera da cena Tunel (porta fiel de camAt em src/Tunel.tsx).
Imprime a câmera por beat (posição, distância, fov, escala) e o teste de velocidade:
velocidade mínima entre picos ÷ menor pico (10-85 %); janela de 1 s mais lenta."""
import math, re, json, sys
src = open('src/Tunel.tsx').read()
def bez(x1, y1, x2, y2):
    cx = 3*x1; bx = 3*(x2-x1)-cx; ax = 1-cx-bx; cy = 3*y1; by = 3*(y2-y1)-cy; ay = 1-cy-by
    X = lambda t: ((ax*t+bx)*t+cx)*t; Y = lambda t: ((ay*t+by)*t+cy)*t; dX = lambda t: (3*ax*t+2*bx)*t+cx
    def f(x):
        if x <= 0: return 0.0
        if x >= 1: return 1.0
        t = x
        for _ in range(8):
            d = X(t)-x
            if abs(d) < 1e-6: break
            t -= d/(dX(t) or 1e-6)
        return Y(min(1, max(0, t)))
    return f
C = {'pico': bez(.825, 0, .15, 1), 'picoSuave': bez(.695, 0, .29, 1), 'freioLongo': bez(.35, 0, 0, 1)}
def eio(x): return 0 if x <= 0 else 1 if x >= 1 else (4*x**3 if x < .5 else 1-(-2*x+2)**3/2)
def e01(t, a, b, f=eio): return f(min(1, max(0, (t-a)/(b-a))))
num = lambda s: [float(v) for v in re.findall(r'-?\d+\.?\d*', s)]
p0 = num(re.search(r'p0: \[([^\]]+)\]', src).group(1)); a0 = num(re.search(r'a0: \[([^\]]+)\]', src).group(1))
fov0 = float(re.search(r'fov0: ([\d.]+)', src).group(1))
movs = []
for m in re.finditer(r"\{nome: '([^']+)', t0: ([\d.]+), t1: ([\d.]+), curva: '(\w+)', (dp: 'push', pct: ([\d.]+)|p: \[([^\]]+)\], a: \[([^\]]+)\], fov: ([\d.]+))\}", src):
    d = dict(nome=m.group(1), t0=float(m.group(2)), t1=float(m.group(3)), curva=m.group(4))
    if m.group(6): d.update(push=float(m.group(6)))
    else: d.update(p=num(m.group(7)), a=num(m.group(8)), fov=float(m.group(9)))
    movs.append(d)
der = [dict(t0=float(a), t1=float(b), v=num(v)) for a, b, v in re.findall(r"\{t0: ([\d.]+), t1: ([\d.]+), v: \[([^\]]+)\]\}", src)]
def cam(t):
    p, a, fov = p0[:], a0[:], fov0; pp, pa, pf = p0, a0, fov0; pushes = []
    for m in movs:
        w = e01(t, m['t0'], m['t1'], C[m['curva']])
        if 'push' in m: pushes.append((m, w)); continue
        p = [v+(m['p'][i]-pp[i])*w for i, v in enumerate(p)]; a = [v+(m['a'][i]-pa[i])*w for i, v in enumerate(a)]
        fov += (m['fov']-pf)*w; pp, pa, pf = m['p'], m['a'], m['fov']
    for d in der:
        dt = min(max(t-d['t0'], 0), d['t1']-d['t0'])
        p = [v+d['v'][i]*dt for i, v in enumerate(p)]; a = [v+d['v'][i]*dt for i, v in enumerate(a)]
    for m, w in pushes:
        hold = 1-e01(t, 2.6, 3.4) if m['t1'] < 5 else 1-e01(t, 11.0, 12.2)
        dr = [a[i]-p[i] for i in range(3)]
        p = [v+dr[i]*m['push']*w*hold for i, v in enumerate(p)]
    return p, a, fov
fps = 30; N = 450
P = [cam(i/fps) for i in range(N+1)]
dist = lambda c: math.dist(c[0], c[1])
# escala de enquadramento = (dist0/fov0) / (dist/fov)  (tamanho aparente do sujeito no alvo)
def esc(c): return (dist(P[0])*math.tan(math.radians(P[0][2]/2)))/(dist(c)*math.tan(math.radians(c[2]/2)))
# velocidade "de quadro": deslocamento da câmera + do alvo + mudança de escala (m/s equivalentes)
v = []
for i in range(N):
    a, b = P[i], P[i+1]
    v.append((math.dist(a[0], b[0]) + 0.5*math.dist(a[1], b[1]) + dist(a)*abs(esc(b)-esc(a)))*fps)
print('Beats (t, posição, alvo, distância, fov, escala):')
for t in [0, 0.5, 2.6, 3, 5, 7.55, 8.7, 9.1, 11.55, 12.9, 15]:
    c = cam(t); print(f'  {t:5.2f}s  p={[round(x,2) for x in c[0]]}  alvo={[round(x,2) for x in c[1]]}  d={dist(c):.2f} m  fov={c[2]:.1f}  escala={esc(c):.3f}')
print('Movimentos:')
for m in movs: print(f"  {m['nome']}: {m['t0']:.2f}→{m['t1']:.2f} s ({m['t1']-m['t0']:.2f} s), curva {m['curva']}" + (f", push {m['push']*100:.0f}% da distância" if 'push' in m else ''))
print('Deriva:', [(d['t0'], d['t1'], d['v']) for d in der])
w1 = min(sum(v[i:i+30])/30 for i in range(N-30))
lo, hi = int(.1*N), int(.85*N)
peaks = [i for i in range(lo+1, hi-1) if v[i] >= v[i-1] and v[i] >= v[i+1] and v[i] > 0.4*max(v)]
ratio = None
if len(peaks) >= 2:
    mins = [min(v[peaks[k]:peaks[k+1]+1]) for k in range(len(peaks)-1)]
    ratio = min(mins)/min(v[p] for p in peaks)
print(f'Velocidade mínima de quadro: {min(v):.3f} m/s (t={v.index(min(v))/fps:.2f} s); janela de 1 s mais lenta: {w1:.3f} m/s')
print(f'Picos 10-85 %: {len(peaks)}; razão vale/pico: {ratio if ratio is None else round(ratio,3)} ({"PASS" if ratio is None or ratio >= 0.10 else "REPROVA"})')
print(f'Escala final: {esc(P[-1]):.3f}')
