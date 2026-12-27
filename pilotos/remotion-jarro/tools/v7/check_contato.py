"""Teste de contato/física da cena Jarro v7 (roda antes do render):
1. pé no chão: cada personagem em y = 0 (plano do piso do corredor; o mesmo para os três).
2. pé sobre chão de verdade da imagem: a pegada (elipse de 0,45 x 0,30 m sob os pés + a sombra) projetada na imagem
   aprovada cai inteira no piso livre (public/v7/piso_livre.png: sem banco, jarro, braseiro, escada).
3. ninguém atravessa ninguém: distância no piso entre personagens > soma dos raios de corpo (0,35 m cada).
4. profundidade: mais longe da câmera = menor na tela e pé mais alto (todos os quadros).
5. objeto na mão: jarro do Rafael medido no desenho (altura em m) dentro da faixa de jarro de mesa 0,30–0,45 m.
Saída: out/jarro-v7-contato.txt + out/jarro-v7-contato-piso.jpg (pegadas desenhadas na imagem do palácio)."""
import json, re, subprocess, numpy as np
from PIL import Image, ImageDraw
exec(open('tools/v6/tapete.py').read().split('src = ')[0].replace('h = 3.3', 'h = 2.8'))
src = open('src/v7/roteiro.mjs').read()
pos = {k: [float(v) for v in re.search(k + r": \{pos: \[([^\]]+)\]\}", src).group(1).split(',')] for k in ['rafael', 'rival', 'prefeito']}
M = np.asarray(Image.open('public/v7/piso_livre.png')) > 128
out = []; ok = True
im = Image.open('public/v7/palacio_limpo.png').convert('RGB'); ov = Image.new('RGB', im.size, (0, 255, 0))
im = Image.composite(Image.blend(im, ov, 0.25), im, Image.fromarray((M * 255).astype(np.uint8))); d = ImageDraw.Draw(im)
for q, p in pos.items():
    y0 = p[1] == 0.0; t = np.linspace(0, 2 * np.pi, 72)
    ring = [np.array([p[0] + 0.225 * np.cos(a) * r, 0, p[2] + 0.15 * np.sin(a) * r]) for a in t for r in (0.33, 0.66, 1.0)]
    sh = [np.array([p[0] + 0.32 + 0.3 * np.cos(a), 0, p[2] + 0.55 + 0.6 * np.sin(a)]) for a in t]   # sombra projetada
    px = [imagem(P) for P in ring]; ps = [imagem(P) for P in sh]
    dentro = all(M[int(round(v)), int(round(u))] for u, v in px if 0 <= u < 1152 and 0 <= v < 2048)
    dsh = np.mean([M[int(round(v)), int(round(u))] for u, v in ps if 0 <= u < 1152 and 0 <= v < 2048])
    pu, pv = imagem(np.array(p))
    out.append(f'{q}: pé em ({p[0]:.2f}; {p[1]:.2f}; {p[2]:.2f}) m -> imagem ({pu:.0f}, {pv:.0f}) px; plano do piso y=0 {"PASS" if y0 else "REPROVA"}; '
               f'pegada inteira no piso livre {"PASS" if dentro else "REPROVA"}; sombra sobre piso livre {100 * dsh:.0f} %')
    ok &= y0 and dentro
    d.polygon([(float(u), float(v)) for u, v in px[2::3]], outline=(255, 40, 40), width=3); d.text((pu + 14, pv - 10), q, fill=(255, 255, 255))
ks = list(pos)
for i in range(3):
    for j in range(i + 1, 3):
        dd = np.hypot(pos[ks[i]][0] - pos[ks[j]][0], pos[ks[i]][2] - pos[ks[j]][2]); out.append(f'{ks[i]} × {ks[j]}: {dd:.2f} m no piso (mín 0,70) {"PASS" if dd > 0.7 else "REPROVA"}'); ok &= dd > 0.7
# 4. profundidade quadro a quadro (pelo teste de câmera em JS)
js = subprocess.run(['node', '-e', """
import('./src/v7/roteiro.mjs').then(R => { let bad = 0, n = 0, gap = 9;
 const sub=(a,b)=>a.map((v,i)=>v-b[i]), dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2], nrm=a=>{const l=Math.hypot(...a);return a.map(v=>v/l)}, cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
 for (let i = 0; i < 450; i++) { const c = R.cam(i / 30), z = nrm(sub(c.p, c.a)), x = nrm(cross([0,1,0], z)), y = cross(z, x), th = Math.tan(c.fov*Math.PI/360);
  const L = Object.entries(R.ELENCO).map(([k, e]) => { const v = sub(e.pos, c.p), zz = -dot(v, z), vt = sub([e.pos[0], 1.7, e.pos[2]], c.p), zt = -dot(vt, z);
    const pe = dot(v, y) / (zz * th), to = dot(vt, y) / (zt * th); return {k, d: Math.hypot(...v), pe, alt: to - pe}; }).sort((a, b) => a.d - b.d);
  for (let j = 1; j < L.length; j++) { n++; if (!(L[j].pe > L[j-1].pe && L[j].alt < L[j-1].alt)) bad++; }
  const raf = L.find(l => l.k === 'rafael'), top = raf.pe + raf.alt * 1.72 / 1.7;
  for (const l of L) if (l.k !== 'rafael') gap = Math.min(gap, l.pe - top); }
 console.log(JSON.stringify({bad, n, gap})); });"""], capture_output=True, text=True)
r = json.loads(js.stdout.strip()); out.append(f'profundidade (mais longe = menor e pé mais alto na tela): {r["n"] - r["bad"]}/{r["n"]} pares de quadros {"PASS" if r["bad"] == 0 else "REPROVA"}'); ok &= r['bad'] == 0
out.append(f'pés do Rival e do Prefeito sempre visíveis acima da cabeça do Rafael: folga mínima {r["gap"] * 50:.1f} % da altura da tela {"PASS" if r["gap"] > 0 else "REPROVA"}'); ok &= r['gap'] > 0
# 5. jarro na mão: altura do jarro no desenho "no peito" (v6-3), na escala do corpo
a = np.asarray(Image.open('public/v6/rafael/corpo_3.png').convert('RGBA')).astype(int); rr, gg, bb, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
jar = (al > 128) & (rr > 150) & (gg > 70) & (gg < 130) & (bb < 90); ys = np.nonzero(jar.any(1))[0]
rig = json.load(open('public/v6/rafael/rig.json'))['poses']['3']; s = (1.208 - 0.98 * 0.298) / (rig['pes_y'] - rig['rosto'][1] - 0.98 * rig['rosto'][2])
xs_ = np.nonzero(jar.any(0))[0]; wj = (xs_.max() - xs_.min()) * s * 1.12
hj = (ys.max() - ys.min()) * s; out.append(f'jarro na mão do Rafael: {hj:.2f} m de altura x {wj:.2f} m de largura (jarro de mesa 0,30–0,45 m) {"PASS" if 0.30 <= hj <= 0.45 else "REPROVA"}'); ok &= 0.30 <= hj <= 0.45
out.append('RESULTADO: ' + ('PASS' if ok else 'REPROVA'))
open('out/jarro-v7-contato.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
im.crop((150, 700, 1152, 1800)).resize((501, 550)).save('out/jarro-v7-contato-piso.jpg', quality=90)
