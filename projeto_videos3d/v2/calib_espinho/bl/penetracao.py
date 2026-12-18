# C1 (NÃO POSTAR): teste automático de penetração (CLAUDE.md §15) para a cena da esquina.
# Proxies: agente = cápsula do corpo + esfera da cabeça + pés; caixas e cilindros do cenário analíticos (AABB / eixo vertical);
# carros = malha real (BVH). Mede: agente × tudo, carros × caixas/cilindros/outros carros, cones e placa caída × chão.
import bpy, math, json
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

IGNORA = ("zebra", "eixo", "linha_parada", "remendo", "pneu", "sem_", "luz_cabeca", "luz_braco", "torre", "letreiro", "cartaz", "contato")

def aabbs():
    out = []
    for o in bpy.data.objects:
        if o.type != "MESH" or o.parent is not None or o.hide_render: continue
        if any(o.name.startswith(p) for p in IGNORA): continue
        if any(abs(a) > 1e-6 for a in o.rotation_euler): continue
        if o.name.startswith(("calcada", "meiofio", "asfalto", "pare_base", "cone")) or o.data.name == o.name:
            ws = [o.matrix_world @ V(c) for c in o.bound_box]
            mn = V((min(w.x for w in ws), min(w.y for w in ws), min(w.z for w in ws))); mx = V((max(w.x for w in ws), max(w.y for w in ws), max(w.z for w in ws)))
            if (mx - mn).length < 1e-3 or min(mx - mn) < 1e-4: continue
            out.append((o.name, mn, mx))
    return out

def dentro_caixa(p, mn, mx):
    d = min(p.x - mn.x, mx.x - p.x, p.y - mn.y, mx.y - p.y, p.z - mn.z, mx.z - p.z)
    return d  # > 0: dentro (profundidade até a face mais próxima)

def dist_caixa(p, mn, mx):
    q = V((min(max(p.x, mn.x), mx.x), min(max(p.y, mn.y), mx.y), min(max(p.z, mn.z), mx.z)))
    return (p - q).length

def grupos_carro():
    g = {}
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render: continue
        r = o
        while r.parent is not None: r = r.parent
        if r.type == "EMPTY" and r.name in ("vermelho", "verde", "branco", "amarelo"):
            g.setdefault(r.name, []).append(o)
    return g

def caixa_local(nome, vs):
    """caixa do carro no referencial do próprio carro: o teste de 'dentro' só vale dentro dela (malha não é fechada)"""
    Mi = bpy.data.objects[nome].matrix_world.inverted(); ls = [Mi @ v for v in vs[::5]]
    mn = V((min(l.x for l in ls), min(l.y for l in ls), min(l.z for l in ls))); mx = V((max(l.x for l in ls), max(l.y for l in ls), max(l.z for l in ls)))
    return Mi, mn, mx

def bvh_grupo(objs):
    vs, fs = [], []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        me = o.evaluated_get(dg).to_mesh(); M = o.matrix_world; base = len(vs)
        vs += [M @ v.co for v in me.vertices]; fs += [[base + i for i in p.vertices] for p in me.polygons]
        o.evaluated_get(dg).to_mesh_clear()
    return BVHTree.FromPolygons(vs, fs), vs

def teste(cam, cfg, alt, HC, saida):
    bpy.context.view_layer.update()
    res = []   # (profundidade_m, par)
    caixas = aabbs()
    carros = {k: bvh_grupo(v) for k, v in grupos_carro().items()}
    obb = {k: caixa_local(k, vs) for k, (_, vs) in carros.items()}
    ax, ay, az = cfg["agente"]; az -= 0.01  # sola apoiada no topo da placa de calçada (HC - 1 cm)
    # agente: cápsula do corpo (r 0,16) do joelho ao ombro, esfera da cabeça (r 0,31), pés (r 0,05) na sola
    # medidas do desenho novo (cabeça 45% / corpo 25% / pernas 30%): cabeça r 0,30 m com centro a 72,5% da altura,
    # corpo = bloco de 0,40 m de largura entre 35% e 61% da altura, pernas = palito
    corpo = [V((ax, ay, az + alt * (0.37 + 0.02 * i))) for i in range(12)]; rc = 0.20
    pernas = [V((ax, ay, az + 0.05 + 0.05 * i)) for i in range(11)]
    cabeca = V((ax, ay, az + alt * 0.725)); rh = 0.30
    pes = [V((ax + s * 0.06, ay, az + 0.03)) for s in (-1, 1)]; rp = 0.03
    def mede(pts, r, nome):
        for (n, mn, mx) in caixas:
            if n.startswith(("calcada", "meiofio", "asfalto")) and nome != "pés": continue
            for p in pts:
                d = dentro_caixa(p, mn, mx)
                pen = r + d if d > 0 else r - dist_caixa(p, mn, mx)
                if pen > 0: res.append((pen, f"agente ({nome}) × {n}"))
        for k, (bvh, _) in carros.items():
            for p in pts:
                hit = bvh.find_nearest(p)
                if hit[0] is None: continue
                loc, nor, _, dist = hit
                Mi, mn, mx = obb[k]; pl = Mi @ p
                na_caixa = mn.x < pl.x < mx.x and mn.y < pl.y < mx.y and mn.z < pl.z < mx.z
                fora = (p - loc).dot(nor) >= 0 or not na_caixa
                pen = r - dist if fora else r + dist
                if pen > 0: res.append((pen, f"agente ({nome}) × carro {k}"))
    mede(corpo, rc, "corpo"); mede(pernas, 0.04, "pernas"); mede([cabeca], rh, "cabeça")
    # pés: contato com o chão (afundar = penetração; flutuar = folga reportada à parte)
    chao = max(mx.z for (n, mn, mx) in caixas if n.startswith(("calcada", "asfalto", "meiofio")) and mn.x <= ax <= mx.x and mn.y <= ay <= mx.y)
    folga_pe = az - chao
    if folga_pe < 0: res.append((-folga_pe, "agente (pés) × chão"))
    # carros × caixas (calçada, meio-fio, poste, base) e × outros carros (amostra de vértices)
    for k, (bvh, vs) in carros.items():
        amostra = vs[::7]
        for (n, mn, mx) in caixas:
            if n.startswith("asfalto"): continue
            for v in amostra:
                if mn.x - 0.01 < v.x < mx.x + 0.01 and mn.y - 0.01 < v.y < mx.y + 0.01 and mn.z < v.z < mx.z:
                    d = dentro_caixa(v, mn, mx)
                    if d > 0: res.append((d, f"carro {k} × {n}"))
        # pneu no asfalto: quanto a malha desce abaixo de z = 0
        zmin = min(v.z for v in vs)
        if zmin < 0: res.append((-zmin, f"carro {k} × asfalto (z mínimo {zmin*100:.1f} cm)"))
        for k2, (bvh2, _) in carros.items():
            if k2 <= k: continue
            for v in amostra:
                hit = bvh2.find_nearest(v, 0.3)
                if hit[0] is not None and (v - hit[0]).dot(hit[1]) < 0: res.append((hit[3], f"carro {k} × carro {k2}"))
    res.sort(key=lambda r: -r[0])
    pior = res[0] if res else (0.0, "nenhum contato")
    rel = {"quadro": cam, "maior_penetracao_cm": round(pior[0] * 100, 2), "par": pior[1], "folga_pe_chao_cm": round(folga_pe * 100, 2),
           "acima_de_2cm": [f"{p*100:.1f} cm: {n}" for p, n in res if p > 0.02][:30], "top10": [f"{p*100:.2f} cm: {n}" for p, n in res[:10]],
           "pares_testados": f"agente × {len(caixas)} caixas e {len(carros)} carros; carros × caixas e entre si"}
    json.dump(rel, open(saida, "w"), ensure_ascii=False, indent=1)
    print("PEN", json.dumps(rel, ensure_ascii=False))
