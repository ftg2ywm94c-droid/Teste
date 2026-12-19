// Espinho · CHECAGENS SEM RENDER (padrão do kit): a câmera do filme inteiro e os contatos de cada personagem em cada plano, quadro a quadro.
//   npx esbuild shorts/espinho/checks.ts --bundle --platform=node --outfile=out/checks_espinho.cjs --log-level=error && node out/checks_espinho.cjs
// Só mede e avisa. Saída 0 = tudo PASS.
import * as THREE from "three";
import { checkCamera } from "../../checkers/camera_check";
import { checkContacts, capsuleAir, plane, type P3, type Planted, type Touch, type Clear } from "../../checkers/contacts";
import { DIM, solvePose, type Pose3, type V3 } from "../../kit/character/skeleton";
import { SHOTS, HEIGHT, FRAMES, POLE, CONES, CHIEF_AT, SEDAN, SPORT, CUTS, SWEEPS, SEGS, segAnchor, dissolveOfSeg, toCar, camAt, stateAt, OFFICE, SEC, carToWorld, cartAt, viewAt, CHUNKS, captionBox, MARQUISE, PLACAR, DRILL, PARKED, type CarPose, type Shot } from "./layout";
import { castAt, SEAT_SCALE, WHEEL_GRIP, type Actor } from "./acting";

let ok = true; const out: string[] = [];
// ---------- câmera: o filme inteiro como um caminho; cortes secos declarados, as entradas por viagem rápida declaradas como varredura ----------
const sweeps = SWEEPS;
const cam = checkCamera({ frames: FRAMES - 1, height: HEIGHT, shot: (F) => camAt(F), cuts: CUTS, sweeps, limits: { maxCuts: 12, maxFov: 112 } });
out.push("CÂMERA (filme inteiro)", ...cam.lines, ""); ok = ok && cam.pass;
// regra 12: a câmera igual à da referência, trecho por trecho (mesma duração; fluxo da imagem em px por quadro, 1080 de largura)
{ const proj = (c: { pos: V3; target: V3; fov: number }, p: V3) => { const f = new THREE.Vector3(...c.target).sub(new THREE.Vector3(...c.pos)).normalize(),
      r = new THREE.Vector3().crossVectors(f, new THREE.Vector3(0, 1, 0)).normalize(), u = new THREE.Vector3().crossVectors(r, f), q = new THREE.Vector3(...p).sub(new THREE.Vector3(...c.pos)),
      k = 960 / Math.tan((c.fov * Math.PI) / 360), z = Math.max(0.05, q.dot(f)); return [540 + (k * q.dot(r)) / z, 960 - (k * q.dot(u)) / z]; };
  // no dissolve mede-se a imagem que sai (a que entra já começa com o movimento do trecho seguinte)
  const flowAt = (F: number, an?: (F: number) => CarPose, cf: (F: number) => { pos: V3; target: V3; fov: number } = camAt) => { const c = cf(F), n = cf(F + 1), f = new THREE.Vector3(...c.target).sub(new THREE.Vector3(...c.pos)), d = f.length(); f.normalize();
    const r = new THREE.Vector3().crossVectors(f, new THREE.Vector3(0, 1, 0)).normalize(), u = new THREE.Vector3().crossVectors(r, f), t = new THREE.Vector3(...c.target), m: number[] = [];
    const k = Math.tan((c.fov * Math.PI) / 360) / 960;   // pontos na tela: centro e (±270, ±480) px, na distância do alvo
    for (const [a, b] of [[0, 0], [1, 1], [-1, 1], [1, -1], [-1, -1]]) { const p = t.clone().addScaledVector(r, 270 * k * d * a).addScaledVector(u, 480 * k * d * b).toArray() as V3;
      const p1w = an ? carToWorld(an(F + 1), toCar(an(F), p)) : p, p0 = proj(c, p), p1 = proj(n, p1w); m.push(Math.hypot(p1[0] - p0[0], p1[1] - p0[1])); }
    return m.sort((x, y) => x - y)[2]; };
  let bad = 0; const rows: string[] = [];
  for (const g of SEGS) { const fr: number[] = []; const an = segAnchor(g.i), dz = dissolveOfSeg(g.i); for (let F = g.a; F < g.b; F++) fr.push(dz ? flowAt(F, an, dz.camA) : flowAt(F, an)); fr.sort((x, y) => x - y);
    const ours = fr.length ? fr[Math.floor(fr.length / 2)] : 0, lento = g.tipo === "lento" || g.corte, ref = g.flow;
    const pass = lento ? Math.abs(ours - ref) <= Math.max(1.5, 0.5 * ref) : (ours >= 0.4 * ref && ours <= 2.5 * ref) || Math.abs(ours - ref) <= 3;
    if (!pass) bad++; rows.push(`  trecho ${String(g.i).padStart(2)} ${String(g.a).padStart(4)}-${String(g.b).padEnd(4)} ${lento ? "lento " : "viagem"}${g.corte ? " corte" : "      "} ref ${ref.toFixed(1).padStart(5)} · nosso ${ours.toFixed(1).padStart(5)} px/q → ${pass ? "PASS" : "FAIL"}`); }
  out.push(`REGRA 12 · câmera igual à referência: ${SEGS.length} trechos, mesma duração; ${bad} fora da medida`, ...rows, ""); ok = ok && bad === 0; }
// regra 11: lente e altura da câmera medidas na referência (plano do chefe na calçada)
{ const s = SHOTS.find((k) => k.id === "s04")!, c0 = s.cam(s.f0), c1 = s.cam(s.f1), okL = Math.min(c0.fov, c1.fov) >= 40 && Math.max(c0.fov, c1.fov) <= 47, okH = Math.min(c0.pos[1], c1.pos[1]) >= 1.1 && Math.max(c0.pos[1], c1.pos[1]) <= 1.4;
  out.push(`REFERÊNCIA s04: lente ${c1.fov}-${c0.fov}° (40-47) · altura ${c0.pos[1]}-${c1.pos[1]} m (1,1-1,4) → ${okL && okH ? "PASS" : "FAIL"}`, ""); ok = ok && okL && okH; }

// ---------- geometria ----------
type Cap = { x: number; z: number; y0: number; y1: number; r: number };
/** ator: grupo → mundo (m) */
const toWorld = (a: Actor, p: V3 | THREE.Vector3): P3 => { const q = Array.isArray(p) ? p : [p.x, p.y, p.z], s = a.scale, c = Math.cos(a.yaw), n = Math.sin(a.yaw);
  const x = q[0] * s, y = q[1] * s, z = q[2] * s; return [a.origin[0] + x * c + z * n, a.origin[1] + y, a.origin[2] - x * n + z * c]; };
/** corpo = pernas, tronco e cabeça (cápsulas verticais, em m) */
const body = (a: Actor): Cap[] => { const h = toWorld(a, a.pose.hips), y = h[1], s = a.scale * (a.style.size ?? 1), hr = DIM.headR + DIM.inkHead, w = a.style.width ?? 1;
  return [{ x: h[0], z: h[2], y0: a.origin[1], y1: y, r: 0.3 * s }, { x: h[0], z: h[2], y0: y, y1: y + 1.3 * s, r: 0.365 * w * s }, { x: h[0], z: h[2], y0: y + 1.5 * s, y1: y + (2.2 - hr) * s, r: hr * s }]; };
const air = (A: Cap[], B: Cap[]) => { let w = Infinity; for (const a of A) for (const b of B) w = Math.min(w, capsuleAir(a, b)); return w; };
/** caixa do carro no chão (giro de 90° em 90°): meia largura em x e em z */
type Box = { x: number; z: number; hx: number; hz: number };
const carBox = (model: string, p: CarPose): Box => { const L = model.includes("esporte") ? SPORT.L : SEDAN.L, W = SEDAN.W, side = Math.abs(Math.sin(p.yaw)) > 0.7;
  return { x: p.x, z: p.z, hx: (side ? L : W) / 2, hz: (side ? W : L) / 2 }; };
const boxGap = (a: Box, b: Box) => Math.max(Math.abs(a.x - b.x) - a.hx - b.hx, Math.abs(a.z - b.z) - a.hz - b.hz);
const capBox = (c: Cap[], b: Box) => Math.min(...c.map((k) => Math.hypot(Math.max(0, Math.abs(k.x - b.x) - b.hx), Math.max(0, Math.abs(k.z - b.z) - b.hz)) - k.r));
const joints = (a: Actor, F: number) => { const c = camAt(F).pos, cw = new THREE.Vector3(c[0] - a.origin[0], c[1] - a.origin[1], c[2] - a.origin[2]).applyAxisAngle(new THREE.Vector3(0, 1, 0), -a.yaw).divideScalar(a.scale);
  const h = a.pose.hips; return solvePose(a.pose, new THREE.Vector3(cw.x - h[0], cw.y - h[1] - 1.5, cw.z - h[2]).normalize()); };
const statics: Record<string, Cap[]> = {
  "poste das placas": [{ x: POLE[0], z: POLE[1], y0: 0, y1: 4.5, r: 0.05 }, { x: POLE[0], z: POLE[1], y0: 1.0, y1: 1.5, r: 0.48 }, { x: POLE[0], z: POLE[1], y0: 1.8, y1: 4.0, r: 0.42 }],
  cones: CONES.map(([x, z]) => ({ x, z, y0: 0, y1: 0.7, r: 0.2 })) };

for (const s of SHOTS) {
  const n = s.f1 - s.f0 + 1, at = (i: number) => s.f0 + i, A = (i: number) => castAt(at(i)), names = castAt(s.f0).map((a) => a.name);
  const pick = (i: number, nm: string) => A(i).find((a) => a.name === nm)!;
  const feet: Planted[] = [], touches: Touch[] = [], clear: Clear[] = [];
  for (const nm of names) { const a0 = pick(0, nm), wy = a0.origin[1] + 0.034 * a0.scale;
    if (a0.kind === "stand" || a0.kind === "crouch") { // pé sem ponta = pé de apoio, plantado
      for (const side of ["R", "L"] as const) { const k = side === "R" ? "footR" : "footL"; if (a0.pose[k].toe) continue;
        feet.push({ name: `${s.id} ${nm}: pé de apoio ${side}`, foot: (i) => toWorld(pick(i, nm), pick(i, nm).pose[k].p), ground: wy }); }
      if (a0.kind === "stand") touches.push({ name: `${s.id} ${nm}: ponta do pé livre no chão`, point: (i) => { const a = pick(i, nm), j = joints(a, at(i)), free = a.pose.footR.toe ? j.toeR : j.toeL; return toWorld(a, free); },
        surface: plane(wy), maxGap: 0.01 }); }
    if (a0.kind === "walk") for (const k of ["footR", "footL"] as const) feet.push({ name: `${s.id} ${nm}: ${k === "footR" ? "pé R" : "pé L"} andando`, foot: (i) => toWorld(pick(i, nm), pick(i, nm).pose[k].p), ground: wy, minOnGround: 0.45 });
    if (a0.kind === "seat" && a0.drill) clear.push({ name: `${s.id} ${nm}: mão R no cabo da furadeira (folga = 1 cm − erro)`, minAir: 0,
      air: (i) => { const a = pick(i, nm), j = joints(a, at(i)), g = DRILL(at(i)).grip; return 0.01 - Math.hypot(j.handR.x * SEAT_SCALE - g[0], j.handR.y * SEAT_SCALE - g[1], j.handR.z * SEAT_SCALE - g[2]); } });
    if (a0.kind === "seat") for (const side of (a0.drill ? [-1] : [1, -1]) as (1 | -1)[]) touches.push({ name: `${s.id} ${nm}: mão ${side > 0 ? "R" : "L"} no volante`,
      point: (i) => { const a = pick(i, nm), j = joints(a, at(i)), h = side > 0 ? j.handR : j.handL; return [h.x * SEAT_SCALE, h.y * SEAT_SCALE, h.z * SEAT_SCALE]; },
      // o aro do volante (tubo de 2 cm) em torno do ponto de pega; a mão é uma bola de raio DIM.hand
      surface: (p) => { const g = WHEEL_GRIP(side), d = Math.hypot(p[0] - g[0], p[1] - g[1], p[2] - (g[2] - 0.05)); return d - 0.02; },
      radius: DIM.hand * SEAT_SCALE, maxGap: 0.012 });
    // toda mão com alvo: o braço alcança (a mão resolvida fica a ≤ 1 cm do alvo)
    if (a0.kind !== "seat") for (const k of ["handR", "handL"] as const) clear.push({ name: `${s.id} ${nm}: ${k} alcança o alvo (folga = 1 cm − erro)`, minAir: 0,
      air: (i) => { const a = pick(i, nm), h = toWorld(a, joints(a, at(i))[k]), t = toWorld(a, a.pose[k]); return 0.01 - Math.hypot(h[0] - t[0], h[1] - t[1], h[2] - t[2]); } });
    // corpo ↔ carros, objetos fixos e os outros
    if (a0.kind !== "seat") {
      for (const c of s.cars) clear.push({ name: `${s.id} ${nm} ↔ ${c.model}`, air: (i) => capBox(body(pick(i, nm)), carBox(c.model, c.at(at(i)))) });
      if (s.place === "cidade" && a0.origin[1] < 1) for (const [k, caps] of Object.entries(statics)) clear.push({ name: `${s.id} ${nm} ↔ ${k}`, air: (i) => air(body(pick(i, nm)), caps) });
      for (const p of s.props ?? []) if (p.model === "carrinho") clear.push({ name: `${s.id} ${nm} ↔ carrinho`, air: (i) => { const c = cartAt(at(i)); return capBox(body(pick(i, nm)), { x: c.x, z: c.z, hx: 0.3, hz: 0.45 }); } });
      for (const o of names) if (o > nm && pick(0, o).kind !== "seat") clear.push({ name: `${s.id} ${nm} ↔ ${o}`, air: (i) => air(body(pick(i, nm)), body(pick(i, o))) });
    } }
  if (s.parked) PARKED.forEach(([x, z, L], k) => s.cars.forEach((c) => clear.push({ name: `${s.id} ${c.model} ↔ estacionado ${k}`, air: (i) => boxGap(carBox(c.model, c.at(at(i))), { x, z, hx: SEDAN.W / 2, hz: L / 2 }) })));
  // carro ↔ carro (as batidas param a 5 cm: o golpe é a estrela e a fumaça)
  s.cars.forEach((a, ia) => s.cars.forEach((b, ib) => { if (ib <= ia) return;
    clear.push({ name: `${s.id} ${a.model} ↔ ${b.model}`, air: (i) => boxGap(carBox(a.model, a.at(at(i))), carBox(b.model, b.at(at(i)))) }); }));
  if (s.place === "cidade") for (const c of s.cars) if (c.model !== "carro_seda_azul_int" || s.id !== "s10") clear.push({ name: `${s.id} ${c.model} ↔ cones`, air: (i) => capBox(statics.cones, carBox(c.model, c.at(at(i)))) });
  if (["s04", "s05", "s06"].includes(s.id)) clear.push({ name: `${s.id} chefe na calçada (rua B: |x| < 4,6)`, air: () => Math.abs(CHIEF_AT[0]) - 4.6 - 0.2 });
  if (!feet.length && !touches.length && !clear.length) { out.push(`CONTATOS ${s.id}: nada a medir (sem personagem e um carro só)`, ""); continue; }
  const con = checkContacts({ frames: n, feet, touches, clear });
  out.push(`CONTATOS ${s.id} (${names.join(", ") || "sem personagem"})`, ...con.lines, ""); ok = ok && con.pass;
}
// ---------- regra 14: o corpo INTEIRO no lugar certo (a mesma lógica do teste da mulher do avião) ----------
// Pontos da silhueta de cada personagem, quadro a quadro: o tronco (o "feijão" do kit: anel de raio 0,365 → 0,31 D em volta da
// espinha), a cabeça (disco de 0,5 D + tinta, virado para a câmera), o quepe, braços, mãos, pernas e pés. Sentado: TODO ponto dentro
// da cabine do sedã (portas, teto, para-brisa, painel, console, encosto) e longe do aro do volante e do espinho. Em pé: nenhum ponto
// dentro das paredes (fileiras de lojas, Secretaria) nem dos móveis do escritório; no escritório, dentro da sala.
let silFn: (a: Actor, F: number, camPos?: V3) => { p: V3; part: string }[] = () => [];
{ type Pt = { p: V3; part: string };
  const sil = (a: Actor, F: number, camPos: V3 = camAt(F).pos): Pt[] => { const cw = a.kind === "seat" ? toCar(a.car!, camPos) : camPos;
    const S = a.kind === "seat" ? SEAT_SCALE : a.scale, ov: V3 = a.kind === "seat" ? [0, 0, 0] : a.origin;
    const camD = new THREE.Vector3((cw[0] - ov[0]) / S, (cw[1] - ov[1]) / S, (cw[2] - ov[2]) / S);
    if (a.kind !== "seat") camD.applyAxisAngle(new THREE.Vector3(0, 1, 0), -a.yaw).multiplyScalar(1);
    const h = a.pose.hips, j = solvePose(a.pose, camD.clone().sub(new THREE.Vector3(h[0], h[1] + 1.5, h[2])).normalize());
    const k = a.style.size ?? 1, w = a.style.width ?? 1, ys = Math.min(j.ankleR.y, j.ankleL.y, j.toeR.y, j.toeL.y);
    const sz = (q: THREE.Vector3) => (k === 1 ? q : new THREE.Vector3(h[0] + (q.x - h[0]) * k, ys + (q.y - ys) * k, h[2] + (q.z - h[2]) * k));
    const pts: Pt[] = [], push = (q: THREE.Vector3, part: string) => { const r = sz(q), m = a.kind === "seat" ? ([r.x * S, r.y * S, r.z * S] as V3) : toWorld(a, r); pts.push({ p: m, part }); };
    // tronco
    for (let i = 0; i <= 8; i++) { const t = (i / 8) * (DIM.chin / DIM.spineLen), c = j.spine(t).p, rr = (DIM.rmax + (DIM.rtop - DIM.rmax) * (i / 8)) * w + DIM.inkTorso;
      for (let q = 0; q < 12; q++) { const ang = (q / 12) * Math.PI * 2; push(c.clone().add(new THREE.Vector3(Math.cos(ang) * rr, 0, Math.sin(ang) * rr)), "tronco"); } }
    push(j.spine(0).p.clone().add(new THREE.Vector3(0, -DIM.rmax * 0.8, 0)), "tronco");
    // cabeça: disco virado para a câmera
    const toC = camD.clone().sub(j.head).setY(0).normalize(), side = new THREE.Vector3(-toC.z, 0, toC.x), R = DIM.headR + DIM.inkHead;
    for (let q = 0; q < 16; q++) { const ang = (q / 16) * Math.PI * 2; push(j.head.clone().addScaledVector(side, Math.cos(ang) * R).add(new THREE.Vector3(0, Math.sin(ang) * R * (DIM.headH / (2 * DIM.headR)), 0)), "cabeça"); }
    if (a.quepe) for (const u of [-0.55, 0, 0.55]) push(j.head.clone().addScaledVector(side, u).add(new THREE.Vector3(0, R + 0.2, 0)), "quepe");
    // braços, mãos, pernas, pés
    const seg = (p0: THREE.Vector3, p1: THREE.Vector3, part: string, r: number) => { for (let i = 0; i <= 4; i++) { const c = p0.clone().lerp(p1, i / 4);
      for (const d of [[r, 0, 0], [-r, 0, 0], [0, r, 0], [0, -r, 0], [0, 0, r], [0, 0, -r]]) push(c.clone().add(new THREE.Vector3(d[0], d[1], d[2])), part); } };
    seg(j.shoulderR, j.elbowR, "braço", 0.07); seg(j.elbowR, j.handR, "braço", 0.07); seg(j.shoulderL, j.elbowL, "braço", 0.07); seg(j.elbowL, j.handL, "braço", 0.07);
    seg(j.hipR, j.kneeR, "perna", 0.1); seg(j.kneeR, j.ankleR, "perna", 0.09); seg(j.hipL, j.kneeL, "perna", 0.1); seg(j.kneeL, j.ankleL, "perna", 0.09);
    seg(j.ankleR, j.toeR, "pé", 0.06); seg(j.ankleL, j.toeL, "pé", 0.06);
    return pts; };
  silFn = sil;
  // cabine do sedã (cenario.py: interior_completo e carro "seda"; espinho com a ponta a 23 cm do cubo e 3 cm de ar até o peito), m no espaço do carro; folga = quanto falta para encostar (negativo = atravessa)
  const C = new THREE.Vector3(-0.38, 1.0, -0.543), N = new THREE.Vector3(0, -Math.sin(0.45), Math.cos(0.45));
  const cabin = (p: V3, part: string, espinho: boolean): [number, string] => { const out: [number, string][] = [];
    out.push([0.8 - Math.abs(p[0]), "porta"], [1.455 - p[1], "teto"], [p[1] - 0.28, "assoalho"]);
    if (p[1] >= 0.95) out.push([p[2] - (-1.22 + Math.min(1, (p[1] - 0.95) / 0.52) * 0.61), "para-brisa"]);
    if (part !== "mão" && p[1] > 0.65 && p[1] < 1.06) out.push([p[2] + 0.74, "painel"]); else out.push([p[2] + 1.29, "painel (pés)"]);
    if (Math.abs(p[0]) < 0.14 && p[1] < 0.69 && p[2] > -0.88 && p[2] < 0.03) out.push([Math.max(Math.abs(p[0]) - 0.13, p[1] - 0.68) , "console"]);
    if (Math.abs(Math.abs(p[0]) - 0.38) < 0.25 && p[1] > 0.62 && p[1] < 1.17) out.push([0.132 + (p[1] - 0.88) * 0.18 - p[2], "encosto"]);
    const q = new THREE.Vector3(...p).sub(C), hh = q.dot(N), rr = q.clone().addScaledVector(N, -hh).length();
    if (part !== "braço" && part !== "mão") out.push([Math.hypot(rr - 0.18, hh) - 0.017, "aro do volante"]);
    if (espinho && part !== "braço") { const t = Math.min(0.23, Math.max(0.06, hh)), d = q.clone().addScaledVector(N, -t).length(); out.push([d - 0.028 - 0.03 + 0.005, "espinho (3 cm de ar)"]); }
    return out.reduce((m, x) => (x[0] < m[0] ? x : m)); };
  const inBox = (p: V3, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number) => Math.max(x0 - p[0], p[0] - x1, y0 - p[1], p[1] - y1, z0 - p[2], p[2] - z1);
  const Y0 = OFFICE.y0, DSK = OFFICE.desk;
  const walls = (p: V3, s: Shot, F: number, chair: boolean): [number, string] => { const out: [number, string][] = [[Infinity, ""]];
    if (s.id === "s14" || s.id === "s15") { if (p[1] >= MARQUISE.y - 0.02) { // na marquise: os pés dentro dela, nada atrás da frente do placar
        out.push([MARQUISE.y - 0.03 - p[1] > 0 ? 0 : Math.min(p[0] - MARQUISE.x0, MARQUISE.x1 - p[0], p[2] - MARQUISE.z0, MARQUISE.z1 - p[2]) + (p[1] > MARQUISE.y + 0.3 ? 1 : 0), "marquise (borda)"]);
        if (p[1] > 3.9 && Math.abs(p[0] - PLACAR[0]) < 3.2) out.push([p[2] - (PLACAR[2] + 0.025), "frente do placar"]); }
      return out.reduce((m, x) => (x[0] < m[0] ? x : m)); }
    if (p[1] < 3.6) { if (s.lojas && p[2] > -18 && p[2] < 30) out.push([9.5 - p[0], "lojas (direita)"], [p[0] + 11.5, "lojas (esquerda)"]);
      if (p[0] > SEC.x0) out.push([p[2] - SEC.zf, "fachada da Secretaria"]); }
    else { out.push([-inBox(p, OFFICE.xa + 0.03, OFFICE.xb - 0.03, Y0 - 0.05, 2 * SEC.FL - 0.1, OFFICE.zb + 0.03, OFFICE.za - 0.03), "paredes do escritório"]);
      // mesa (cenario.py): tampo, painel da frente e os dois pés laterais; embaixo do tampo há vão para as pernas
      out.push([inBox(p, DSK[0] - 0.95, DSK[0] + 0.95, Y0 + 0.735, Y0 + 0.785, DSK[1] - 0.45, DSK[1] + 0.45), "tampo da mesa"]);
      out.push([inBox(p, DSK[0] - 0.9, DSK[0] + 0.9, Y0 + 0.2, Y0 + 0.7, DSK[1] - 0.415, DSK[1] - 0.385), "painel da mesa"]);
      for (const sx of [-1, 1]) out.push([inBox(p, DSK[0] + sx * 0.9 - 0.025, DSK[0] + sx * 0.9 + 0.025, Y0, Y0 + 0.74, DSK[1] - 0.43, DSK[1] + 0.43), "pé da mesa"]);
      if (!chair) out.push([inBox(p, DSK[0] - 0.35, DSK[0] + 0.15, Y0, Y0 + 1.2, DSK[1] + 0.45, DSK[1] + 1.1), "cadeira"]);
      else out.push([inBox(p, DSK[0] - 0.35, DSK[0] + 0.15, Y0, Y0 + 0.5, DSK[1] + 0.45, DSK[1] + 0.95), "cadeira (por baixo do assento)"], [inBox(p, DSK[0] - 0.35, DSK[0] + 0.15, Y0 + 0.55, Y0 + 1.2, DSK[1] + 1.02, DSK[1] + 1.12), "encosto da cadeira"]);
      out.push([inBox(p, OFFICE.box[0] - 0.4, OFFICE.box[0] + 0.5, Y0, Y0 + 1.0, OFFICE.box[1] - 1.05, OFFICE.box[1] + 0.3), "caixas de espinhos"]); }
    return out.reduce((m, x) => (x[0] < m[0] ? x : m)); };
  let bad = 0; const rows: string[] = [];
  for (const s of SHOTS) { const worst = new Map<string, { gap: number; F: number; what: string }>();
    for (let F = s.f0; F <= s.f1; F++) for (const a of castAt(F, s)) { const esp = !!stateAt(F, s).espinho;
      for (const t of sil(a, F)) { const part = t.part === "braço" && a.kind === "seat" && t.p[1] > 0.85 && t.p[2] < -0.4 ? "mão" : t.part;
        const [g, what] = a.kind === "seat" ? cabin(t.p, part, esp) : walls(t.p, s, F, a.kind === "chair"), key = a.name, cur = worst.get(key);
        if (!cur || g < cur.gap) worst.set(key, { gap: g, F, what: `${t.part} × ${what}` }); } }
    for (const [nm, w] of worst) { if (w.gap === Infinity) continue; const pass = w.gap >= -0.005; if (!pass) bad++;
      rows.push(`  ${s.id} ${nm.padEnd(10)} ${(w.gap * 100).toFixed(1).padStart(6)} cm (pior: ${w.what}, quadro ${w.F}) → ${pass ? "PASS" : "FAIL"}`); } }
  out.push(`REGRA 14 · corpo inteiro dentro do carro / sem atravessar parede (folga ≥ −0,5 cm): ${bad} falha(s)`, ...rows, ""); ok = ok && bad === 0; }
// dentro do carro, o que fica atrás do painel e do console não aparece (raio câmera → ponto contra caixas); no escritório, a mesa esconde o que fica atrás dela
const rayBox = (c: V3, p: V3, lo: V3, hi: V3) => { let t0 = 0, t1 = 0.97; for (let i = 0; i < 3; i++) { const d = p[i] - c[i]; if (Math.abs(d) < 1e-9) { if (c[i] < lo[i] || c[i] > hi[i]) return false; continue; }
  let a = (lo[i] - c[i]) / d, b = (hi[i] - c[i]) / d; if (a > b) [a, b] = [b, a]; t0 = Math.max(t0, a); t1 = Math.min(t1, b); if (t0 > t1) return false; } return true; };
const CAR_OCC: [V3, V3][] = [[[-0.83, 0.28, -1.4], [0.83, 1.05, -0.78]], [[-0.63, 0.95, -1.05], [-0.13, 1.12, -0.82]], [[-0.13, 0.28, -0.88], [0.13, 0.69, 0.03]], [[0.13, 0.48, -0.32], [0.63, 0.62, 0.18]]];
const hidden = (c: V3, p: V3) => CAR_OCC.some(([lo, hi]) => rayBox(c, p, lo, hi));
const behindDesk = (c: V3, p: V3) => rayBox(c, p, [OFFICE.desk[0] - 0.95, OFFICE.y0, OFFICE.desk[1] - 0.45], [OFFICE.desk[0] + 0.95, OFFICE.y0 + 0.785, OFFICE.desk[1] + 0.45]);
// ---------- regra 15: a legenda (faixa de baixo) nunca sobre rosto ou corpo de personagem, em nenhum quadro (cada camada do dissolve com a sua câmera) ----------
{ const proj = (c: { pos: V3; target: V3; fov: number }, p: V3) => { const f = new THREE.Vector3(...c.target).sub(new THREE.Vector3(...c.pos)).normalize(),
      r = new THREE.Vector3().crossVectors(f, new THREE.Vector3(0, 1, 0)).normalize(), u = new THREE.Vector3().crossVectors(r, f), q = new THREE.Vector3(...p).sub(new THREE.Vector3(...c.pos)),
      k = 960 / Math.tan((c.fov * Math.PI) / 360), z = q.dot(f); return z < 0.05 ? null : [540 + (k * q.dot(r)) / z, 960 - (k * q.dot(u)) / z]; };
  const M = 10, bad = new Map<string, { n: number; F: number; who: string; t: string; lift: number }>(); let total = 0;
  for (const ch of CHUNKS) { const b = captionBox(ch.t);
    for (let F = ch.f0; F <= ch.f1 && F < FRAMES; F++) for (const layer of [0, 1] as const) { const v = viewAt(F, layer); if (!v || (layer === 1 && v.alpha < 0.25)) continue;
      if (layer === 0 && v.alpha < 0.25) continue;
      const office = !!stateAt(F, v.shot).escritorio;
      let hit = "", lift = 0; for (const a of castAt(F, v.shot)) { const cc = a.kind === "seat" ? toCar(a.car!, v.cam.pos) : undefined;
        for (const t of silFn(a, F, v.cam.pos)) { if (cc && hidden(cc, t.p)) continue; if (office && behindDesk(v.cam.pos, t.p)) continue; const w = a.kind === "seat" ? carToWorld(a.car!, t.p) : t.p, q = proj(v.cam, w);
          if (q && q[0] > b.x0 - M && q[0] < b.x1 + M && q[1] > b.y0 - M) { lift = Math.max(lift, Math.min(1920, q[1]) - (b.y0 - M)); if (!hit && q[1] < b.y1 + M) hit = `${a.name} (${t.part})`; } } }
      if (!hit) lift = 0;
      if (hit) { total++; const k = v.shot.id, cur = bad.get(k); if (!cur) bad.set(k, { n: 1, F, who: hit, t: ch.t, lift }); else { cur.n++; cur.lift = Math.max(cur.lift, lift); } } } }
  const rows = [...bad].map(([k, w]) => `  ${k}: ${w.n} quadro(s), primeiro ${w.F} "${w.t}" sobre ${w.who}; falta subir ${w.lift.toFixed(0)} px → FAIL`);
  out.push(`REGRA 15 · legenda nunca sobre rosto ou corpo (caixa da legenda + ${M} px): ${total} quadro(s) com problema`, ...(rows.length ? rows : ["  todos os quadros com legenda → PASS"]), ""); ok = ok && total === 0; }
// REGRA 17 (Bruno, 19/12): no placar (s14, s15) o placar inteiro no quadro (os 4 cantos da moldura de 6,6 x 4,1 m), sem a árvore na frente
{ const proj = (c: { pos: V3; target: V3; fov: number }, p: V3) => { const f = new THREE.Vector3(...c.target).sub(new THREE.Vector3(...c.pos)).normalize(),
    r = new THREE.Vector3().crossVectors(f, new THREE.Vector3(0, 1, 0)).normalize(), u = new THREE.Vector3().crossVectors(r, f), q = new THREE.Vector3(...p).sub(new THREE.Vector3(...c.pos)),
    k = 960 / Math.tan((c.fov * Math.PI) / 360), z = q.dot(f); return z < 0.05 ? [-9999, -9999] : [540 + (k * q.dot(r)) / z, 960 - (k * q.dot(u)) / z]; };
  let bad = 0, first = -1, worst = 0;
  for (let F = 987; F <= 1220; F++) { const v = viewAt(F, 0)!; if (v.shot.id !== "s14" && v.shot.id !== "s15") continue; if (SWEEPS.some((w) => F > w.f0 && F <= w.f1)) continue;   // na viagem rápida (chicote) o placar passa
    for (const [dx, dy] of [[-3.3, -2.05], [3.3, -2.05], [-3.3, 2.05], [3.3, 2.05]]) { const q = proj(v.cam, [PLACAR[0] + dx, PLACAR[1] + dy, PLACAR[2]]);
      const o = Math.max(-q[0], q[0] - 1080, -q[1], q[1] - 1920); if (o > 0) { bad++; if (first < 0) first = F; worst = Math.max(worst, o); break; } } }
  out.push(`REGRA 17 · placar inteiro no quadro nos planos parados (s14, s15): ${bad} quadro(s) com canto fora${bad ? `, primeiro ${first}, pior ${worst.toFixed(0)} px → FAIL` : " → PASS"}`, ""); ok = ok && bad === 0; }
if (process.env.DBG) { const proj = (c: { pos: V3; target: V3; fov: number }, p: V3) => { const f = new THREE.Vector3(...c.target).sub(new THREE.Vector3(...c.pos)).normalize(),
    r = new THREE.Vector3().crossVectors(f, new THREE.Vector3(0, 1, 0)).normalize(), u = new THREE.Vector3().crossVectors(r, f), q = new THREE.Vector3(...p).sub(new THREE.Vector3(...c.pos)),
    k = 960 / Math.tan((c.fov * Math.PI) / 360), z = q.dot(f); return z < 0.05 ? null : [540 + (k * q.dot(r)) / z, 960 - (k * q.dot(u)) / z]; };
  for (const F of process.env.DBG.split(",").map(Number)) { const v = viewAt(F, 0)!; const rows: string[] = [];
    for (const a of castAt(F, v.shot)) { const xs: number[] = [], ys: number[] = [], low: number[] = []; let lowPart = "";
      const cc = a.kind === "seat" ? toCar(a.car!, v.cam.pos) : undefined, office = !!stateAt(F, v.shot).escritorio;
      for (const t of silFn(a, F, v.cam.pos)) { if (cc && hidden(cc, t.p)) continue; if (office && behindDesk(v.cam.pos, t.p)) continue; const w = a.kind === "seat" ? carToWorld(a.car!, t.p) : t.p, q = proj(v.cam, w); if (!q) continue; xs.push(q[0]); ys.push(q[1]); if (q[0] > 250 && q[0] < 830) { low.push(q[1]); if (q[1] >= Math.max(...low)) lowPart = t.part + "@" + t.p.map((x) => x.toFixed(2)).join(","); } }
      rows.push(`${a.name} x ${Math.min(...xs).toFixed(0)}..${Math.max(...xs).toFixed(0)} y ${Math.min(...ys).toFixed(0)}..${Math.max(...ys).toFixed(0)} (no meio: até ${low.length ? Math.max(...low).toFixed(0) : "-"} ${lowPart})`); }
    console.error(`DBG ${F} ${v.shot.id} cam ${v.cam.pos.map((x) => x.toFixed(2))} → ${v.cam.target.map((x) => x.toFixed(2))} fov ${v.cam.fov.toFixed(0)} | ${rows.join(" | ")}`); } }
console.log([...out, `RESULT: ${ok ? "PASS" : "FAIL"}`].join("\n"));
process.exit(ok ? 0 : 1);
export type { Shot };
