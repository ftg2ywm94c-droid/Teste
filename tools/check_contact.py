"""Teste de FÍSICA DE CONTATO (do Claude, complementa os checks da engine). Regra permanente do Bruno, 19/12/2026.

Uso (da raiz do motor):
  PYTHONPATH=$PWD .venv/bin/python /home/user/Teste/tools/check_contact.py <história> [--step 3] [--at t1 t2 ...]

Proxies de colisão
  personagem: esferas montadas a partir do próprio pose() da engine: tronco (perfil do corpo, 84 % do raio, como a
    profundidade do feijão), cabeça (r 0,45), braços e pernas (caminho curvo do membro, raio real), mãos (r 0,083),
    pés (bastão tornozelo→ponta). Nada é chutado: tudo vem das mesmas chamadas que desenham o boneco.
  objetos e cenário: as malhas reais (mundo fixo + tudo que é animado no quadro), sem o contorno de tinta (k 3),
    com distância assinada: o lado de dentro é o oposto da normal da superfície mais próxima.
Mede, por quadro:
  1. corpo × objeto/cenário: profundidade de penetração de cada esfera. FALHA se > 0,035 (tolerância de contato).
     Um membro inteiro "dentro" de um sólido (perna dentro da lataria, mão dentro da mesa) é sempre FALHA.
  2. corpo × corpo (pessoas diferentes): esfera × esfera. FALHA se > 0,02.
  3. pés apoiados (contatos da engine): enterrado (> 0,12 de superfície acima do calcanhar) ou flutuando (> 0,15 do chão).
  4. locomoção: corpo em pé andando > 0,35 m/s sem nenhum pé plantado (desliza sem passo) ou pés trocando de apoio com o
     quadril parado (marcha no lugar).
  5. câmera: < 0,10 de qualquer superfície (fixa ou animada, personagens inclusos) ou "fechada" (6 raios < 12).
Uma história pode declarar em scene.py:  CONTACT_IGNORE_K = {...}  (materiais sem corpo: partículas, luz, vidro de
efeito) — cada material ignorado aparece no relatório.
E também  CONTACT_COVER = {("id do corpo", k): ("perna", ...)}  — cobertura (cobertor sobre as pernas na cama): só essas
partes daquele corpo podem ficar sob aquele material; mãos e o resto continuam testados. Também vai para o relatório.
Escreve <história>/out/contato.json e sai com código 1 se algo falhar.
"""

import json
import runpy
import sys
from pathlib import Path

import numpy as np

import engine.animation
import engine.characters
from engine.camera import project
from engine.core import Mesh

args = sys.argv[1:]
story = Path(args[0])
step = int(args[args.index("--step") + 1]) if "--step" in args else 3
at = [float(x) for x in args[args.index("--at") + 1:]] if "--at" in args else None

TOL_WORLD, TOL_BODY = 0.035, 0.02
bodies = []  # por quadro: dict(id, v0, v1, spheres[(c, r, part)], hip, soles)
_orig_pose = engine.characters.pose


def _rec_pose(m, t, spec, o, *a, **k):
    rec = {"id": k.get("id") or spec.name, "legs": [], "torso": None, "v0": m.count}
    had = {a: m.__dict__[a] for a in ("leg", "shape") if a in m.__dict__}  # wrappers da própria cena (ex.: perna curta)
    leg0, shape0 = m.leg, m.shape
    s0 = len(m.soles)

    def leg(a_, j, b, side, r=0.029):
        rec["legs"].append((np.asarray(a_, float), np.asarray(j, float), np.asarray(b, float), r))
        return leg0(a_, j, b, side, r)

    def shape(p, r, h, kk, c=0, R=np.eye(3), n=37, depth=1):
        if rec["torso"] is None:
            rec["torso"] = (np.asarray(p, float), np.asarray(r, float), np.asarray(h, float), np.asarray(R, float), depth)
        return shape0(p, r, h, kk, c, R, n, depth)

    m.leg, m.shape = leg, shape
    try:
        out = _orig_pose(m, t, spec, o, *a, **k)
    finally:
        for a_ in ("leg", "shape"):
            if a_ in had:
                setattr(m, a_, had[a_])
            else:
                delattr(m, a_)
    rec["v1"] = m.count
    head = np.asarray(out[0], float)
    sph = [(head, 0.45, "cabeça")]
    hip, rr, hh, R, depth = rec["torso"]
    top = float(hh.max())
    for hi in np.linspace(0.04, top - 0.04, 24):  # esfera nunca passa do fundo nem do topo do perfil
        ri = float(np.interp(hi, hh, rr)) * min(depth, 0.84) * 0.98
        ri = min(ri, hi, top - hi + 0.05)
        if ri > 0.02:
            sph.append((hip + R @ np.array([0, hi, 0.0]), ri, "tronco"))
    for n_, (a_, j, b, r) in enumerate(rec["legs"]):
        part = ("perna" if n_ % 2 == 0 else "braço")
        bend = j - (a_ + b) * 0.5
        for s in np.linspace(0, 1, 11):
            p = a_ + s * (b - a_) + 4 * s * (1 - s) * bend
            sph.append((p, r, part))
        if part == "braço":
            sph.append((b, 0.083, "mão"))
    soles = m.soles[s0:]
    for foot, toe in soles:
        foot, toe = np.asarray(foot, float), np.asarray(toe, float)
        for s in np.linspace(0, 1, 5):
            sph.append((foot + s * (toe - foot) + np.array([0, 0.041, 0]), 0.041, "pé"))
    rec["spheres"] = sph
    rec["hip"] = hip
    rec["feet_y"] = min(float(f[1]) for f, _ in soles) if soles else hip[1] - 1.36
    bodies.append(rec)
    return out


engine.characters.pose = _rec_pose
engine.animation.pose = _rec_pose
g = runpy.run_path(str(story / "scene.py"))
scene = g["scene"]
if isinstance(scene, dict):
    scene = next(iter(scene.values()))
IGNORE = set(g.get("CONTACT_IGNORE_K", set())) | {3}
COVER = {k: set(v) for k, v in g.get("CONTACT_COVER", {}).items()}


def pack(m):
    p = m.pack()
    if p is None:
        return np.zeros((0, 3, 3)), np.zeros((0, 3)), np.zeros(0), np.zeros(0, int)
    v, i = p
    i = np.asarray(i).reshape(-1, 3)
    T = np.asarray(v[:, :3], float)[i]
    N = np.asarray(v[:, 3:6], float)[i].mean(1)
    K = np.asarray(v[i[:, 0], 9]).round().astype(int)
    return T, N, K, i[:, 0]


static = Mesh()
static.eye = np.zeros(3)
scene.world(static)
S, SN, SK, _ = pack(static)
keep = ~np.isin(SK, list(IGNORE))
S, SN, SK = S[keep], SN[keep], SK[keep]


def closest(p, T):
    """Ponto mais próximo de p em cada triângulo (Ericson, vetorizado)."""
    a, b, c = T[:, 0], T[:, 1], T[:, 2]
    ab, ac, ap = b - a, c - a, p - a
    d1, d2 = (ab * ap).sum(1), (ac * ap).sum(1)
    bp = p - b
    d3, d4 = (ab * bp).sum(1), (ac * bp).sum(1)
    cp = p - c
    d5, d6 = (ab * cp).sum(1), (ac * cp).sum(1)
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
    den = np.where(np.abs(va + vb + vc) < 1e-12, 1e-12, va + vb + vc)
    q = a + ab * (vb / den)[:, None] + ac * (vc / den)[:, None]
    eps = 1e-12
    q = np.where(((d1 <= 0) & (d2 <= 0))[:, None], a, q)
    q = np.where(((d3 >= 0) & (d4 <= d3))[:, None], b, q)
    q = np.where(((d6 >= 0) & (d5 <= d6))[:, None], c, q)
    m_ab = (vc <= 0) & (d1 >= 0) & (d3 <= 0)
    q = np.where(m_ab[:, None], a + ab * (d1 / (d1 - d3 + eps))[:, None], q)
    m_ac = (vb <= 0) & (d2 >= 0) & (d6 <= 0)
    q = np.where(m_ac[:, None], a + ac * (d2 / (d2 - d6 + eps))[:, None], q)
    m_bc = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0)
    q = np.where(m_bc[:, None], b + (c - b) * ((d4 - d3) / ((d4 - d3) + (d5 - d6) + eps))[:, None], q)
    return q


def signed(p, T, N, K):
    """Distância assinada de p até a malha (negativa = dentro) e o material da superfície mais próxima."""
    if len(T) == 0:
        return np.inf, None
    q = closest(p, T)
    d = np.sqrt(((q - p) ** 2).sum(1))
    j = int(d.argmin())
    # várias faces empatadas (aresta/quina): usa a média das normais das faces a menos de 1 mm
    tie = d <= d[j] + 1e-3
    n = N[tie].sum(0)
    s = float(np.dot(p - q[j], n))
    return (d[j] if s >= 0 else -d[j]), int(K[j])


RAYS = [np.array(x) / np.linalg.norm(x) for x in ((0.31, 1.0, 0.17), (-0.52, 0.8, -0.29), (0.41, 0.7, -0.61))]


def crossings(p, d, T):
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    h = np.cross(d, e2)
    a = (e1 * h).sum(1)
    ok = np.abs(a) > 1e-12
    f = np.where(ok, 1 / np.where(ok, a, 1), 0)
    s = p - T[:, 0]
    u = f * (s * h).sum(1)
    q = np.cross(s, e1)
    v = f * (q * d).sum(1)
    t = f * (e2 * q).sum(1)
    hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-6)
    return np.unique(np.round(t[hit], 5)).size  # mesma distância = aresta compartilhada, conta uma vez


def inside(p, T, N, K):
    """Confirma 'dentro' por paridade de raios (todos com componente para cima, para o chão aberto também valer):
    sólido fechado = número ímpar de cruzamentos na maioria dos raios."""
    T3, _, _ = crop(T, N, K, p - 3.5, p + 3.5)
    return sum(crossings(p, d, T3) % 2 for d in RAYS) >= 2


def ray_hit(p, d, T, maxd):
    if len(T) == 0:
        return np.inf
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    h = np.cross(d, e2)
    a = (e1 * h).sum(1)
    ok = np.abs(a) > 1e-10
    f = np.where(ok, 1 / np.where(ok, a, 1), 0)
    s = p - T[:, 0]
    u = f * (s * h).sum(1)
    q = np.cross(s, e1)
    v = f * (q * d).sum(1)
    t = f * (e2 * q).sum(1)
    hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-4) & (t <= maxd)
    return float(t[hit].min()) if hit.any() else np.inf


AXES = [np.array(x, float) for x in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]


def crop(T, N, K, lo, hi):
    k = np.all((T.min(1) <= hi) & (T.max(1) >= lo), axis=1)
    return T[k], N[k], K[k]


fails = {"corpo_objeto": [], "corpo_corpo": [], "pes": [], "locomocao": [], "camera": []}
worst = {"corpo_objeto": (0.0, None), "corpo_corpo": (0.0, None), "camera": (np.inf, None)}
track = {}  # id -> [(t, hip, anchors, feet_y)]
frames = [int(round(x * scene.fps)) for x in at] if at else list(scene.frames())[::step]
for f in frames:
    t = f / scene.fps
    shot = scene.shot(f)
    eye = np.asarray(project(shot.spline(t))[0], float)
    bodies.clear()
    m = scene.geometry(t, eye, shot)
    D, DN, DK, DV = pack(m)
    own = np.zeros(len(D), bool)
    for b in bodies:
        own |= (DV >= b["v0"]) & (DV < b["v1"])
    w = ~own & ~np.isin(DK, list(IGNORE))
    WT, WN, WK = np.concatenate([S, D[w]]), np.concatenate([SN, DN[w]]), np.concatenate([SK, DK[w]])
    tag = {"t": round(t, 2), "shot": shot.name}
    # 1. corpo × objeto/cenário
    for b in bodies:
        C = np.array([s[0] for s in b["spheres"]])
        lo, hi = C.min(0) - 0.7, C.max(0) + 0.7
        T, N, K = crop(WT, WN, WK, lo, hi)
        if not len(T):
            continue
        hits = {}
        for c, r, part in b["spheres"]:
            T2, N2, K2 = crop(T, N, K, c - r - 0.6, c + r + 0.6)
            sd, k = signed(c, T2, N2, K2)
            if part in COVER.get((b["id"], k), ()):
                continue  # parte coberta (declarada em CONTACT_COVER)
            if sd < -0.6:  # longe demais "por dentro": face fina vista de trás, não é sólido
                continue
            if sd < 0 and not inside(c, T, N, K):  # borda de tubo aberto (cinto, haste): o sinal da normal engana
                sd = -sd
            pen = r - sd
            if pen > worst["corpo_objeto"][0]:
                worst["corpo_objeto"] = (pen, {**tag, "who": b["id"], "part": part, "k": k})
            if pen > TOL_WORLD:
                key = (part, k)
                if key not in hits or pen > hits[key][0]:
                    hits[key] = (pen, np.round(c, 2).tolist())
        for (part, k), (pen, pos) in hits.items():
            fails["corpo_objeto"].append({**tag, "who": b["id"], "part": part, "material_k": k, "depth": round(pen, 3),
                                          "pos": pos})
    # 2. corpo × corpo
    for i, b1 in enumerate(bodies):
        for b2 in bodies[i + 1:]:
            if b1["id"] == b2["id"]:
                continue
            C1 = np.array([s[0] for s in b1["spheres"]]); R1 = np.array([s[1] for s in b1["spheres"]])
            C2 = np.array([s[0] for s in b2["spheres"]]); R2 = np.array([s[1] for s in b2["spheres"]])
            if np.linalg.norm(C1.mean(0) - C2.mean(0)) > 6:
                continue
            P = R1[:, None] + R2[None, :] - np.linalg.norm(C1[:, None] - C2[None, :], axis=2)
            i1, i2 = np.unravel_index(P.argmax(), P.shape)
            pen = float(P[i1, i2])
            if pen > worst["corpo_corpo"][0]:
                worst["corpo_corpo"] = (pen, {**tag, "who": (b1["id"], b2["id"])})
            if pen > TOL_BODY:
                fails["corpo_corpo"].append({**tag, "who": [b1["id"], b2["id"]],
                                             "parts": [b1["spheres"][i1][2], b2["spheres"][i2][2]], "depth": round(pen, 3)})
    # 3. pés apoiados
    for who, side, anchor, heel, toe in m.contacts:
        heel, toe = np.asarray(heel, float), np.asarray(toe, float)
        T, _, _ = crop(WT, WN, WK, heel - 1.0, heel + 1.0)
        above = ray_hit(heel, np.array([0, 1.0, 0]), T, 1.0)
        below = min(ray_hit(q + np.array([dx, 0.02, dz]), np.array([0, -1.0, 0]), T, 1.0)
                    for q in (heel, toe, (heel + toe) / 2) for dx, dz in ((0, 0), (0.04, 0.03), (-0.04, -0.03)))
        if below - 0.02 > 0.15 or 0.12 < above < 1.0:
            fails["pes"].append({**tag, "who": who, "side": side,
                                 "problem": "flutuando" if below - 0.02 > 0.15 else "enterrado"})
    # 4. trilha para locomoção
    anchors = {}
    for who, side, anchor, heel, toe in m.contacts:
        anchors.setdefault(who, []).append(np.round(np.asarray(heel, float)[[0, 2]], 2).tolist())
    for b in bodies:
        track.setdefault(b["id"], []).append((t, b["hip"].copy(), anchors.get(b["id"], []), b["hip"][1] - b["feet_y"]))
    # 5. câmera
    T, _, _ = crop(WT, WN, WK, eye - 1.0, eye + 1.0)
    own_T = D[own]
    own_T = own_T[np.all((own_T.min(1) <= eye + 1) & (own_T.max(1) >= eye - 1), axis=1)]
    allT = np.concatenate([T, own_T]) if len(own_T) else T
    cd = float(np.sqrt(((closest(eye, allT) - eye) ** 2).sum(1)).min()) if len(allT) else np.inf
    if cd < worst["camera"][0]:
        worst["camera"] = (cd, tag)
    Tc, _, _ = crop(WT, WN, WK, eye - 12, eye + 12)
    if cd < 0.10 or all(ray_hit(eye, d, Tc, 12.0) < 12.0 for d in AXES):
        fails["camera"].append({**tag, "problem": "folga" if cd < 0.10 else "fechada", "value": round(cd, 3)})

# 4. locomoção (precisa da trilha)
for who, tr in track.items():
    for (t0, h0, a0, s0), (t1, h1, a1, s1) in zip(tr, tr[1:]):
        dt = t1 - t0
        if dt <= 0 or dt > 0.5:
            continue
        v = float(np.linalg.norm((h1 - h0)[[0, 2]]) / dt)
        standing = s0 > 1.1 and s1 > 1.1
        if standing and v > 0.35 and not a0 and not a1:
            fails["locomocao"].append({"t": round(t0, 2), "who": who, "problem": "desliza sem passo", "v": round(v, 2)})
        if standing and v < 0.05 and a0 and a1 and len(a0) == len(a1) and a0 != a1:
            moved = max(np.linalg.norm(np.array(p) - np.array(q)) for p, q in zip(a0, a1))
            if moved > 0.15:
                fails["locomocao"].append({"t": round(t0, 2), "who": who, "problem": "pés trocam com o quadril parado"})


def spans(rows, keys):
    """Agrupa falhas iguais em quadros seguidos em intervalos de tempo."""
    out = {}
    for r in rows:
        k = tuple(json.dumps(r.get(x), ensure_ascii=False) for x in keys)
        out.setdefault(k, []).append(r)
    res = []
    gap = (step + 0.5) / scene.fps
    for k, rs in out.items():
        rs.sort(key=lambda r: r["t"])
        cur = [rs[0]]
        for r in rs[1:]:
            if r["t"] - cur[-1]["t"] <= gap:
                cur.append(r)
            else:
                res.append(cur); cur = [r]
        res.append(cur)
    rows = []
    for c in res:
        row = {x: c[0].get(x) for x in keys}
        row.update({"de": c[0]["t"], "ate": c[-1]["t"], "quadros": len(c)})
        if "depth" in c[0]:
            w_ = max(c, key=lambda r: r["depth"])
            row["max_depth"] = w_["depth"]
            if "pos" in w_:
                row["pos"] = w_["pos"]
        rows.append(row)
    return sorted(rows, key=lambda r: r["de"])


report = {
    "corpo_objeto": spans(fails["corpo_objeto"], ["shot", "who", "part", "material_k"]),
    "corpo_corpo": spans(fails["corpo_corpo"], ["shot", "who", "parts"]),
    "pes": spans(fails["pes"], ["shot", "who", "side", "problem"]),
    "locomocao": fails["locomocao"],
    "camera": spans(fails["camera"], ["shot", "problem"]),
}
summary = {
    "teste": "FÍSICA DE CONTATO (Claude) — complementa os checks da engine",
    "quadros_testados": len(frames), "materiais_ignorados": sorted(IGNORE),
    "coberturas": [[w, k, sorted(v)] for (w, k), v in COVER.items()],
    "pior_corpo_objeto": [round(worst["corpo_objeto"][0], 3), worst["corpo_objeto"][1]],
    "pior_corpo_corpo": [round(worst["corpo_corpo"][0], 3), worst["corpo_corpo"][1]],
    "camera_menor_folga": [round(worst["camera"][0], 3) if worst["camera"][0] < 1 else "> 1 m", worst["camera"][1]],
    **{f"falhas_{k}": len(v) for k, v in fails.items()},
}
summary["resultado"] = "PASS" if not any(fails.values()) else "FAIL"
(story / "out").mkdir(exist_ok=True)
(story / "out" / "contato.json").write_text(json.dumps({"resumo": summary, **report}, indent=1, ensure_ascii=False))
print(json.dumps(summary, indent=1, ensure_ascii=False))
for k, rows in report.items():
    print(f"{k}: {len(rows)} intervalos com falha")
    for r in rows[:25]:
        print("   ", r)
sys.exit(0 if summary["resultado"] == "PASS" else 1)
