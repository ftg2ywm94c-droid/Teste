// @ts-nocheck
// BIBLIOTECA DE CENÁRIO DO E se? — módulos reutilizáveis em Three.js, escala real em metros (1 unidade = 1 m),
// origem de cada módulo no ponto em que ele toca o chão (centro da base), frente voltada para +z.
// Texturas PBR CC0 (Poly Haven / ambientCG) em public/biblioteca/tex, fonte e licença em tex/FONTES.json.
// Todo módulo devolve um THREE.Group com userData.modulo (nome) e userData.medidas (m); os que se mexem trazem
// funções de animação em userData (abrir, girar, tela...). Sombra de contato: sombraContato(w, d) sob cada módulo.
import * as THREE from 'three';
import {mergeVertices} from 'three/examples/jsm/utils/BufferGeometryUtils.js';

// ---------------------------------------------------------------- materiais PBR
// tile = tamanho em metros de uma repetição da textura (UV em metros / tile)
export const MATERIAIS = {
  aco_placas: {tile: 2.0, metal: 1.0, rug: 1.0, cor: 0xffffff, env: 1.0},
  faixa_alerta: {tile: 0.8, metal: 0.3, rug: 1.0, cor: 0xffffff, env: 0.6},
  aco_escovado: {tile: 0.8, metal: 1.0, rug: 0.9, cor: 0xf2f4f6, env: 1.1},
  grade_piso: {tile: 0.6, metal: 1.0, rug: 1.0, cor: 0xffffff, env: 0.9},
  chapa_xadrez: {tile: 0.9, metal: 1.0, rug: 1.0, cor: 0xdfe3e7, env: 0.9},
  metal_pintado: {tile: 1.2, metal: 0.4, rug: 1.0, cor: 0xffffff, env: 0.7},
  chapa_azul: {tile: 1.5, metal: 0.3, rug: 1.0, cor: 0xffffff, env: 0.6},
  concreto_piso: {tile: 2.5, metal: 0, rug: 1.0, cor: 0xffffff, env: 0.4},
  concreto_pintado: {tile: 2.5, metal: 0, rug: 1.0, cor: 0xf1efe9, env: 0.4},
  madeira: {tile: 1.2, metal: 0, rug: 1.0, cor: 0xffffff, env: 0.5},
  casca_arvore: {tile: 1.2, metal: 0, rug: 1.0, cor: 0xffffff, env: 0.3},
  brita: {tile: 1.5, metal: 0, rug: 1.0, cor: 0xffffff, env: 0.3},
  asfalto: {tile: 3.0, metal: 0, rug: 1.0, cor: 0xffffff, env: 0.3},
  ferro_enferrujado: {tile: 1.0, metal: 0.6, rug: 1.0, cor: 0xffffff, env: 0.5},
  folhagem: {tile: 0.9, metal: 0, rug: 1.0, cor: 0xb9d79a, env: 0.3},
};
const TEX = {};
const MAT = {};
export async function carregarTexturas(url: (s: string) => string) {
  const tl = new THREE.TextureLoader();
  const load = (u, srgb) => new Promise((ok) => tl.load(url(u), (t) => {
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; ok(t);
  }, undefined, () => ok(null)));
  const lista = await (await fetch(url('biblioteca/tex/mapas.json'))).json();
  await Promise.all(Object.keys(MATERIAIS).map(async (n) => {
    TEX[n] = {};
    await Promise.all((lista[n] || []).map(async (k) => { TEX[n][k] = await load(`biblioteca/tex/${n}/${k}.jpg`, k === 'cor'); }));
  }));
}
// material PBR da biblioteca; variantes por cor (tinta) ficam em cache
export function mat(nome: string, o: any = {}) {
  const chave = nome + JSON.stringify(o);
  if (MAT[chave]) return MAT[chave];
  const M = MATERIAIS[nome], T = TEX[nome] || {};
  const m = new THREE.MeshStandardMaterial({
    map: T.cor, normalMap: T.normal, roughnessMap: T.rug, metalnessMap: T.metal || null, aoMap: T.ao || null,
    color: new THREE.Color(o.cor ?? M.cor), metalness: o.metal ?? M.metal, roughness: o.rug ?? M.rug,
    envMapIntensity: o.env ?? M.env, normalScale: new THREE.Vector2(o.relevo ?? 1, o.relevo ?? 1),
    alphaMap: o.vazado ? T.alfa : null, alphaTest: o.vazado ? 0.5 : 0, side: o.duplo ? THREE.DoubleSide : THREE.FrontSide,
  });
  m.userData.tile = o.tile ?? M.tile;
  return (MAT[chave] = m);
}
// materiais lisos (sem textura): tinta, borracha, vidro, emissivos
export const liso = (cor, o: any = {}) => new THREE.MeshStandardMaterial({color: cor, metalness: o.metal ?? 0, roughness: o.rug ?? 0.6, envMapIntensity: o.env ?? 0.8, emissive: o.emis ?? 0x000000, emissiveIntensity: o.ei ?? 1});
export const vidro = (o: any = {}) => new THREE.MeshPhysicalMaterial({color: o.cor ?? 0xcfe4ee, metalness: 0, roughness: o.rug ?? 0.05, transparent: true, opacity: o.opac ?? 0.22, envMapIntensity: 1.4, depthWrite: false, side: THREE.DoubleSide, clearcoat: 1});
export const luz = (cor, i = 2) => new THREE.MeshBasicMaterial({color: new THREE.Color(cor).multiplyScalar(i), toneMapped: false});

// UV em metros por projeção de caixa (cada face usa os dois eixos do mundo mais alinhados com ela)
export function uvCaixa(g: THREE.BufferGeometry, tile = 1) {
  if (!g.attributes.normal) g.computeVertexNormals();
  const p = g.attributes.position, n = g.attributes.normal, uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) {
    const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i));
    let u, v;
    if (ax >= ay && ax >= az) { u = p.getZ(i); v = p.getY(i); } else if (ay >= az) { u = p.getX(i); v = p.getZ(i); } else { u = p.getX(i); v = p.getY(i); }
    uv[i * 2] = u / tile; uv[i * 2 + 1] = v / tile;
  }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); return g;
}
// malha com material da biblioteca (UV em metros, sombra ligada)
export function malha(geo, material, pos = [0, 0, 0], rot = [0, 0, 0]) {
  const tile = material.userData?.tile;
  const g = tile ? uvCaixaMundo(geo, tile, pos, rot) : geo;
  const m = new THREE.Mesh(g, material); m.position.set(...pos); m.rotation.set(...rot); m.castShadow = true; m.receiveShadow = true; return m;
}
// UV calculado depois de posicionar (assim duas peças vizinhas continuam a textura sem emenda)
function uvCaixaMundo(geo, tile, pos, rot) {
  const g = geo.clone(); const M = new THREE.Matrix4().compose(new THREE.Vector3(...pos), new THREE.Quaternion().setFromEuler(new THREE.Euler(...rot)), new THREE.Vector3(1, 1, 1));
  g.applyMatrix4(M); const u = uvCaixa(g, tile); u.applyMatrix4(M.clone().invert()); return u;
}
export const caixa = (w, h, d, material, pos = [0, 0, 0], rot = [0, 0, 0]) => malha(new THREE.BoxGeometry(w, h, d), material, pos, rot);
export const cilindro = (r1, r2, h, material, pos = [0, 0, 0], rot = [0, 0, 0], seg = 32) => malha(new THREE.CylinderGeometry(r1, r2, h, seg), material, pos, rot);
function grupo(nome, medidas) { const g = new THREE.Group(); g.name = nome; g.userData.modulo = nome; g.userData.medidas = medidas; return g; }

// ---------------------------------------------------------------- sombra de contato
let _somb = null;
function texSombra() {
  if (_somb) return _somb; const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d');
  const r = x.createRadialGradient(64, 64, 4, 64, 64, 64); r.addColorStop(0, 'rgba(0,0,0,0.85)'); r.addColorStop(0.5, 'rgba(0,0,0,0.42)'); r.addColorStop(1, 'rgba(0,0,0,0)');
  x.fillStyle = r; x.fillRect(0, 0, 128, 128); return (_somb = new THREE.CanvasTexture(c));
}
// sombra macia sob o objeto, colada no chão (y = 3 mm), tamanho w x d em metros
export function sombraContato(w, d, opac = 0.65) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({map: texSombra(), transparent: true, opacity: opac, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2}));
  m.rotation.x = -Math.PI / 2; m.position.y = 0.003; m.renderOrder = 1; m.userData.sombraContato = true; return m;
}

// ================================================================ MÓDULOS
// 1. PAREDE — painéis de chapa com juntas, rodapé e (opcional) faixa de LED; largura w, altura h, espessura e
export function parede(w = 4, h = 3.2, o: any = {}) {
  const g = grupo('parede', {w, h, e: o.e ?? 0.2});
  const e = o.e ?? 0.2, M = mat(o.mat ?? 'aco_placas'), junta = liso(0x3a3f44, {metal: 0.8, rug: 0.5});
  const vaos = o.vaos ?? [];   // recortes {x, y, w, h} (porta, janela) em coordenadas da parede (x a partir do centro, y do chão)
  // monta a parede em faixas verticais ao redor dos vãos
  const blocos = [];
  const xs = [-w / 2, ...vaos.flatMap((v) => [v.x - v.w / 2, v.x + v.w / 2]), w / 2].sort((a, b) => a - b);
  for (let i = 0; i < xs.length - 1; i++) {
    const x0 = xs[i], x1 = xs[i + 1], xm = (x0 + x1) / 2, ww = x1 - x0; if (ww < 0.005) continue;
    const v = vaos.find((q) => xm > q.x - q.w / 2 && xm < q.x + q.w / 2);
    if (!v) blocos.push([ww, h, xm, h / 2]);
    else { if (v.y > 0.005) blocos.push([ww, v.y, xm, v.y / 2]); const top = v.y + v.h; if (top < h) blocos.push([ww, h - top, xm, top + (h - top) / 2]); }
  }
  for (const [ww, hh, x, y] of blocos) g.add(caixa(ww, hh, e, M, [x, y, -e / 2]));
  // juntas verticais a cada 1,2 m e rebites
  const passo = o.painel ?? 1.2;
  for (let x = -w / 2 + passo; x < w / 2 - 0.05; x += passo) {
    if (vaos.some((v) => Math.abs(x - v.x) < v.w / 2 + 0.05)) continue;
    g.add(caixa(0.025, h, 0.012, junta, [x, h / 2, 0.006]));
    if (o.rebites !== false) for (let y = 0.3; y < h - 0.1; y += 0.22) g.add(cilindro(0.012, 0.012, 0.012, mat('aco_escovado'), [x + 0.045, y, 0.006], [Math.PI / 2, 0, 0], 10));
  }
  if (o.rodape !== false) g.add(caixa(w, 0.12, 0.03, mat('aco_escovado', {cor: 0xc9cdd1}), [0, 0.06, 0.015]));
  if (o.led) { const L = caixa(w, 0.03, 0.03, luz(o.led, o.ledI ?? 2.2), [0, o.ledY ?? h - 0.12, 0.03]); L.castShadow = false; g.add(L); g.userData.led = L; }
  return g;
}
// 2. PISO — laje com placas (grade, xadrez, concreto) e moldura; w (x) por d (z)
export function piso(w = 4, d = 4, o: any = {}) {
  const g = grupo('piso', {w, d});
  const tipo = o.mat ?? 'grade_piso';
  g.add(caixa(w, 0.06, d, mat(o.base ?? 'concreto_piso'), [0, -0.03, 0]));
  if (tipo === 'grade_piso') {
    const pl = o.placa ?? 1.0;
    for (let x = -w / 2; x < w / 2 - 0.01; x += pl) for (let z = -d / 2; z < d / 2 - 0.01; z += pl) {
      const pw = Math.min(pl, w / 2 - x), pd = Math.min(pl, d / 2 - z);
      g.add(caixa(pw - 0.02, 0.012, pd - 0.02, mat('grade_piso', {vazado: true, duplo: true}), [x + pw / 2, 0.006, z + pd / 2]));
      g.add(caixa(pw, 0.004, 0.02, mat('aco_escovado'), [x + pw / 2, 0.002, z]));
      g.add(caixa(0.02, 0.004, pd, mat('aco_escovado'), [x, 0.002, z + pd / 2]));
    }
    g.add(caixa(w, 0.004, d, liso(0x15181b, {rug: 0.9}), [0, -0.002, 0]));   // fundo escuro sob a grade
  } else g.add(caixa(w, 0.01, d, mat(tipo), [0, 0.005, 0]));
  return g;
}
// 3. PORTA — tipo 'cofre' (redonda com vidro, anel de parafusos, volante, dobradiça) ou 'comum' (2,10 x 0,90)
// userData.abrir(graus) gira a folha na dobradiça (+ abre para dentro, -z); userData.travar(0..1) gira o volante
export function porta(o: any = {}) {
  const tipo = o.tipo ?? 'cofre';
  if (tipo === 'comum') {
    const g = grupo('porta', {tipo, w: 0.9, h: 2.1});
    const folha = new THREE.Group(); folha.position.set(-0.45, 0, 0); g.add(folha);
    folha.add(caixa(0.9, 2.1, 0.045, mat(o.mat ?? 'madeira'), [0.45, 1.05, 0]));
    folha.add(cilindro(0.025, 0.025, 0.12, mat('aco_escovado'), [0.8, 1.0, 0.06], [0, 0, Math.PI / 2], 16));
    g.add(caixa(1.0, 0.06, 0.12, mat('aco_escovado'), [0, 2.13, 0])); g.add(caixa(0.05, 2.16, 0.12, mat('aco_escovado'), [-0.475, 1.08, 0])); g.add(caixa(0.05, 2.16, 0.12, mat('aco_escovado'), [0.475, 1.08, 0]));
    g.userData.abrir = (a) => { folha.rotation.y = -a * Math.PI / 180; };
    return g;
  }
  // cofre: vão (abertura) com diâmetro D = 2,10 m; anel externo fixo na parede; folha redonda com janela de vidro
  const D = o.D ?? 2.1, R = D / 2, cy = R + 0.04;
  const g = grupo('porta', {tipo, diametro_vao: D, anel_externo: D + 0.56, altura_total: D + 0.6, vao_parede: [2 * (D / 2 + 0.42), 2 * (D / 2 + 0.42)]});
  const aco = mat('aco_escovado'), aco2 = mat('aco_placas', {cor: 0xd5dade}), escuro = liso(0x23272b, {metal: 0.9, rug: 0.35});
  // anel do batente (fixo): toro grosso + parafusos sextavados
  const anel = malha(new THREE.TorusGeometry(R + 0.16, 0.13, 20, 96), aco, [0, cy, 0.04]); g.add(anel);
  // espelho quadrado com furo redondo (cobre o vão retangular da parede) dos dois lados da parede (espessura e)
  const e = o.parede ?? 0.4, Q = R + 0.42;
  const esp = new THREE.Shape(); esp.moveTo(-Q, -cy); esp.lineTo(Q, -cy); esp.lineTo(Q, 2 * Q - cy); esp.lineTo(-Q, 2 * Q - cy); esp.closePath();
  const fu = new THREE.Path(); fu.absarc(0, 0, R, 0, Math.PI * 2, true); esp.holes.push(fu);
  const espG = new THREE.ShapeGeometry(esp, 64);
  g.add(malha(espG, aco2, [0, cy, 0.002]));
  if (o.lado_de_fora) g.add(malha(espG, mat(o.lado_de_fora), [0, cy, -e - 0.002], [0, Math.PI, 0]));
  for (let i = 0; i < 28; i++) { const a = i / 28 * Math.PI * 2; g.add(cilindro(0.034, 0.034, 0.05, aco, [Math.cos(a) * (R + 0.2), cy + Math.sin(a) * (R + 0.2), 0.18], [Math.PI / 2, 0, 0], 6)); }
  // túnel do vão (espessura da parede) escuro por dentro
  const tun = malha(new THREE.CylinderGeometry(R, R, e, 64, 1, true), mat('aco_escovado', {cor: 0x9aa0a6, duplo: true}), [0, cy, -e / 2], [Math.PI / 2, 0, 0]); g.add(tun);
  // folha: pivô na dobradiça (lado esquerdo), abre para dentro (+z = lado da câmara)
  const piv = new THREE.Group(); piv.position.set(-R - 0.05, cy, 0.12); g.add(piv);
  const folha = new THREE.Group(); folha.position.set(R + 0.05, 0, 0); piv.add(folha);
  const disco = new THREE.Shape(); disco.absarc(0, 0, R - 0.03, 0, Math.PI * 2);
  const furo = new THREE.Path(); const rj = R * 0.47; furo.absellipse(-0.06, 0.02, rj, rj * 1.25, 0, Math.PI * 2, true); disco.holes.push(furo);
  const corpo = malha(new THREE.ExtrudeGeometry(disco, {depth: 0.22, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.04, bevelSegments: 4, curveSegments: 64}), aco, [0, 0, -0.1]);
  folha.add(corpo);
  folha.add(malha(new THREE.TorusGeometry(R * 0.78, 0.05, 16, 96), aco, [0, 0, 0.15]));
  for (let i = 0; i < 20; i++) { const a = i / 20 * Math.PI * 2; folha.add(cilindro(0.026, 0.026, 0.04, escuro, [Math.cos(a) * R * 0.86, Math.sin(a) * R * 0.86, 0.15], [Math.PI / 2, 0, 0], 6)); }
  // aro da janela + vidro (dois planos) + volante interno atrás do vidro
  const aroJ = malha(new THREE.TorusGeometry(1, 0.045, 14, 72), escuro, [-0.06, 0.02, 0.14]); aroJ.scale.set(rj, rj * 1.25, 1); folha.add(aroJ);
  const vg = new THREE.Mesh(new THREE.CircleGeometry(1, 64), vidro()); vg.scale.set(rj, rj * 1.25, 1); vg.position.set(-0.06, 0.02, 0.12); vg.renderOrder = 5; folha.add(vg);
  const embaco = new THREE.Mesh(new THREE.CircleGeometry(1, 64), new THREE.MeshBasicMaterial({map: texEmbaco(), transparent: true, opacity: 0, depthWrite: false}));
  embaco.scale.set(rj, rj * 1.25, 1); embaco.position.set(-0.06, 0.02, 0.125); embaco.renderOrder = 6; folha.add(embaco);
  const volante = volanteGeo(0.32, aco); volante.position.set(0.55, -0.35, 0.2); folha.add(volante);
  // dobradiça: dois braços e pino
  for (const yy of [0.55, -0.55]) {
    g.add(caixa(0.22, 0.16, 0.14, aco, [-R - 0.12, cy + yy, 0.12]));
    piv.add(caixa(0.3, 0.12, 0.1, aco, [0.18, yy, 0.02]));
  }
  g.add(cilindro(0.05, 0.05, 1.4, aco, [-R - 0.05, cy, 0.14]));
  // trava: 4 linguetas que entram no batente
  const lings = [];
  for (const a of [0.3, -0.3, Math.PI - 0.3, Math.PI + 0.3]) { const l = caixa(0.18, 0.06, 0.06, aco, [Math.cos(a) * (R - 0.08), Math.sin(a) * (R - 0.08), 0.0]); l.userData.a = a; folha.add(l); lings.push(l); }
  g.userData.abrir = (graus) => { piv.rotation.y = -graus * Math.PI / 180; };
  g.userData.travar = (k) => { volante.rotation.z = -k * Math.PI * 1.5; for (const l of lings) { const r = R - 0.08 + 0.1 * k; l.position.set(Math.cos(l.userData.a) * r, Math.sin(l.userData.a) * r, 0); } };
  g.userData.embacar = (k) => { embaco.material.opacity = 0.85 * k; };
  g.userData.centro = [0, cy, 0]; g.userData.janela = {x: -0.06, y: cy + 0.02, rx: rj, ry: rj * 1.25};
  g.userData.travar(1);
  return g;
}
let _emb = null;
function texEmbaco() {
  if (_emb) return _emb; const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d');
  const r = x.createRadialGradient(128, 128, 30, 128, 128, 128); r.addColorStop(0, 'rgba(235,240,243,0.95)'); r.addColorStop(0.8, 'rgba(225,232,236,0.75)'); r.addColorStop(1, 'rgba(225,232,236,0.3)');
  x.fillStyle = r; x.fillRect(0, 0, 256, 256);
  let s = 7; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < 900; i++) { x.fillStyle = `rgba(255,255,255,${0.15 + rnd() * 0.35})`; x.beginPath(); x.arc(rnd() * 256, rnd() * 256, 0.6 + rnd() * 2.2, 0, 7); x.fill(); }
  for (let i = 0; i < 14; i++) { const x0 = rnd() * 256; x.strokeStyle = 'rgba(160,175,185,0.35)'; x.lineWidth = 1 + rnd() * 2; x.beginPath(); x.moveTo(x0, 60 + rnd() * 80); x.lineTo(x0 + rnd() * 6 - 3, 256); x.stroke(); }
  return (_emb = new THREE.CanvasTexture(c));
}
function volanteGeo(r, material) {
  const g = new THREE.Group();
  g.add(malha(new THREE.TorusGeometry(r, r * 0.09, 14, 48), material));
  for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2; g.add(caixa(r * 0.95, r * 0.08, r * 0.08, material, [Math.cos(a) * r / 2, Math.sin(a) * r / 2, 0], [0, 0, a])); }
  g.add(cilindro(r * 0.2, r * 0.2, r * 0.35, material, [0, 0, 0], [Math.PI / 2, 0, 0]));
  return g;
}
// 4. JANELA — caixilho de alumínio com vidro e peitoril; w x h, base a y0 do chão
export function janela(w = 1.2, h = 1.0, o: any = {}) {
  const g = grupo('janela', {w, h, y0: o.y0 ?? 1.0}); const y0 = o.y0 ?? 1.0, al = mat('aco_escovado', {cor: o.cor ?? 0xe8eaec});
  g.add(caixa(w, 0.05, 0.1, al, [0, y0, 0])); g.add(caixa(w, 0.05, 0.1, al, [0, y0 + h, 0]));
  g.add(caixa(0.05, h, 0.1, al, [-w / 2, y0 + h / 2, 0])); g.add(caixa(0.05, h, 0.1, al, [w / 2, y0 + h / 2, 0])); g.add(caixa(0.035, h, 0.06, al, [0, y0 + h / 2, 0]));
  g.add(caixa(w + 0.12, 0.04, 0.2, mat('concreto_pintado'), [0, y0 - 0.04, 0.06]));
  const v = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.06, h - 0.06), vidro({opac: o.opac ?? 0.25})); v.position.set(0, y0 + h / 2, 0); g.add(v);
  return g;
}
// 5. MESA — tampo de madeira 0,75 m, pés de aço; w x d
export function mesa(w = 1.4, d = 0.7, o: any = {}) {
  const h = o.h ?? 0.75, g = grupo('mesa', {w, d, h});
  g.add(caixa(w, 0.035, d, mat(o.mat ?? 'madeira'), [0, h - 0.0175, 0]));
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) g.add(caixa(0.045, h - 0.035, 0.045, mat('aco_escovado'), [sx * (w / 2 - 0.06), (h - 0.035) / 2, sz * (d / 2 - 0.06)]));
  g.add(caixa(w - 0.12, 0.06, 0.02, mat('aco_escovado'), [0, h - 0.07, -d / 2 + 0.06]));
  g.add(sombraContato(w * 1.2, d * 1.3, 0.5));
  return g;
}
// 6. CADEIRA — cadeira de escritório: base estrela com rodízios, pistão, assento a 0,45 m, encosto de tela, braços
// userData.assento = altura do assento (m); userData.tremer(t, k) sacode a cadeira (k 0..1)
export function cadeira(o: any = {}) {
  const hs = o.assento ?? 0.45, g = grupo('cadeira', {assento: hs, largura: 0.62, profundidade: 0.62, altura: 1.05});
  const corpo = new THREE.Group(); g.add(corpo);
  const preto = liso(0x1b1d20, {rug: 0.55}), cromo = mat('aco_escovado'), tela = liso(0x222428, {rug: 0.8});
  for (let i = 0; i < 5; i++) {
    const a = i / 5 * Math.PI * 2 + 0.3, c = Math.cos(a), s = Math.sin(a);
    corpo.add(caixa(0.31, 0.035, 0.05, cromo, [c * 0.16, 0.085, s * 0.16], [0, -a, 0]));
    corpo.add(cilindro(0.028, 0.028, 0.03, preto, [c * 0.3, 0.03, s * 0.3], [Math.PI / 2, 0, a], 16));
    corpo.add(caixa(0.02, 0.05, 0.02, preto, [c * 0.3, 0.07, s * 0.3]));
  }
  corpo.add(cilindro(0.025, 0.03, hs - 0.16, cromo, [0, 0.09 + (hs - 0.16) / 2, 0]));
  corpo.add(caixa(0.2, 0.04, 0.2, preto, [0, hs - 0.07, 0]));
  const as = malha(new THREE.BoxGeometry(0.5, 0.07, 0.48, 6, 1, 6), tela, [0, hs - 0.035, 0.02]); corpo.add(as);
  corpo.add(caixa(0.06, 0.4, 0.04, preto, [0, hs + 0.1, -0.26]));
  const enc = malha(new THREE.BoxGeometry(0.46, 0.52, 0.04, 6, 6, 1), tela, [0, hs + 0.36, -0.27], [-0.12, 0, 0]); corpo.add(enc);
  corpo.add(caixa(0.5, 0.04, 0.06, preto, [0, hs + 0.63, -0.3], [-0.12, 0, 0]));
  for (const sx of [-1, 1]) { corpo.add(caixa(0.03, 0.2, 0.03, cromo, [sx * 0.27, hs + 0.1, 0])); corpo.add(caixa(0.07, 0.03, 0.26, preto, [sx * 0.27, hs + 0.21, 0.01])); }
  g.add(sombraContato(0.75, 0.75, 0.6));
  g.userData.assento = hs; g.userData.corpo = corpo;
  g.userData.tremer = (t, k) => { corpo.position.x = k * 0.012 * Math.sin(t * 61); corpo.position.z = k * 0.008 * Math.sin(t * 47 + 1); corpo.rotation.z = k * 0.01 * Math.sin(t * 53); };
  return g;
}
// 7. CANO — tubo de aço por uma lista de pontos (m), raio r, flanges com parafusos nas pontas e nas curvas
export function cano(pontos: number[][], r = 0.06, o: any = {}) {
  const g = grupo('cano', {r, comprimento: 0});
  const P = pontos.map((p) => new THREE.Vector3(...p));
  const curva = new THREE.CurvePath();
  for (let i = 0; i < P.length - 1; i++) curva.add(new THREE.LineCurve3(P[i], P[i + 1]));
  const M = mat(o.mat ?? 'aco_escovado', {cor: o.cor});
  for (let i = 0; i < P.length - 1; i++) {
    const a = P[i], b = P[i + 1], len = a.distanceTo(b), m = a.clone().add(b).multiplyScalar(0.5);
    const c = malha(new THREE.CylinderGeometry(r, r, len, 24), M); c.position.copy(m); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize()); g.add(c);
    g.userData.medidas.comprimento += len;
  }
  for (let i = 0; i < P.length; i++) {
    const s = new THREE.Mesh(new THREE.SphereGeometry(r * 1.02, 20, 14), M); s.position.copy(P[i]); g.add(s);
    const dir = (i < P.length - 1 ? P[i + 1].clone().sub(P[i]) : P[i].clone().sub(P[i - 1])).normalize();
    const f = malha(new THREE.CylinderGeometry(r * 1.6, r * 1.6, 0.03, 24), M); f.position.copy(P[i]).addScaledVector(dir, i < P.length - 1 ? 0.12 : -0.12); f.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir); g.add(f);
  }
  return g;
}
// 8. PAINEL — armário de controle com botões, LEDs e tela (canvas atualizável); w x h x d; base no chão
// userData.tela(fn(ctx, W, H)) redesenha a tela; userData.leds(t, modo) pisca os LEDs
export function painel(w = 0.8, h = 1.9, d = 0.35, o: any = {}) {
  const g = grupo('painel', {w, h, d});
  const corpo = mat(o.mat ?? 'metal_pintado', {cor: o.cor ?? 0xd9dde0});
  g.add(caixa(w, h, d, corpo, [0, h / 2, 0]));
  g.add(caixa(w - 0.08, h - 0.5, 0.012, mat('aco_escovado', {cor: 0xcfd3d7}), [0, h / 2 + 0.1, d / 2 + 0.006]));
  const C = document.createElement('canvas'); C.width = 512; C.height = 288; const ctx = C.getContext('2d'); const T = new THREE.CanvasTexture(C); T.colorSpace = THREE.SRGBColorSpace;
  const tela = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.6, w * 0.6 * 9 / 16), new THREE.MeshBasicMaterial({map: T, toneMapped: false}));
  tela.position.set(0, h * 0.72, d / 2 + 0.014); g.add(tela);
  g.add(caixa(w * 0.6 + 0.04, w * 0.6 * 9 / 16 + 0.04, 0.02, liso(0x15171a, {rug: 0.4}), [0, h * 0.72, d / 2 + 0.004]));
  const leds = [];
  for (let i = 0; i < 6; i++) { const L = new THREE.Mesh(new THREE.SphereGeometry(0.014, 12, 8), luz(i < 5 ? 0x33ff77 : 0xffaa22, 2.5)); L.position.set(-w * 0.3 + i * w * 0.12, h * 0.9, d / 2 + 0.012); g.add(L); leds.push(L); }
  for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) {
    g.add(cilindro(0.022, 0.022, 0.03, liso([0x22262a, 0x22262a, 0xb02020][r], {rug: 0.4}), [-w * 0.27 + c * w * 0.18, h * 0.5 - r * 0.11, d / 2 + 0.02], [Math.PI / 2, 0, 0], 16));
  }
  g.add(sombraContato(w * 1.3, d * 1.8, 0.55));
  g.userData.tela = (fn) => { fn(ctx, C.width, C.height); T.needsUpdate = true; };
  g.userData.leds = (t, modo) => leds.forEach((L, i) => { L.material.color.set(modo === 'alerta' ? (Math.sin(t * 9 + i) > 0 ? 0xff2020 : 0x330000) : (i < 5 ? 0x33ff77 : 0xffaa22)).multiplyScalar(2.5); });
  return g;
}
// 9. VÁLVULA — volante vermelho de manobra em corpo de válvula com flange; raio do volante r
// userData.girar(voltas) gira o volante; userData.vapor(k) solta um jato de vapor (0..1)
export function valvula(r = 0.2, o: any = {}) {
  const g = grupo('valvula', {r, altura_eixo: o.y ?? 1.0});
  const vermelho = liso(0xb3121b, {metal: 0.2, rug: 0.35}), aco = mat('aco_escovado');
  g.add(cilindro(0.09, 0.09, 0.22, aco, [0, 0, 0.11], [Math.PI / 2, 0, 0]));
  g.add(cilindro(0.14, 0.14, 0.03, aco, [0, 0, 0.02], [Math.PI / 2, 0, 0]));
  g.add(cilindro(0.025, 0.025, 0.2, aco, [0, 0, 0.3], [Math.PI / 2, 0, 0]));
  const vol = volanteGeo(r, vermelho); vol.position.set(0, 0, 0.38); g.add(vol);
  const vap = new THREE.Group(); vap.position.set(0.12, 0.1, 0.2); g.add(vap);
  const vm = new THREE.MeshBasicMaterial({map: texSombra(), color: 0xffffff, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending});
  for (let i = 0; i < 10; i++) { const s = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), vm.clone()); s.userData.i = i; vap.add(s); }
  g.userData.girar = (v) => { vol.rotation.z = -v * Math.PI * 2; };
  g.userData.vapor = (k, t = 0) => vap.children.forEach((s) => { const f = ((t * 1.3 + s.userData.i / 10) % 1); s.position.set(f * 0.5, f * 0.35, f * 0.1); const sc = 0.08 + f * 0.4; s.scale.set(sc, sc, 1); s.material.opacity = k * 0.55 * (1 - f); s.lookAt(s.position.x, s.position.y, 10); });
  return g;
}
// 10. VEÍCULO — carro compacto 4,0 x 1,75 x 1,45 m com cabine de vidro, faróis e rodas que giram
// userData.rodar(distancia_m) gira as rodas sem patinar (raio 0,31 m)
export function veiculo(o: any = {}) {
  const g = grupo('veiculo', {comprimento: 4.0, largura: 1.75, altura: 1.45, roda_raio: 0.31});
  const tinta = liso(o.cor ?? 0x1f5fa8, {metal: 0.6, rug: 0.25, env: 1.2}), borr = liso(0x111214, {rug: 0.9}), cromo = mat('aco_escovado');
  const carro = new THREE.Group(); g.add(carro);
  const forma = new THREE.Shape(); forma.moveTo(-2.0, 0.28); forma.lineTo(2.0, 0.28); forma.lineTo(2.05, 0.7); forma.lineTo(1.2, 0.86); forma.lineTo(0.55, 1.42); forma.lineTo(-1.1, 1.42); forma.lineTo(-1.85, 0.95); forma.lineTo(-2.02, 0.75); forma.closePath();
  const casco = new THREE.Mesh(new THREE.ExtrudeGeometry(forma, {depth: 1.65, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.05, bevelSegments: 3}), tinta); casco.position.z = -0.825; casco.castShadow = casco.receiveShadow = true; carro.add(casco);
  const jan = new THREE.Shape(); jan.moveTo(1.1, 0.9); jan.lineTo(0.52, 1.36); jan.lineTo(-1.05, 1.36); jan.lineTo(-1.7, 0.95); jan.closePath();
  const vj = new THREE.Mesh(new THREE.ExtrudeGeometry(jan, {depth: 1.72, bevelEnabled: false}), vidro({cor: 0x223340, opac: 0.7})); vj.position.z = -0.86; carro.add(vj);
  for (const z of [-0.6, 0.6]) { const f = new THREE.Mesh(new THREE.CircleGeometry(0.09, 20), luz(0xfff4d8, 2.2)); f.position.set(2.08, 0.62, z); f.rotation.y = Math.PI / 2; carro.add(f);
    const tr = new THREE.Mesh(new THREE.PlaneGeometry(0.06, 0.16), luz(0xff2222, 1.6)); tr.position.set(-2.06, 0.75, z); tr.rotation.y = -Math.PI / 2; carro.add(tr); }
  carro.add(caixa(0.1, 0.18, 1.75, cromo, [2.06, 0.38, 0])); carro.add(caixa(0.1, 0.18, 1.75, cromo, [-2.06, 0.38, 0]));
  for (const s of [-1, 1]) carro.add(caixa(0.12, 0.08, 0.2, tinta, [0.95, 0.98, s * 0.92]));
  const rodas = [];
  for (const x of [-1.3, 1.3]) for (const z of [-0.78, 0.78]) {
    const r = new THREE.Group(); r.position.set(x, 0.31, z); g.add(r);
    const pn = new THREE.Mesh(new THREE.CylinderGeometry(0.31, 0.31, 0.22, 32), borr); pn.rotation.x = Math.PI / 2; pn.castShadow = true; r.add(pn);
    const ar = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.19, 0.23, 8), cromo); ar.rotation.x = Math.PI / 2; r.add(ar);
    for (let k = 0; k < 5; k++) { const ra = caixa(0.03, 0.3, 0.235, cromo, [0, 0, 0], [0, 0, k / 5 * Math.PI]); r.add(ra); }
    rodas.push(r);
  }
  g.add(sombraContato(4.4, 2.1, 0.75));
  g.userData.rodar = (dist) => rodas.forEach((r) => { r.rotation.z = -dist / 0.31; });
  return g;
}
// 11. ÁRVORE — tronco com casca, galhos e copa em tufos de folhagem; altura h
// userData.vento(t, k) balança a copa
export function arvore(h = 5, o: any = {}) {
  const g = grupo('arvore', {h, copa: h * 0.55});
  const casca = mat('casca_arvore'), folha = mat('folhagem', {cor: o.cor ?? 0x9fc27a, rug: 0.9});
  const tronco = malha(new THREE.CylinderGeometry(h * 0.025, h * 0.045, h * 0.6, 14, 6), casca, [0, h * 0.3, 0]); g.add(tronco);
  const copa = new THREE.Group(); copa.position.y = h * 0.6; g.add(copa);
  let s = o.semente ?? 3; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < 4; i++) { const a = i * 1.7, gal = malha(new THREE.CylinderGeometry(h * 0.008, h * 0.016, h * 0.3, 8), casca); gal.position.set(Math.cos(a) * h * 0.06, h * 0.05, Math.sin(a) * h * 0.06); gal.rotation.set(Math.sin(a) * 0.7, 0, Math.cos(a) * 0.7); copa.add(gal); }
  for (let i = 0; i < 9; i++) {
    let geo = new THREE.IcosahedronGeometry(h * (0.11 + rnd() * 0.07), 3); geo.deleteAttribute('normal'); geo.deleteAttribute('uv'); geo = mergeVertices(geo); const p = geo.attributes.position;
    for (let k = 0; k < p.count; k++) { const v = new THREE.Vector3().fromBufferAttribute(p, k); v.multiplyScalar(0.82 + 0.3 * Math.abs(Math.sin(v.x * 9 + v.y * 7) * Math.cos(v.z * 8))); p.setXYZ(k, v.x, v.y, v.z); }
    geo.computeVertexNormals();
    const tufo = malha(geo, folha, [(rnd() - 0.5) * h * 0.32, h * (0.08 + rnd() * 0.22), (rnd() - 0.5) * h * 0.32]); copa.add(tufo);
  }
  g.add(sombraContato(h * 0.5, h * 0.5, 0.55));
  g.userData.vento = (t, k = 1) => { copa.rotation.z = k * 0.025 * Math.sin(t * 1.3); copa.rotation.x = k * 0.018 * Math.sin(t * 0.9 + 1); };
  return g;
}
// 12. POSTE — poste de luz de 6 m com braço e luminária acesa (luz pontual opcional)
export function poste(h = 6, o: any = {}) {
  const g = grupo('poste', {h, braco: 1.2});
  const tinta = mat('metal_pintado', {cor: o.cor ?? 0x5b6168});
  g.add(cilindro(0.06, 0.09, h, tinta, [0, h / 2, 0], [0, 0, 0], 16));
  g.add(cilindro(0.16, 0.18, 0.4, mat('concreto_piso'), [0, 0.2, 0]));
  g.add(caixa(1.2, 0.06, 0.06, tinta, [0.6, h - 0.1, 0]));
  g.add(caixa(0.5, 0.1, 0.25, tinta, [1.15, h - 0.16, 0]));
  const L = caixa(0.42, 0.02, 0.2, luz(0xfff1cc, 2.5), [1.15, h - 0.22, 0]); L.castShadow = false; g.add(L);
  if (o.luz) { const p = new THREE.PointLight(0xffe7bd, o.luz, 14, 1.6); p.position.set(1.15, h - 0.4, 0); g.add(p); }
  g.add(sombraContato(0.6, 0.6, 0.6));
  return g;
}
// 13. TRILHO — via férrea: lastro de brita, dormentes de madeira, trilhos de aço (bitola 1,60 m); comprimento L em x
export function trilho(L = 20, o: any = {}) {
  const g = grupo('trilho', {comprimento: L, bitola: 1.6});
  g.add(malha(new THREE.BoxGeometry(L, 0.25, 3.0), mat('brita'), [0, 0.125, 0]));
  for (let x = -L / 2 + 0.3; x < L / 2; x += 0.6) g.add(caixa(0.24, 0.16, 2.6, mat('madeira', {cor: 0x8a7a66}), [x, 0.33, 0]));
  for (const z of [-0.8, 0.8]) { g.add(caixa(L, 0.06, 0.07, mat('ferro_enferrujado'), [0, 0.44, z])); g.add(caixa(L, 0.03, 0.04, mat('aco_escovado'), [0, 0.485, z])); }
  return g;
}
// 14. PLATAFORMA — plataforma de concreto (estação/doca) com faixa de segurança amarela; w x d, altura h
export function plataforma(w = 10, d = 3, o: any = {}) {
  const h = o.h ?? 1.0, g = grupo('plataforma', {w, d, h});
  g.add(caixa(w, h, d, mat('concreto_piso'), [0, h / 2, 0]));
  g.add(caixa(w, 0.005, 0.4, liso(0xe8c21f, {rug: 0.7}), [0, h + 0.003, d / 2 - 0.25]));
  g.add(caixa(w, 0.04, 0.06, mat('aco_escovado'), [0, h - 0.02, d / 2]));
  return g;
}

// ---------------------------------------------------------------- objetos-herói e apoio desta história (também ficam na biblioteca)
// RELÓGIO DE OXIGÊNIO — mostrador digital de parede (0,56 x 0,24 m); userData.mostrar(segundos, estado)
export function relogioO2(o: any = {}) {
  const g = grupo('relogio_o2', {w: 0.56, h: 0.24});
  g.add(caixa(0.6, 0.28, 0.06, mat('aco_escovado'), [0, 0, 0.03]));
  const C = document.createElement('canvas'); C.width = 512; C.height = 220; const x = C.getContext('2d'); const T = new THREE.CanvasTexture(C); T.colorSpace = THREE.SRGBColorSpace;
  const tela = new THREE.Mesh(new THREE.PlaneGeometry(0.54, 0.232), new THREE.MeshBasicMaterial({map: T, toneMapped: false})); tela.position.z = 0.062; g.add(tela);
  let ult = '';
  g.userData.mostrar = (seg, estado = 'ok') => {
    const s = Math.max(0, Math.ceil(seg)), txt = `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`, k = txt + estado;
    if (k === ult) return; ult = k;
    const cor = estado === 'alerta' ? '#ff3030' : estado === 'parado' ? '#7dffb0' : '#ffb347';
    x.fillStyle = '#07090a'; x.fillRect(0, 0, 512, 220);
    x.fillStyle = cor; x.font = 'bold 34px monospace'; x.fillText('O₂', 22, 50); x.font = '24px monospace'; x.fillStyle = '#8a9298'; x.fillText(estado === 'parado' ? 'AR RESTABELECIDO' : 'OXIGÊNIO RESTANTE', 90, 48);
    x.shadowColor = cor; x.shadowBlur = 18; x.fillStyle = cor; x.font = 'bold 128px monospace'; x.fillText(txt, 70, 190); x.shadowBlur = 0;
    T.needsUpdate = true;
  };
  g.userData.mostrar(240, 'ok');
  return g;
}
// DINHEIRO — maço de notas com cinta (0,16 x 0,07 m, 1 cm por 100 notas); n maços empilhados
export function dinheiro(n = 4) {
  const g = grupo('dinheiro', {macos: n, nota: [0.156, 0.07]});
  const C = document.createElement('canvas'); C.width = 256; C.height = 116; const x = C.getContext('2d');
  x.fillStyle = '#5f88b4'; x.fillRect(0, 0, 256, 116); x.strokeStyle = '#2f4f74'; x.lineWidth = 6; x.strokeRect(6, 6, 244, 104);
  x.fillStyle = '#9cc0e0'; x.beginPath(); x.ellipse(180, 58, 34, 38, 0, 0, 7); x.fill(); x.fillStyle = '#23405f'; x.font = 'bold 44px sans-serif'; x.fillText('100', 24, 74);
  const T = new THREE.CanvasTexture(C); T.colorSpace = THREE.SRGBColorSpace;
  const topo = new THREE.MeshStandardMaterial({map: T, roughness: 0.8}), lado = new THREE.MeshStandardMaterial({color: 0xd9e2ea, roughness: 0.9}), cinta = liso(0xe9dcc2, {rug: 0.8});
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(0.156, 0.012, 0.07), [lado, lado, topo, lado, lado, lado]); m.position.set((i % 2) * 0.004, 0.006 + i * 0.0125, (i % 3) * 0.003); m.rotation.y = (i % 2 ? 0.05 : -0.04); m.castShadow = true; g.add(m);
    const c = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.0135, 0.072), cinta); c.position.copy(m.position); c.rotation.copy(m.rotation); g.add(c);
  }
  g.add(sombraContato(0.24, 0.13, 0.5));
  return g;
}
// GIROFLEX — luz de alerta rotativa; userData.ligar(t, k)
export function giroflex() {
  const g = grupo('giroflex', {r: 0.07});
  g.add(cilindro(0.08, 0.09, 0.05, mat('aco_escovado'), [0, 0.025, 0]));
  const cup = new THREE.Mesh(new THREE.SphereGeometry(0.07, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({color: 0x550000, emissive: 0xff1010, emissiveIntensity: 0, transparent: true, opacity: 0.9, roughness: 0.2}));
  cup.position.y = 0.05; g.add(cup);
  const L = new THREE.SpotLight(0xff2a1a, 0, 9, 0.5, 0.6, 1.2); L.position.set(0, 0.08, 0); const alvo = new THREE.Object3D(); g.add(alvo); L.target = alvo; g.add(L);
  g.userData.ligar = (t, k) => { cup.material.emissiveIntensity = k * (2.8 + 1.2 * Math.sin(t * 12)); L.intensity = k * 9; alvo.position.set(Math.cos(t * 6) * 3, -1, Math.sin(t * 6) * 3); };
  return g;
}
// VENTILADOR de teto/duto: grelha redonda com hélice girando; userData.girar(t)
export function ventilador(r = 0.28) {
  const g = grupo('ventilador', {r});
  g.add(malha(new THREE.TorusGeometry(r, 0.03, 10, 40), mat('aco_escovado'), [0, 0, 0], [Math.PI / 2, 0, 0]));
  g.add(new THREE.Mesh(new THREE.CircleGeometry(r, 32), liso(0x0d0f11)).rotateX(Math.PI / 2).translateZ(-0.03));
  const h = new THREE.Group(); g.add(h);
  for (let i = 0; i < 5; i++) { const p = caixa(r * 0.9, 0.006, 0.09, mat('aco_escovado', {cor: 0xb8bdc2}), [Math.cos(i * 1.2566) * r * 0.45, -0.02, Math.sin(i * 1.2566) * r * 0.45], [0.35, -i * 1.2566, 0]); h.add(p); }
  for (let i = -3; i <= 3; i++) g.add(caixa(r * 2 * Math.sqrt(1 - (i / 3.5) ** 2), 0.008, 0.012, mat('aco_escovado'), [0, 0.005, i * r / 3.5]));
  g.userData.girar = (t) => { h.rotation.y = t * 9; };
  return g;
}


// ---------------------------------------------------------------- módulos novos (câmara v2)
// MANÔMETRO — mostrador redondo Ø 0,44 m com faixa vermelha, ponteiro e cano de tomada; userData.pressao(k 0–1, t) move o ponteiro
export function manometro(o: any = {}) {
  const R = o.r ?? 0.22, g = grupo('manometro', {diametro: 2 * R});
  g.add(cilindro(R + 0.03, R + 0.03, 0.07, mat('aco_escovado'), [0, 0, 0.035], [Math.PI / 2, 0, 0], 40));
  const C = document.createElement('canvas'); C.width = C.height = 512; const x = C.getContext('2d');
  x.fillStyle = '#f4f1e8'; x.beginPath(); x.arc(256, 256, 250, 0, 7); x.fill();
  const a0 = Math.PI * 0.75, a1 = Math.PI * 2.25, ang = (k) => a0 + (a1 - a0) * k;
  x.lineWidth = 34; x.strokeStyle = '#3aa655'; x.beginPath(); x.arc(256, 256, 200, ang(0), ang(0.62)); x.stroke();
  x.strokeStyle = '#f2b51c'; x.beginPath(); x.arc(256, 256, 200, ang(0.62), ang(0.78)); x.stroke();
  x.strokeStyle = '#d4161c'; x.beginPath(); x.arc(256, 256, 200, ang(0.78), ang(1)); x.stroke();
  x.strokeStyle = '#111'; x.fillStyle = '#111'; x.font = 'bold 40px sans-serif'; x.textAlign = 'center';
  for (let i = 0; i <= 10; i++) { const a = ang(i / 10); x.lineWidth = i % 5 ? 4 : 8; x.beginPath(); x.moveTo(256 + Math.cos(a) * 168, 256 + Math.sin(a) * 168); x.lineTo(256 + Math.cos(a) * 140, 256 + Math.sin(a) * 140); x.stroke();
    if (i % 2 === 0) x.fillText(String(i), 256 + Math.cos(a) * 110, 270 + Math.sin(a) * 110); }
  x.font = 'bold 44px sans-serif'; x.fillText('PRESSÃO', 256, 380); x.font = '30px sans-serif'; x.fillText('bar', 256, 420);
  const T = new THREE.CanvasTexture(C); T.colorSpace = THREE.SRGBColorSpace;
  g.add(malha(new THREE.CircleGeometry(R, 48), new THREE.MeshStandardMaterial({map: T, roughness: 0.85, color: 0xdedede, envMapIntensity: 0.4}), [0, 0, 0.071]));
  const pt = new THREE.Group(); pt.position.z = 0.08; g.add(pt);
  pt.add(caixa(0.012, R * 0.8, 0.006, liso(0xc0141a, {rug: 0.4}), [0, R * 0.32, 0])); pt.add(cilindro(0.022, 0.022, 0.012, liso(0x111111), [0, 0, 0], [Math.PI / 2, 0, 0], 20));
  g.add(malha(new THREE.CircleGeometry(R, 48), new THREE.MeshPhysicalMaterial({transmission: 0.0, transparent: true, opacity: 0.06, roughness: 0.35, envMapIntensity: 0.3, color: 0xffffff}), [0, 0, 0.09]));
  g.userData.pressao = (k, t = 0) => { const tremor = k > 0.75 ? 0.025 * Math.sin(t * 47) : 0; pt.rotation.z = -((Math.PI * 0.75 + Math.PI * 1.5 * Math.min(1.02, k + tremor)) - Math.PI * 1.5); };
  g.userData.pressao(0);
  return g;
}
// SENSOR DE PISO — placa 0,8 x 0,8 m embutida no piso, borda zebrada e LED; userData.pisar(k) acende e afunda 6 mm
export function sensorPiso(o: any = {}) {
  const L = o.l ?? 0.8, g = grupo('sensor_piso', {lado: L, altura: 0.012});
  g.add(caixa(L + 0.1, 0.008, L + 0.1, mat('faixa_alerta'), [0, 0.004, 0]));
  const pl = caixa(L, 0.012, L, mat('chapa_xadrez', {cor: 0x9aa3ab}), [0, 0.006, 0]); g.add(pl);
  const led = caixa(L * 0.6, 0.004, 0.05, luz(0x33ff66, 3.0), [0, 0.014, 0]); g.add(led);
  const C = document.createElement('canvas'); C.width = 512; C.height = 128; const x = C.getContext('2d'); x.fillStyle = '#111'; x.fillRect(0, 0, 512, 128);
  x.fillStyle = '#ffd400'; x.font = 'bold 64px sans-serif'; x.textAlign = 'center'; x.fillText('SENSOR', 256, 88);
  const T = new THREE.CanvasTexture(C); T.colorSpace = THREE.SRGBColorSpace;
  const et = malha(new THREE.PlaneGeometry(L * 0.7, L * 0.175), new THREE.MeshStandardMaterial({map: T, roughness: 0.7}), [0, 0.0125, L * 0.28], [-Math.PI / 2, 0, 0]); g.add(et);
  g.userData.pisar = (k) => { pl.position.y = 0.006 - 0.006 * k; led.material.color.setHex(k > 0.5 ? 0xff2a2a : 0x33ff66); led.material.emissive?.setHex(k > 0.5 ? 0xff2a2a : 0x33ff66); };
  return g;
}
// SAÍDA DE AR — grade 0,9 x 0,6 m com venezianas que fecham e plaqueta luminosa; userData.fechar(k 0–1)
export function saidaAr(o: any = {}) {
  const w = o.w ?? 0.9, h = o.h ?? 0.6, g = grupo('saida_ar', {w, h});
  g.add(caixa(w + 0.08, h + 0.08, 0.06, mat('aco_escovado'), [0, 0, 0.03]));
  g.add(caixa(w, h, 0.02, liso(0x060708), [0, 0, 0.05]));
  const lam = []; for (let i = 0; i < 6; i++) { const l = caixa(w - 0.04, h / 6 * 0.95, 0.01, mat('aco_escovado', {cor: 0xcfd4d8}), [0, -h / 2 + (i + 0.5) * h / 6, 0.07]); g.add(l); lam.push(l); }
  for (const sx of [-1, 1]) g.add(caixa(0.02, h, 0.03, mat('aco_escovado'), [sx * w * 0.33, 0, 0.09]));
  const C = document.createElement('canvas'); C.width = 512; C.height = 96; const x = C.getContext('2d'); const T = new THREE.CanvasTexture(C); T.colorSpace = THREE.SRGBColorSpace;
  const pq = malha(new THREE.PlaneGeometry(w, w * 96 / 512), new THREE.MeshBasicMaterial({map: T, toneMapped: false}), [0, -h / 2 - 0.13, 0.04]); g.add(pq);
  let ult = -1;
  g.userData.fechar = (k) => { lam.forEach((l) => { l.rotation.x = (1 - k) * 1.1; });
    const f = k > 0.5 ? 1 : 0; if (f === ult) return; ult = f; x.fillStyle = f ? '#3a0606' : '#06240f'; x.fillRect(0, 0, 512, 96);
    x.fillStyle = f ? '#ff3b30' : '#59e39a'; x.font = 'bold 56px sans-serif'; x.textAlign = 'center'; x.fillText(f ? 'SAÍDA FECHADA' : 'SAÍDA ABERTA', 256, 70); T.needsUpdate = true; };
  g.userData.fechar(0);
  return g;
}
// PAPELADA — folhas A4 soltas no chão (0,21 x 0,297 m); userData.ar(k, t) faz tremer/levantar a ponta com o vento
export function papelada(n = 5, o: any = {}) {
  const g = grupo('papelada', {folhas: n}); const fl = [];
  const m = liso(0xf7f6f0, {rug: 0.95}); m.side = THREE.DoubleSide;
  for (let i = 0; i < n; i++) { const p = new THREE.Group(); const a = Math.sin(i * 12.9898) * 43758.5453; const r = a - Math.floor(a);
    p.position.set((r - 0.5) * 0.8, 0.002 + i * 0.0015, (Math.cos(i * 4.1) - 0) * 0.3); p.rotation.y = r * 6.28;
    const f = new THREE.Mesh(new THREE.PlaneGeometry(0.21, 0.297), m); f.rotation.x = -Math.PI / 2; f.position.z = -0.1485; f.receiveShadow = true; const pv = new THREE.Group(); pv.position.z = 0.1485; pv.add(f); p.add(pv); g.add(p); fl.push(pv); }
  g.userData.ar = (k, t = 0) => fl.forEach((pv, i) => { pv.rotation.x = -k * (0.18 + 0.12 * Math.sin(t * (13 + i * 3) + i)); });
  return g;
}
// ESTANTE — porta-paletes 2,4 x 0,9 x 2,6 m com 3 níveis e caixas de papelão
export function estante(o: any = {}) {
  const g = grupo('estante', {w: 2.4, d: 0.9, h: 2.6}); const az = mat('metal_pintado', {cor: 0x2a5aa8}), lj = mat('metal_pintado', {cor: 0xe5781e}), cx = liso(0xb98a55, {rug: 0.9});
  for (const x of [-1.2, 1.2]) for (const z of [-0.42, 0.42]) g.add(caixa(0.08, 2.6, 0.08, az, [x, 1.3, z]));
  for (const y of [0.15, 1.05, 1.95]) for (const z of [-0.42, 0.42]) g.add(caixa(2.4, 0.1, 0.06, lj, [0, y, z]));
  let s = (o.semente ?? 1) * 7.13;
  for (const y of [0.2, 1.1, 2.0]) for (let i = 0; i < 3; i++) { s = (s * 9301 + 49297) % 233280; const r = s / 233280; if (r < 0.2) continue;
    const w = 0.55 + r * 0.2, h = 0.4 + r * 0.35; g.add(caixa(w, h, 0.7, cx, [-0.75 + i * 0.75, y + 0.05 + h / 2, 0])); }
  g.add(sombraContato(2.7, 1.2, 0.6));
  return g;
}
// EMPILHADEIRA — 2,4 x 1,1 x 2,1 m, garfo com palete, giroflex âmbar e rodas que giram; frente em +x
export function empilhadeira(o: any = {}) {
  const g = grupo('empilhadeira', {comprimento: 2.4, largura: 1.1, altura: 2.1}); const am = liso(0xf2b705, {metal: 0.3, rug: 0.4}), pr = liso(0x18191b, {rug: 0.8}), aco = mat('aco_escovado');
  g.add(caixa(1.6, 0.7, 1.05, am, [-0.2, 0.55, 0])); g.add(caixa(0.6, 0.55, 1.0, pr, [-0.85, 0.75, 0]));
  for (const x of [-0.75, 0.45]) for (const z of [-0.5, 0.5]) g.add(caixa(0.05, 1.3, 0.05, pr, [x, 1.55, z]));
  g.add(caixa(1.3, 0.05, 1.1, pr, [-0.15, 2.2, 0])); g.add(caixa(0.3, 0.4, 0.4, pr, [-0.3, 1.1, 0]));
  for (const z of [-0.3, 0.3]) g.add(caixa(0.08, 2.0, 0.1, aco, [0.65, 1.0, z]));
  const garfo = new THREE.Group(); g.add(garfo); for (const z of [-0.25, 0.25]) garfo.add(caixa(1.0, 0.05, 0.12, aco, [1.15, 0.12, z]));
  garfo.add(caixa(1.0, 0.14, 1.0, liso(0xa3794a, {rug: 0.9}), [1.15, 0.22, 0])); garfo.add(caixa(0.8, 0.5, 0.8, liso(0xb98a55, {rug: 0.9}), [1.15, 0.54, 0]));
  const gf = cilindro(0.06, 0.06, 0.1, luz(0xffa000, 3), [-0.4, 2.28, 0]); g.add(gf);
  const rodas = []; for (const [x, r] of [[0.35, 0.3], [-0.85, 0.25]]) for (const z of [-0.5, 0.5]) { const rd = new THREE.Group(); rd.position.set(x, r, z); g.add(rd);
    const pn = cilindro(r, r, 0.2, pr, [0, 0, 0], [Math.PI / 2, 0, 0], 24); rd.add(pn); rd.add(caixa(0.04, r * 1.6, 0.21, aco, [0, 0, 0])); rodas.push([rd, r]); }
  g.add(sombraContato(2.8, 1.5, 0.75));
  g.userData.rodar = (dist, t = 0) => { rodas.forEach(([rd, r]) => { rd.rotation.z = -dist / r; }); gf.material.color.setScalar(0.4 + 0.6 * (Math.sin(t * 9) > 0 ? 1 : 0)); };
  return g;
}


// JATO DE VAPOR — sopro de ar/névoa saindo em +x local (puffs aditivos); userData.soprar(k 0–1, t)
export function jatoVapor(o: any = {}) {
  const g = grupo('jato_vapor', {alcance: o.alcance ?? 1.6}); const L = o.alcance ?? 1.6, n = 22;
  const vm = new THREE.MeshBasicMaterial({map: texSombra(), color: 0xf2f6f8, transparent: true, opacity: 0, depthWrite: false});
  const ps = []; for (let i = 0; i < n; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), vm.clone()); m.userData.i = i; m.renderOrder = 30; g.add(m); ps.push(m); }
  g.userData.soprar = (k, t = 0, cam = null) => ps.forEach((m) => { const i = m.userData.i, f = ((t * 1.9 + i / n) % 1), a = i * 2.39996;
    m.position.set(f * L, Math.sin(a) * f * 0.25 + f * f * 0.25, Math.cos(a) * f * 0.25); const sc = 0.06 + f * 0.75; m.scale.set(sc, sc, 1);
    m.material.opacity = k * 0.6 * Math.sin(Math.PI * Math.min(1, f * 1.15)); if (cam) m.quaternion.copy(cam.quaternion); });
  return g;
}
// FITAS DE VENTO — tiras leves presas a uma borda (mostram o ar empurrado pelo ventilador); userData.fluxo(k, t)
export function fitasVento(n = 6, o: any = {}) {
  const g = grupo('fitas_vento', {n, comprimento: o.L ?? 0.45}); const L = o.L ?? 0.45, R = o.r ?? 0.3; const fs = [];
  const m = liso(o.cor ?? 0xff4a2a, {rug: 0.8}); m.side = THREE.DoubleSide;
  for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, pv = new THREE.Group(); pv.position.set(Math.cos(a) * R, 0, Math.sin(a) * R); pv.rotation.y = -a;
    const f = new THREE.Mesh(new THREE.PlaneGeometry(0.035, L), m); f.position.y = -L / 2; f.castShadow = false; pv.add(f); g.add(pv); fs.push(pv); }
  g.userData.fluxo = (k, t = 0) => fs.forEach((pv, i) => { pv.rotation.z = k * (0.55 + 0.25 * Math.sin(t * 17 + i * 1.7)); pv.rotation.x = k * 0.15 * Math.sin(t * 23 + i); });
  return g;
}
// PARTÍCULAS DE AR — poeira fina iluminada descendo do ventilador e girando na sala (caixa w x h x d); userData.mover(t, k)
export function particulasAr(n = 400, w = 4.6, h = 3.0, d = 4.8) {
  const g = grupo('particulas_ar', {n}); const pos = new Float32Array(n * 3), base = [];
  for (let i = 0; i < n; i++) { const r = (k) => { const a = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return a - Math.floor(a); }; base.push([r(1), r(2), r(3), r(4)]); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({color: 0xffffff, size: 0.012, transparent: true, opacity: 0.55, depthWrite: false})); g.add(pts);
  g.userData.mover = (t, k = 1) => { for (let i = 0; i < n; i++) { const [a, b, c, e] = base[i]; const y = h - ((b * h + t * (0.25 + 0.5 * k) * (0.6 + e)) % h);
    const ang = a * 6.283 + t * 0.4 * k, rr = (0.15 + c * 0.85) * Math.min(w, d) / 2 * (1 - 0.5 * y / h);
    pos[i * 3] = Math.cos(ang) * rr; pos[i * 3 + 1] = y; pos[i * 3 + 2] = Math.sin(ang) * rr; } geo.attributes.position.needsUpdate = true; pts.material.opacity = 0.35 + 0.3 * k; };
  return g;
}
// RELÓGIO BANDEIRA — relógio de O2 dupla face em suporte saindo da parede (lê de lado no corredor)
export function relogioBandeira() {
  const g = grupo('relogio_bandeira', {w: 0.6, h: 0.28, braco: 0.45}); const a = relogioO2(), b = relogioO2();
  a.position.set(0, 0, 0.0); b.rotation.y = Math.PI; b.position.set(0, 0, -0.005); g.add(a, b);
  g.add(caixa(0.05, 0.05, 0.5, mat('aco_escovado'), [0.33, 0.12, -0.02], [0, Math.PI / 2, 0]));
  g.userData.mostrar = (s, e) => { a.userData.mostrar(s, e); b.userData.mostrar(s, e); };
  return g;
}

// ---------------------------------------------------------------- catálogo (nome -> fábrica + medidas padrão), usado na folha da biblioteca
export const CATALOGO = [
  ['parede', () => parede(3, 3.2, {led: 0xffe2b8})], ['piso', () => piso(3, 3)], ['porta', () => porta()], ['janela', () => janela()],
  ['mesa', () => mesa()], ['cadeira', () => cadeira()], ['cano', () => cano([[-1, 0.4, 0], [-1, 2.2, 0], [1, 2.2, 0]], 0.07)], ['painel', () => painel()],
  ['valvula', () => valvula()], ['veiculo', () => veiculo()], ['arvore', () => arvore()], ['poste', () => poste()],
  ['trilho', () => trilho(6)], ['plataforma', () => plataforma(4, 2)], ['relogio_o2', () => relogioO2()], ['dinheiro', () => dinheiro()],
  ['giroflex', () => giroflex()], ['ventilador', () => ventilador()],
  ['manometro', () => manometro()], ['sensor_piso', () => sensorPiso()], ['saida_ar', () => saidaAr()], ['papelada', () => papelada()],
  ['estante', () => estante()], ['empilhadeira', () => empilhadeira()], ['jato_vapor', () => jatoVapor()], ['fitas_vento', () => fitasVento()],
  ['particulas_ar', () => particulasAr(200, 1, 1, 1)], ['relogio_bandeira', () => relogioBandeira()],
];
