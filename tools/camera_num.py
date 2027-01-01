# tools/camera_num.py — câmera numérica do Raio-X Curioso (regra permanente do Bruno, 23/12/2026).
#
# A câmera é a soma de MOVIMENTOS que se sobrepõem. Cada movimento tem início/fim (s), curva nomeada e um alvo:
#   - para um enquadramento (loc, alvo, lente) — "chega" exatamente nele no tempo final;
#   - ou deltas relativos (deslize lateral, empurrão de lente) — deriva, push-in de impacto, pull-out.
# Curvas (cubic-bezier, como em CSS):
#   pico        (0.825, 0, 0.15, 1)  mudar de enquadramento/escala
#   pico_suave  (0.695, 0, 0.29, 1)  empurrão de câmera / deriva
#   freio       (0.35, 0, 0, 1)      entrada de objeto/personagem
# Movimento linear é proibido (só rolagem de fundo/textura).
#
# Escala = tamanho aparente do assunto = (lente / distância até o alvo), normalizado no início de cada beat.
# Teste de velocidade: v(t) = |d ln escala| + |d posição| / distância + |d ângulo de mira| (por segundo).
# Entre dois picos de v, o mínimo ÷ o menor dos dois picos tem que ficar entre 10% e 85%.
import math
from mathutils import Vector

CURVES = {'pico': (0.825, 0.0, 0.15, 1.0), 'pico_suave': (0.695, 0.0, 0.29, 1.0), 'freio': (0.35, 0.0, 0.0, 1.0)}


def bezier(curve, x):
    """y(x) da cubic-bezier (0,0)-(x1,y1)-(x2,y2)-(1,1); resolve x(u)=x por bisseção + Newton."""
    x1, y1, x2, y2 = CURVES[curve]
    if x <= 0.0: return 0.0
    if x >= 1.0: return 1.0
    def bx(u): return 3 * (1 - u) ** 2 * u * x1 + 3 * (1 - u) * u * u * x2 + u ** 3
    def by(u): return 3 * (1 - u) ** 2 * u * y1 + 3 * (1 - u) * u * u * y2 + u ** 3
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if bx(mid) < x: lo = mid
        else: hi = mid
    return by(0.5 * (lo + hi))


class Move:
    """kind: deriva / push-in / pull-out / reenquadra / segue. A direção do deslize é medida (Rig.slide_dir).
    to=(loc, alvo, lente) ou função t->(loc, alvo, lente) para chegar num enquadramento;
    ou dloc/dtgt (Vector) + lens_ratio para deltas relativos."""
    def __init__(self, t0, t1, curve, kind, word='', to=None, dloc=None, dtgt=None, lens_ratio=1.0, note='',
                 scale=None, truck=0.0, lift=0.0):
        assert curve in CURVES, curve
        self.t0, self.t1, self.curve, self.kind, self.word, self.note = t0, t1, curve, kind, word, note
        self.to = to; self.dloc = dloc or Vector(); self.dtgt = dtgt or Vector(); self.lr = lens_ratio
        self.dyn = callable(to); self.scale = scale; self.truck = truck; self.lift = lift
        self.s0 = self.s1 = None      # escala aparente medida (preenchida pelo Rig)
    def e(self, t): return bezier(self.curve, (t - self.t0) / (self.t1 - self.t0))


class Rig:
    """Câmera de um mundo: enquadramento base + movimentos somados (posição e alvo) e multiplicados (lente)."""
    def __init__(self, loc, tgt, lens, moves):
        self.base = (Vector(loc), Vector(tgt), float(lens)); self.moves = moves
        for i, m in enumerate(moves):                     # movimentos "para um enquadramento": delta fixo calculado na chegada
            if m.scale is not None or m.truck or m.lift:  # escala relativa (metade dolly, metade lente) + deslize lateral/vertical
                L, T, Ln = self._eval(moves[:i], m.t1); fwd = (T - L); d = fwd.length; fwd.normalize()
                right = fwd.cross(Vector((0, 0, 1))).normalized(); up = right.cross(fwd)
                s = m.scale or 1.0; k = math.sqrt(s)
                m.dloc = fwd * (d * (1 - 1 / k)) + right * m.truck + up * m.lift; m.dtgt = right * m.truck + up * m.lift; m.lr = k
            elif m.to is not None and not m.dyn:
                L, T, Ln = self._eval(moves[:i], m.t1)
                m.dloc = Vector(m.to[0]) - L; m.dtgt = Vector(m.to[1]) - T; m.lr = m.to[2] / Ln
    def _eval(self, moves, t):
        L, T, Ln = self.base[0].copy(), self.base[1].copy(), self.base[2]
        for i, m in enumerate(moves):
            e = m.e(t)
            if e <= 0.0: continue
            if m.dyn:                                     # alvo que se move (ex.: seguir a face de fratura)
                pL, pT, pLn = self._eval(moves[:i], t); tL, tT, tLn = m.to(t)
                L += (Vector(tL) - pL) * e; T += (Vector(tT) - pT) * e; Ln *= (tLn / pLn) ** e
            else:
                L += m.dloc * e; T += m.dtgt * e; Ln *= m.lr ** e
        return L, T, Ln
    def at(self, t): return self._eval(self.moves, t)
    def slide_dir(self, i):
        """Deslize na tela do movimento i: +1 direita, -1 esquerda, 0 sem deslize (< 2% da distância) — medido."""
        m = self.moves[i]; L0, T0, _ = self._eval(self.moves[:i], m.t1); L1, T1, _ = self._eval(self.moves[:i + 1], m.t1)
        fwd = (T0 - L0); d = fwd.length; right = fwd.normalized().cross(Vector((0, 0, 1))).normalized()
        x = (L1 - L0).dot(right) + 0.5 * (T1 - T0).dot(right)
        return 0 if abs(x) < 0.02 * d else (1 if x > 0 else -1)


def apparent(L, T, Ln): return Ln / max(1e-6, (T - L).length)


def speed_series(sample, t0, t1, fps=30):
    """sample(t) -> (loc, alvo, lente). Devolve [(t, v)] com v em 1/s."""
    out = []; dt = 1.0 / fps; prev = sample(t0)
    t = t0 + dt
    while t <= t1 + 1e-9:
        cur = sample(t)
        (L0, T0, N0), (L1, T1, N1) = prev, cur
        d = max(1e-6, (T1 - L1).length)
        ds = abs(math.log(apparent(L1, T1, N1) / apparent(L0, T0, N0)))
        dp = (L1 - L0).length / d
        a0 = (T0 - L0).normalized(); a1 = (T1 - L1).normalized()
        da = math.acos(max(-1.0, min(1.0, a0.dot(a1))))
        out.append((t, (ds + dp + da) / dt)); prev = cur; t += dt
    return out


def speed_test(series, smooth=5, prom=0.85):
    """Picos = máximos locais da velocidade (suavizada em 5 quadros) com proeminência: o vale até o pico vizinho
    tem que cair abaixo de 85% do menor dos dois — ondulação menor não é pico (é o mesmo movimento) e se junta ao
    maior. Para cada par de picos vizinhos: razão = mínimo entre eles ÷ menor dos dois picos; passa se >= 10%.
    Devolve também o maior intervalo entre picos (s), que tem que ficar <= 3,5 s (nova imagem a cada ~3 s)."""
    v = [s_[1] for s_ in series]; ts = [s_[0] for s_ in series]; n = len(v); h = smooth // 2
    vs = [sum(v[max(0, i - h):min(n, i + h + 1)]) / (min(n, i + h + 1) - max(0, i - h)) for i in range(n)]
    pk = [i for i in range(1, n - 1) if vs[i] >= vs[i - 1] and vs[i] > vs[i + 1]]
    changed = True
    while changed and len(pk) > 1:
        changed = False
        for k in range(len(pk) - 1):
            a_, b_ = pk[k], pk[k + 1]; lo = min(vs[a_:b_ + 1])
            if lo > prom * min(vs[a_], vs[b_]):
                pk[k:k + 2] = [a_ if vs[a_] >= vs[b_] else b_]; changed = True; break
    rows = []
    for a_, b_ in zip(pk, pk[1:]):
        j = min(range(a_, b_ + 1), key=lambda k: vs[k]); r = vs[j] / min(vs[a_], vs[b_])
        rows.append((ts[a_], vs[a_], ts[b_], vs[b_], ts[j], vs[j], r, 0.10 <= r <= 0.85))
    gap = max([ts[b_] - ts[a_] for a_, b_ in zip(pk, pk[1:])] + [0.0])
    return rows, vs, gap


def speed_test_moves(series, moves):
    """Um pico por movimento (velocidade máxima dentro do intervalo dele). Para movimentos vizinhos (ordem de início),
    razão = velocidade mínima entre os dois picos ÷ menor dos dois picos. Passa se 10% <= razão <= 85%."""
    ts = [s[0] for s in series]; v = [s[1] for s in series]
    def idx(t): return min(range(len(ts)), key=lambda k: abs(ts[k] - t))
    pk = []
    for m in sorted(moves, key=lambda m: m.t0):
        a, b = idx(m.t0), idx(m.t1); j = max(range(a, b + 1), key=lambda k: v[k]); pk.append((m, j))
    rows = []
    for (m1, a), (m2, b) in zip(pk, pk[1:]):
        lo, hi = min(a, b), max(a, b)
        j = min(range(lo, hi + 1), key=lambda k: v[k]); r = v[j] / max(1e-9, min(v[a], v[b]))
        rows.append((m1, ts[a], v[a], m2, ts[b], v[b], ts[j], v[j], r, 0.10 <= r <= 0.85))
    return rows
