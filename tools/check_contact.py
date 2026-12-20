# tools/check_contact.py — teste de penetração objeto×corpo×cenário e de câmera dentro de geometria (Raio-X Curioso / E se?)
#
# Mesmo esquema da medição da bolha (handcheck/footcheck): BVH da malha avaliada no quadro, distância com sinal
# (profundidade = quanto um ponto está "para dentro" da superfície, medido pela normal), pior valor por quadro,
# relatório com timestamp. Funciona com cena procedural (sem .blend): o script da animação faz exec deste arquivo
# e chama as funções a cada quadro.
#
# Uso típico (dentro do Blender, depois de montar a cena):
#     exec(open("tools/check_contact.py").read())
#     CK = ContactCheck(fps=30, tol_mm=0.5)
#     CK.pair("dente U3l x pele", tooth_ob, [leg_front, leg_back], allowed=lambda f: dente_furou(f))
#     CK.camera(cam_ob, [leg_front, leg_back, face, shark_upper, shark_jaw] + teeth)
#     for f in quadros: (posa a cena) ; CK.frame(f)
#     CK.report("canal/tubarao/testes/contato.md")
#
# Regras (CLAUDE.md, seção 14):
#   - NADA ATRAVESSA NADA: ponto de A dentro de B além da tolerância = falha, a não ser que o par esteja liberado
#     naquele quadro (ex.: dente depois que a pele cedeu e furou — e aí o caminho tem de existir: ver gap()).
#   - Câmera nunca dentro de geometria nem a menos de clip_start de uma superfície na frente.
#   - Contato sem folga (objeto cravado/apoiado): distância máxima entre A e B em mm (gap) — folga = falha.
import bpy, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def _world_mesh(ob, dg):
    e = ob.evaluated_get(dg); m = e.to_mesh(); M = ob.matrix_world
    V = [M @ v.co for v in m.vertices]; F = [tuple(p.vertices) for p in m.polygons]
    e.to_mesh_clear(); return V, F


_CACHE = {}
def _bvh(obs, dg):
    """BVH por objeto, construída uma vez por quadro (cache zerado em ContactCheck.frame)."""
    out = []
    for ob in obs:
        if ob is None or ob.type != "MESH": continue
        if ob.name not in _CACHE:
            V, F = _world_mesh(ob, dg)
            _CACHE[ob.name] = (ob.name, BVHTree.FromPolygons(V, F), V) if F else None
        if _CACHE[ob.name]: out.append(_CACHE[ob.name])
    return out
def _verts(ob, dg):
    k = "V:" + ob.name
    if k not in _CACHE: _CACHE[k] = _world_mesh(ob, dg)[0]
    return _CACHE[k]


def _inside_ray(bvh, p, dirs=(Vector((0.0, 0.0, 1.0)), Vector((0.31, 0.83, 0.46)), Vector((-0.7, 0.1, -0.7)))):
    """Paridade de cruzamentos por 3 raios: dentro se a maioria dos raios cruza um número ímpar de faces."""
    votes = 0
    for d in dirs:
        n = 0; o = p.copy()
        for _ in range(64):
            hit = bvh.ray_cast(o, d)
            if hit[0] is None: break
            n += 1; o = hit[0] + d * 1e-4
        votes += n % 2
    return votes >= 2


class ContactCheck:
    def __init__(self, fps=30, tol_mm=0.5, unit_mm=10.0):
        """unit_mm: quantos mm vale 1 unidade da cena (cena do tubarão: 1 unidade = 1 cm -> 10)."""
        self.fps = fps; self.tol = tol_mm; self.k = unit_mm
        self.pairs = []; self.cams = []; self.gaps = []; self.rows = []; self.fails = []

    # ---------------- registro
    def pair(self, name, a, targets, allowed=None, sample=1, mode="normal"):
        """a: objeto que não pode entrar em targets. allowed(f) -> True libera a penetração no quadro f (caminho aberto).
        mode="normal": sinal pela normal do ponto mais próximo (bom para superfícies grossas e lisas: pele, casca).
        mode="ray": confirma por paridade de raios (obrigatório para alvos finos e fechados: dente, agulha, farpa)."""
        self.pairs.append(dict(name=name, a=a, t=targets, allowed=allowed, sample=sample, mode=mode))

    def camera(self, cam, obs, clip_margin=1.0):
        self.cams.append(dict(cam=cam, obs=obs, margin=clip_margin))

    def gap(self, name, a, targets, max_gap_mm=1.0, active=None, sample=1):
        """Contato sem folga: a maior distância de A (pontos dentro do tecido) até B não pode passar de max_gap_mm."""
        self.gaps.append(dict(name=name, a=a, t=targets, mx=max_gap_mm, active=active, sample=sample))

    # ---------------- medição de um quadro
    def frame(self, f, dg=None):
        dg = dg or bpy.context.evaluated_depsgraph_get(); t = f / self.fps; _CACHE.clear()
        for P in self.pairs:
            free = bool(P["allowed"](f)) if P["allowed"] else False
            Va = _verts(P["a"], dg); trees = _bvh(P["t"], dg)
            worst = 0.0; where = None
            for nm, tr, _V in trees:
                # só os pontos de A dentro da caixa de B (+margem) importam
                lo = Vector((min(v.x for v in _V), min(v.y for v in _V), min(v.z for v in _V))) - Vector((0.5, 0.5, 0.5))
                hi = Vector((max(v.x for v in _V), max(v.y for v in _V), max(v.z for v in _V))) + Vector((0.5, 0.5, 0.5))
                if nm + "box" not in _CACHE: _CACHE[nm + "box"] = (lo, hi)
            for p in Va[:: P["sample"]]:
                for nm, tr, _V in trees:
                    lo, hi = _CACHE[nm + "box"]
                    if not (lo.x <= p.x <= hi.x and lo.y <= p.y <= hi.y and lo.z <= p.z <= hi.z): continue
                    loc, n, idx, d = tr.find_nearest(p, 5.0)
                    if loc is None: continue
                    depth = -(p - loc).dot(n)
                    if depth > worst and P["mode"] == "ray":
                        depth = d if _inside_ray(tr, p) else 0.0
                    if depth > worst: worst, where = depth, nm
            mm = worst * self.k
            ok = free or mm <= self.tol
            self.rows.append(("par", f, t, P["name"], round(mm, 2), where, "liberado (caminho aberto)" if free and mm > self.tol else ""))
            if not ok: self.fails.append((f, t, P["name"], f"{mm:.2f} mm dentro de {where}"))
        for C in self.cams:
            cam = C["cam"]; p = cam.matrix_world.translation.copy()
            fwd = (cam.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
            clip = cam.data.clip_start
            for nm, tr, _V in _bvh(C["obs"], dg):
                inside = _inside_ray(tr, p)
                hit = tr.ray_cast(p, fwd)
                near = hit[0] is not None and hit[3] < clip * C["margin"]
                loc, n, idx, d = tr.find_nearest(p, 1e6)
                dist_mm = (d if d is not None else 1e9) * self.k
                self.rows.append(("cam", f, t, nm, round(dist_mm, 1), "DENTRO" if inside else "fora", "colado no clip" if near else ""))
                if inside or near:
                    self.fails.append((f, t, "câmera", f"{'dentro de' if inside else 'encostada em'} {nm} (dist {dist_mm:.1f} mm)"))
        for G in self.gaps:
            if G["active"] and not G["active"](f): continue
            Va = _verts(G["a"], dg); trees = _bvh(G["t"], dg)
            worst = 0.0
            for p in Va[:: G["sample"]]:
                best = 1e9; inside_any = False
                for nm, tr, _V in trees:
                    loc, n, idx, d = tr.find_nearest(p, 50.0)
                    if loc is None: continue
                    best = min(best, d)
                    if -(p - loc).dot(n) > 0: inside_any = True
                if inside_any and best < 1e8: worst = max(worst, best)
            mm = worst * self.k
            self.rows.append(("folga", f, t, G["name"], round(mm, 2), "", ""))
            if mm > G["mx"]: self.fails.append((f, t, G["name"], f"folga de {mm:.2f} mm (máx {G['mx']} mm)"))

    # ---------------- relatório
    def report(self, path=None, title="Teste de contato"):
        L = [f"# {title}", "", f"Tolerância de penetração: {self.tol} mm. Quadros medidos: {len(set(r[1] for r in self.rows))}.", ""]
        if not self.fails: L += ["**Resultado: PASSOU** — nenhum atravessamento, nenhuma folga, câmera sempre fora da geometria.", ""]
        else:
            L += [f"**Resultado: FALHOU em {len(self.fails)} medições** (refazer o trecho antes de mostrar ao Bruno):", ""]
            L += [f"- {t:6.2f} s (quadro {f}): {nm} — {msg}" for f, t, nm, msg in self.fails[:200]]
            L += [""]
        L += ["## Pior valor por item", "", "| tipo | item | pior (mm) | quando |", "|---|---|---|---|"]
        worst = {}
        for r in self.rows:
            kk = (r[0], r[3]); v = r[4]
            if r[0] == "cam": v = -v                       # câmera: pior = mais perto
            if kk not in worst or v > worst[kk][0]: worst[kk] = (v, r)
        for (tp, nm), (v, r) in sorted(worst.items()):
            L.append(f"| {tp} | {nm} | {abs(r[4])} {r[5] or ''} {r[6] or ''} | {r[2]:.2f} s |")
        txt = "\n".join(L) + "\n"
        if path:
            import os; os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
            open(path, "w").write(txt)
        print(txt); return not self.fails
