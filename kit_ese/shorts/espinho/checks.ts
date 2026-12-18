// Espinho · CHECAGENS SEM RENDER (padrão do kit): a câmera do filme inteiro e os contatos de cada personagem em cada plano, quadro a quadro.
//   npx esbuild shorts/espinho/checks.ts --bundle --platform=node --outfile=out/checks_espinho.cjs --log-level=error && node out/checks_espinho.cjs
// Só mede e avisa. Saída 0 = tudo PASS.
import * as THREE from "three";
import { checkCamera } from "../../checkers/camera_check";
import { checkContacts, capsuleAir, plane, type P3, type Planted, type Touch, type Clear } from "../../checkers/contacts";
import { DIM, solvePose, type Pose3, type V3 } from "../../kit/character/skeleton";
import { SHOTS, HEIGHT, FRAMES, POLE, CONES, CHIEF_AT, SEDAN, SPORT, CUTS, SWEEPS, SEGS, segAnchor, dissolveOfSeg, toCar, camAt, carToWorld, cartAt, type CarPose, type Shot } from "./layout";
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
    if (a0.kind === "seat") for (const side of [1, -1] as const) touches.push({ name: `${s.id} ${nm}: mão ${side > 0 ? "R" : "L"} no volante`,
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
  // carro ↔ carro (as batidas param a 5 cm: o golpe é a estrela e a fumaça)
  s.cars.forEach((a, ia) => s.cars.forEach((b, ib) => { if (ib <= ia) return;
    clear.push({ name: `${s.id} ${a.model} ↔ ${b.model}`, air: (i) => boxGap(carBox(a.model, a.at(at(i))), carBox(b.model, b.at(at(i)))) }); }));
  if (s.place === "cidade") for (const c of s.cars) if (c.model !== "carro_seda_azul_int" || s.id !== "s10") clear.push({ name: `${s.id} ${c.model} ↔ cones`, air: (i) => capBox(statics.cones, carBox(c.model, c.at(at(i)))) });
  if (["s04", "s05", "s06"].includes(s.id)) clear.push({ name: `${s.id} chefe na calçada (rua B: |x| < 4,6)`, air: () => Math.abs(CHIEF_AT[0]) - 4.6 - 0.2 });
  if (!feet.length && !touches.length && !clear.length) { out.push(`CONTATOS ${s.id}: nada a medir (sem personagem e um carro só)`, ""); continue; }
  const con = checkContacts({ frames: n, feet, touches, clear });
  out.push(`CONTATOS ${s.id} (${names.join(", ") || "sem personagem"})`, ...con.lines, ""); ok = ok && con.pass;
}
console.log([...out, `RESULT: ${ok ? "PASS" : "FAIL"}`].join("\n"));
process.exit(ok ? 0 : 1);
export type { Shot };
