# tools/check_corpo.py — autocolisão do personagem humano (Raio-X Curioso / E se?), regra do Bruno (27/12/2026):
# "Sempre que aparecer algum humano, verificar se não há nada sendo atravessado — exemplo, o braço dele."
#
# Complementa tools/check_contact.py (objeto × corpo × cenário). Aqui: corpo × ele mesmo e corpo × roupa.
# A malha avaliada (pose + subdivisão + máscaras) de cada objeto do personagem é separada em PARTES pelo osso de maior
# peso em cada vértice (antebraço/mão E e D, braço de cima E e D, dedos, tronco, cabeça, pernas). Cada par de partes que
# NÃO são vizinhas na anatomia é testado de dois jeitos:
#   1) triângulo × triângulo (BVHTree.overlap): qualquer face de A cruzando face de B = atravessou;
#   2) profundidade: vértice de A dentro de B, medido pela normal da face mais próxima (mm).
# Um par só pode encostar com penetração até a tolerância se for liberado (ex.: mão D apoiada no antebraço E, a pele cede).
#
# Uso (dentro do Blender, com a pose montada no quadro):
#     exec(open("tools/check_corpo.py").read())
#     R = corpo_check(rig, [body, roupa, sapato], liberado={("mao_R", "antebraco_L"): 0.3}, tol_mm=0.3)
#     linhas, ok = corpo_relatorio(R, "T1 (2,50 s)")
import bpy, math, re
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def _parte(bone):
    """Nome do osso MPFB/MakeHuman -> parte do corpo."""
    b = bone.lower(); s = "_L" if b.endswith(".l") else ("_R" if b.endswith(".r") else "")
    if re.match(r"(finger\d|metacarpal|wrist|thumb)", b): return "mao" + s
    if b.startswith("lowerarm"): return "antebraco" + s
    if b.startswith("upperarm") or b.startswith("shoulder"): return "braco" + s
    if b.startswith("clavicle"): return "ombro" + s
    if re.match(r"(head|neck|jaw|eye|tongue|teeth|levator|oris|orbicularis|temporalis|risorius|special|brow|nose|cheek|lip)", b): return "cabeca"
    if re.match(r"(upperleg|thigh)", b): return "coxa" + s
    if re.match(r"(lowerleg|calf|shin)", b): return "canela" + s
    if re.match(r"(foot|toe)", b): return "pe" + s
    if re.match(r"(spine|pelvis|root|breast|chest|abdomen)", b): return "tronco"
    return "tronco"


# vizinhos na anatomia (encostam/emendam por construção — não testar entre si)
_VIZ = {("mao", "antebraco"), ("antebraco", "braco"), ("braco", "ombro"), ("ombro", "tronco"), ("braco", "tronco"),
        ("cabeca", "tronco"), ("ombro", "cabeca"), ("coxa", "tronco"), ("coxa", "canela"), ("canela", "pe"), ("coxa", "coxa")}
def _vizinhas(a, b):
    ba, sa = (a[:-2], a[-2:]) if a[-2:] in ("_L", "_R") else (a, "")
    bb, sb = (b[:-2], b[-2:]) if b[-2:] in ("_L", "_R") else (b, "")
    if (ba, bb) in _VIZ or (bb, ba) in _VIZ:
        return sa == sb or sa == "" or sb == "" or (ba, bb) == ("coxa", "coxa")
    return False


def _malha_partes(ob, rig):
    dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg); m = e.to_mesh()
    co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    M = np.array(ob.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]
    gname = {g.index: g.name for g in ob.vertex_groups}; bones = set(rig.data.bones.keys())
    parte = []
    for v in m.vertices:
        best, bw = "tronco", 0.0
        for g in v.groups:
            n = gname.get(g.group)
            if n in bones and g.weight > bw: best, bw = n, g.weight
        parte.append(_parte(best) if bw > 0 else "tronco")
    parte = np.array(parte)
    faces = {}
    for p in m.polygons:
        vs = tuple(p.vertices); ps = parte[list(vs)]
        if (ps == ps[0]).all(): faces.setdefault(ps[0], []).append(vs)
    e.to_mesh_clear()
    out = {}
    for k, fs in faces.items():
        idx = sorted({i for f in fs for i in f}); remap = {o: n for n, o in enumerate(idx)}
        V = [Vector(co[i]) for i in idx]; F = [tuple(remap[i] for i in f) for f in fs]
        out[k] = (V, F, BVHTree.FromPolygons(V, F))
    return out


def corpo_check(rig, obs, liberado=None, tol_mm=0.3, unit_mm=1000.0, so=None):
    """Testa todas as partes não vizinhas de todos os objetos do personagem (corpo × corpo, corpo × roupa, roupa × roupa).
    liberado: {(parteA, parteB): penetração máxima em mm} — encostar é permitido até esse valor (pele cedendo).
    so: lista opcional de partes que interessam (ex.: só os braços) — pares sem nenhuma delas são pulados."""
    liberado = {tuple(sorted(k)): v for k, v in (liberado or {}).items()}
    P = []; global _AABB; _AABB = {}
    for ob in obs:
        for k, (V, F, T) in _malha_partes(ob, rig).items():
            P.append((ob.name, k, V, F, T)); A = np.array([tuple(v) for v in V]); _AABB[(ob.name, k)] = (A.min(0), A.max(0))
    R = []
    for i in range(len(P)):
        for j in range(i + 1, len(P)):
            oa, a, Va, Fa, Ta = P[i]; ob_, b, Vb, Fb, Tb = P[j]
            if a == b or _vizinhas(a, b): continue
            if so and a not in so and b not in so: continue
            lim = liberado.get(tuple(sorted((a, b))), None)
            Aa, Ab = _AABB[(oa, a)], _AABB[(ob_, b)]
            if (Aa[0] > Ab[1] + 0.03).any() or (Ab[0] > Aa[1] + 0.03).any(): continue      # longe: nem encosta
            pares = Ta.overlap(Tb)
            prof = 0.0; onde = None
            if not pares and lim is None:
                R.append(dict(a="%s:%s" % (oa, a), b="%s:%s" % (ob_, b), cruzam=0, prof_mm=0.0, onde=None, ok=True, liberado=None)); continue
            lo, hi = np.maximum(Aa[0], Ab[0]) - 0.03, np.minimum(Aa[1], Ab[1]) + 0.03
            for (Vs, Tt) in ((Va, Tb), (Vb, Ta)):
                for p in Vs:
                    if not (lo[0] <= p.x <= hi[0] and lo[1] <= p.y <= hi[1] and lo[2] <= p.z <= hi[2]): continue
                    loc, n, fi, d = Tt.find_nearest(p, 0.03)
                    if loc is None: continue
                    s = (p - loc).dot(n)
                    if -s > prof: prof, onde = -s, loc.copy()
            prof_mm = prof * unit_mm
            # sem liberação: qualquer face cruzando = atravessou; com liberação: a profundidade manda (a pele cede)
            ok = (len(pares) == 0) if lim is None else (prof_mm <= lim)
            R.append(dict(a="%s:%s" % (oa, a), b="%s:%s" % (ob_, b), cruzam=len(pares), prof_mm=prof_mm, onde=onde, ok=ok,
                          liberado=lim))
    return R


def corpo_relatorio(R, titulo):
    ruins = [r for r in R if not r["ok"]]
    enc = [r for r in R if r["ok"] and (r["cruzam"] or r["prof_mm"] > 0.05)]
    L = ["## Autocolisão do personagem — %s" % titulo, "",
         "- Pares de partes testados (não vizinhas, corpo × corpo × roupa): %d" % len(R),
         "- Atravessando: **%d**" % len(ruins)]
    for r in ruins:
        L.append("  - FALHOU %s × %s: %d faces se cruzando, %.2f mm para dentro (em %s)" % (
            r["a"], r["b"], r["cruzam"], r["prof_mm"], tuple(round(x, 3) for x in r["onde"]) if r["onde"] else "-"))
    for r in enc:
        L.append("  - encosta (ok) %s × %s: %.2f mm%s" % (r["a"], r["b"], r["prof_mm"],
                 " (liberado até %.1f mm, a pele cede)" % r["liberado"] if r["liberado"] is not None else ""))
    L.append("- Resultado: **%s**" % ("PASSOU" if not ruins else "FALHOU"))
    return L, not ruins
