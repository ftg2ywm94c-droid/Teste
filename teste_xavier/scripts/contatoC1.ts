// Teste automático de penetração da calibração C1 (NÃO POSTAR) — regra permanente de física de contato, CLAUDE.md §15.
// Os cartões saem do PRÓPRIO elenco (castC.epC → place → contato.cardPose), então o teste mede exatamente o que é renderizado.
// A silhueta (cabeça, tronco, braços, pernas, pés, contorno) vem de contato.silhouette. Obstáculos = as caixas dos modelos
// do worldC/carC: carros (casco, porta aberta, e por dentro banco, encosto, painel, console, volante, espinho, teto),
// fachadas, calçada/meio-fio, postes, o placar, a mesa/cadeiras/paredes da sala, a bancada/paredes/carro da oficina, a moto.
// Uso: npx esbuild scripts/contatoC1.ts --bundle --platform=node --outfile=<tmp>/c.js && node <tmp>/c.js [relatorio.md]
import * as THREE from "three";
import { writeFileSync } from "fs";
import {
  TOTALC, FPS, SETS, shotAt, camLocal, rollAt, driveAt, CURB, WALK_Y, FACADE, BOARD, BOARD_S, HERO_CAR_R, TRAFFIC, trafficAt, taxiAt, motoAt,
  TABLE, MEET, CAR_O, BENCH_O, STEER, STEER_TILT, SPIKE_L, spikeOn, type SetId,
} from "../src/videos/calib/fC";
import { epC, type PlaceC } from "../src/videos/calib/castC";
import { silhouette, toLocal, groundAt } from "../src/videos/calib/contato";
import { stageSetup, type Stage } from "../src/videos/calib/cast";

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
type Obb = { name: string; inv: THREE.Matrix4; h: THREE.Vector3; car?: number };
type Cyl = { name: string; x: number; z: number; r: number; y0: number; y1: number };
type Special = (p: THREE.Vector3) => [string, number] | null;
const M = (x: number, y: number, z: number, ry = 0, rx = 0) => { const o = new THREE.Object3D(); o.rotation.order = "YXZ"; o.position.set(x, y, z); o.rotation.set(rx, ry, 0); o.updateMatrixWorld(); return o.matrixWorld.clone(); };
const box = (name: string, mw: THREE.Matrix4, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number, car?: number): Obb => {
  const m = mw.clone().multiply(new THREE.Matrix4().makeTranslation((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2));
  return { name, inv: m.invert(), h: V((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2), car };
};
const penObb = (b: Obb, p: THREE.Vector3) => { const l = p.clone().applyMatrix4(b.inv); return Math.min(b.h.x - Math.abs(l.x), b.h.y - Math.abs(l.y), b.h.z - Math.abs(l.z)); };
const penCyl = (c: Cyl, p: THREE.Vector3) => (p.y < c.y0 || p.y > c.y1 ? -1 : c.r - Math.hypot(p.x - c.x, p.z - c.z));
const ID = new THREE.Matrix4();

// ---------------- carros (carC: frente em −z, motorista em x = −0,4) ----------------
let carId = 0;
type CarObs = { id: number; p: [number, number, number]; yaw: number; obb: Obb[]; inner: Obb[]; special: Special[] };
const car = (tag: string, p: [number, number, number], yaw: number, door: boolean, spike: boolean): CarObs => {
  const id = ++carId, mw = M(p[0], p[1], p[2], yaw), obb: Obb[] = [], inner: Obb[] = [], special: Special[] = [];
  // casco por fora: a parte de baixo (até a linha da janela) e a cabine; para quem está dentro ele é oco (paredes finas)
  obb.push(box(`${tag} (lataria)`, mw, -0.92, 0.92, 0.3, 0.98, -2.25, 2.2, id), box(`${tag} (cabine)`, mw, -0.84, 0.84, 0.98, 1.42, -1.0, 1.25, id));
  if (door) obb.push(box(`${tag} (porta aberta)`, mw.clone().multiply(M(-0.93, 0, -0.92, -1.15)), -0.05, 0, 0.34, 0.96, 0, 1.52, id));
  // por dentro (vale para quem está sentado nele)
  inner.push(box(`${tag} (assoalho)`, mw, -0.86, 0.86, 0.2, 0.32, -1.05, 1.9, id), box(`${tag} (painel)`, mw, -0.86, 0.86, 0.62, 0.98, -1.08, -0.66, id),
    box(`${tag} (console)`, mw, -0.12, 0.12, 0.32, 0.62, -0.66, 0.55, id), box(`${tag} (teto)`, mw, -0.88, 0.88, 1.38, 2.5, -0.9, 1.9, id),
    box(`${tag} (porta por dentro)`, mw, -0.98, -0.86, 0.32, 1.38, -0.9, 0.7, id), box(`${tag} (porta direita por dentro)`, mw, 0.86, 0.98, 0.32, 1.38, -0.9, 1.9, id));
  for (const x of [-0.4, 0.4]) {
    inner.push(box(`${tag} (almofada do banco)`, mw, x - 0.24, x + 0.24, 0.32, 0.5, 0.22, 0.78, id));
    inner.push(box(`${tag} (encosto)`, mw.clone().multiply(M(0, 0, 0.72, 0, 0.2)), x - 0.25, x + 0.25, 0.5, 1.1, 0, 0.14, id));
  }
  // volante: disco de raio 0,2 e 4 cm de espessura no plano inclinado; o espinho: cone de 16 cm (raio 3 cm na base)
  const n = V(0, Math.sin(STEER_TILT), Math.cos(STEER_TILT)).applyAxisAngle(V(0, 1, 0), yaw), c = V(...STEER).applyAxisAngle(V(0, 1, 0), yaw).add(V(...p));
  special.push((q) => { const d = q.clone().sub(c), a = d.dot(n), r = d.clone().addScaledVector(n, -a).length(); return Math.abs(a) < 0.02 && r < 0.2 ? [`${tag} (volante)`, Math.min(0.02 - Math.abs(a), 0.2 - r)] : null; });
  if (spike) special.push((q) => { const d = q.clone().sub(c), a = d.dot(n); if (a < 0 || a > SPIKE_L) return null; const rr = 0.03 * (1 - a / SPIKE_L), r = d.clone().addScaledVector(n, -a).length(); return r < rr ? [`${tag} (espinho)`, rr - r] : null; });
  return { id, p, yaw, obb, inner, special };
};

// ---------------- cenários ----------------
const streetFixed = (() => {
  const obb: Obb[] = [], cyl: Cyl[] = [];
  for (const s of [-1, 1]) obb.push(box("fachada", ID, s > 0 ? FACADE : -FACADE - 9, s > 0 ? FACADE + 9 : -FACADE, -1, 14, -40, 38));
  for (let z = -55; z <= 55; z += 22) cyl.push({ name: "poste", x: 4.45, z, r: 0.16, y0: -1, y1: 9 });
  cyl.push({ name: "orelhão", x: 4.75, z: 18.5, r: 0.55, y0: 1.0, y1: 2.2 }, { name: "pé do orelhão", x: 5.05, z: 18.5, r: 0.05, y0: -1, y1: 2 });
  for (const [x, z] of [[4.35, -1.6], [4.35, 15.5], [-4.35, 12.0]]) cyl.push({ name: "poste de placa", x, z, r: 0.04, y0: -1, y1: 3 });
  cyl.push({ name: "mastro", x: FACADE - 1.2, z: -14.5, r: 0.05, y0: -1, y1: 7 }, { name: "coluna da delegacia", x: FACADE - 0.5, z: -12.6, r: 0.18, y0: -1, y1: 4 }, { name: "coluna da delegacia", x: FACADE - 0.5, z: -10.2, r: 0.18, y0: -1, y1: 4 });
  cyl.push({ name: "mesinha da padaria", x: 7.0, z: 8.6, r: 0.35, y0: 0.1, y1: 0.9 });
  // o placar (worldC: grupo em BOARD girado −π/2: local (x, z) → mundo (BOARD.x − z, BOARD.z + x))
  for (const x of [-1.3, 1.3]) cyl.push({ name: "poste do placar", x: BOARD[0] + 0.12, z: BOARD[2] + x, r: 0.07, y0: -1, y1: 3.2 });
  obb.push(box("placar", ID, BOARD[0], BOARD[0] + 0.1, BOARD[1] + BOARD_S.base - 0.1, BOARD[1] + BOARD_S.base + BOARD_S.h + 0.1, BOARD[2] - BOARD_S.w / 2 - 0.1, BOARD[2] + BOARD_S.w / 2 + 0.1));
  return { obb, cyl };
})();
const room = (() => {
  const o = SETS.M, mw = M(o[0], 0, o[2]), obb: Obb[] = [];
  obb.push(box("tampo da mesa", mw, TABLE.x0, TABLE.x1, TABLE.h - 0.05, TABLE.h, TABLE.z0, TABLE.z1));
  for (const [x, z] of [[TABLE.x0 + 0.1, TABLE.z0 + 0.1], [TABLE.x1 - 0.1, TABLE.z0 + 0.1], [TABLE.x0 + 0.1, TABLE.z1 - 0.1], [TABLE.x1 - 0.1, TABLE.z1 - 0.1]]) obb.push(box("perna da mesa", mw, x - 0.04, x + 0.04, 0, TABLE.h - 0.05, z - 0.04, z + 0.04));
  obb.push(box("parede", mw, -3.6, -3.0, -1, 4, -3.6, 3.6), box("parede", mw, 3.0, 3.6, -1, 4, -3.6, 3.6), box("parede", mw, -3.6, 3.6, -1, 4, -3.6, -3.0), box("parede", mw, -3.6, 3.6, -1, 4, 3.0, 3.6));
  MEET.forEach((m, k) => { const cm = M(o[0] + m.p[0], 0, o[2] + m.p[2], k === 3 ? Math.PI / 2 : 0);
    obb.push(box("almofada da cadeira", cm, -0.24, 0.24, 0.42, 0.48, -0.2, 0.26), box("encosto da cadeira", cm, -0.24, 0.24, 0.48, 1.0, 0.22, 0.28)); });
  return obb;
})();
const shop = (() => {
  const o = SETS.O, mw = M(o[0], 0, o[2]), obb: Obb[] = [];
  obb.push(box("bancada", mw, BENCH_O.x0, BENCH_O.x1, BENCH_O.h - 0.06, BENCH_O.h, BENCH_O.z0, BENCH_O.z1), box("caixas na bancada", mw, 3.25, 3.75, BENCH_O.h, BENCH_O.h + 0.8, -1.9, -1.3));
  obb.push(box("parede", mw, -5.6, -5.0, -1, 5, -5.6, 5.6), box("parede", mw, 5.0, 5.6, -1, 5, -5.6, 5.6), box("parede", mw, -5.6, 5.6, -1, 5, -5.6, -5.0), box("pneus", mw, -4.75, -3.85, 0, 0.9, -4.55, -3.65));
  return obb;
})();

const camAt = (t: number) => {
  const sh = shotAt(t), set = sh.set === "F" ? "R" : sh.set, c = camLocal(t);
  let pos = V(...c.pos), look = V(...c.look);
  if (sh.inCar) { const d = driveAt(t), cy = Math.cos(d.yaw), sy = Math.sin(d.yaw), L = (q: THREE.Vector3) => V(d.p[0] + q.x * cy + q.z * sy, d.p[1] + q.y, d.p[2] - q.x * sy + q.z * cy); pos = L(pos); look = L(look);
    const bump = 0.004 * Math.sin(t * 13) + 0.003 * Math.sin(t * 7.3); pos.y += bump; look.y += bump; }
  else { const o = SETS[set as SetId]; pos.add(V(...o)); look.add(V(...o)); }
  const cam = new THREE.PerspectiveCamera(c.fov, 9 / 16, 0.02, 1500); cam.position.copy(pos); cam.up.set(0, 1, 0); cam.lookAt(look); cam.rotateZ(rollAt(t)); cam.updateMatrixWorld();
  return { cam, set: set as SetId, sh, right: V().setFromMatrixColumn(cam.matrixWorld, 0) };
};

const carsAt = (t: number, set: SetId, name: string, inCar: boolean): CarObs[] => {
  const out: CarObs[] = [];
  if (set === "R") {
    if (name.startsWith("A") || name.startsWith("F")) out.push(car("carro do gancho", HERO_CAR_R as [number, number, number], 0, true, spikeOn(t)));
    if (inCar) { const d = driveAt(t); out.push(car("carro do motorista", d.p as [number, number, number], d.yaw, false, name !== "G3_oculos")); }
    if (name.startsWith("E")) { TRAFFIC.forEach((c, k) => out.push(car(`carro ${k + 1} do trânsito`, trafficAt(k, t) as [number, number, number], c.v > 0 ? 0 : Math.PI, false, true))); out.push(car("táxi", taxiAt(t) as [number, number, number], 0, false, true)); }
    [-12, 8.5, 26].forEach((z, k) => out.push(car(`carro estacionado ${k + 1}`, [-2.95, 0, z], Math.PI, false, true)));
  }
  if (set === "O") out.push(car("carro da oficina", [SETS.O[0] + CAR_O[0], 0, SETS.O[2] + CAR_O[2]], 0, true, name !== "C1_caixa" && name !== "G1_tirar"));
  return out;
};

// ---------------- varredura ----------------
type Hit = { t: number; f: number; who: string; what: string; depth: number };
const hits: Hit[] = [], feetLog: Hit[] = [];
const CLEAR = 0.02;
let maxAny = { d: 0, t: 0, who: "", what: "" };
const track = (d: number, t: number, who: string, what: string) => { if (d > maxAny.d) maxAny = { d, t, who, what }; };
type Card = { who: string; pts: THREE.Vector3[]; feet: THREE.Vector3[]; n: THREE.Vector3; o: THREE.Vector3; mode: string; sit: boolean; noGround: boolean; set: SetId };
const cardCross = (a: Card, b: Card): number => {
  const sa = b.pts.map((p) => p.clone().sub(a.o).dot(a.n)), pos = sa.filter((d) => d > 0.005).length, neg = sa.filter((d) => d < -0.005).length;
  if (!pos || !neg) return 0;
  let any = false;
  b.pts.forEach((p, i) => { if (!any && Math.abs(sa[i]) < 0.03) for (const q of a.pts) if (p.distanceTo(q) < 0.03) { any = true; break; } });
  return any ? Math.min(Math.max(...sa), -Math.min(...sa)) : 0;
};
const NAMES: Record<string, string> = { delC: "delegado", mecC: "mecânico", motC: "motorista", velhaC: "velhinha", motoC: "entregador", taxistaC: "taxista" };
const nice = (k: string) => NAMES[k] ?? k.replace(/^ruaC_(\d)/, (_, d) => `figurante ${+d + 1}`).replace(/^colC_(\d)/, (_, d) => `colega ${+d + 1}`).replace(/^trafC_(\d)/, (_, d) => `motorista ${+d + 1} do trânsito`).replace(/^pedC_(\d)/, (_, d) => `pedestre ${+d + 1}`).replace(/^pedF_(\d)/, (_, d) => `pedestre F${+d + 1}`);

for (let f = 0; f < TOTALC; f++) {
  const t = f / FPS, { cam, set, sh, right } = camAt(t), camInfo = { pos: cam.position, right, sun: V(-0.62, 0.6, 0.5) };
  stageSetup("golden", camInfo);
  const st: Stage = { places: [], fx: [] };
  epC(camInfo, t, set, st, t);
  const cars = carsAt(t, set, sh.name, !!sh.inCar);
  const cards: Card[] = [];
  for (const p0 of st.places) {
    const p = p0 as PlaceC; if (!p.cp || !p.q) continue;
    const cp = p.cp, sc = p.scale ?? 1, m = new THREE.Object3D(); m.rotation.order = "YXZ"; m.position.set(p.x, p.y, p.z);
    m.rotation.set(0, cp.yaw, cp.roll); m.scale.set(sc, sc, sc); m.updateMatrixWorld();
    const sil = silhouette({ ...p.q, tilt: cp.tilt }, 1, !!p.long), tw = (q: [number, number]) => { const [x, y] = toLocal(q); return V(x, y, 0).applyMatrix4(m.matrixWorld); };
    cards.push({ who: nice(p.whoName ?? "?"), pts: sil.body.map(tw), feet: sil.feet.map(tw), n: V(0, 0, 1).applyQuaternion(m.quaternion), o: m.position.clone(), mode: p.q.mode, sit: p.q.mode === "sit", noGround: !!p.q.noGround, set });
  }
  const fixed: { obb: Obb[]; cyl: Cyl[] } = set === "R" ? streetFixed : { obb: set === "M" ? room : shop, cyl: [] };
  for (const c of cards) {
    // dentro de qual carro (sentado a menos de 1,2 m do centro do banco do motorista): esse carro vira oco para ele
    const mine = c.sit ? cars.filter((k) => Math.hypot(c.o.x - k.p[0], c.o.z - k.p[2]) < 2.0).sort((a, b) => Math.hypot(c.o.x - a.p[0], c.o.z - a.p[2]) - Math.hypot(c.o.x - b.p[0], c.o.z - b.p[2]))[0] : undefined;
    const isMoto = c.who === "entregador";
    const obbs: Obb[] = [...fixed.obb], cyls = fixed.cyl, sps: Special[] = [];
    for (const k of cars) { if (k === mine) { obbs.push(...k.inner); sps.push(...k.special); } else obbs.push(...k.obb); }
    if (set === "R" && !isMoto) { const mp = motoAt(t); if (sh.name.startsWith("E")) obbs.push(box("moto", ID, mp[0] - 0.18, mp[0] + 0.18, 0.05, 1.25, mp[2] - 0.95, mp[2] + 0.95)); }
    if (!mine && !isMoto) sps.push((q) => { const g = set === "R" ? groundAt("R", q.x, q.z) : 0; return q.y < g - 0.0 ? [set === "R" ? (Math.abs(q.x) >= CURB ? "calçada/meio-fio" : "asfalto") : "piso", g - q.y] : null; });
    let worst: Hit | null = null;
    const test = (p: THREE.Vector3, foot: boolean) => {
      for (const b of obbs) { const d = penObb(b, p); track(d, t, c.who, b.name); if (d > CLEAR && (!worst || d > worst.depth)) worst = { t, f, who: c.who, what: b.name + (foot ? " (pé)" : ""), depth: d }; }
      for (const y of cyls) { const d = penCyl(y, p); track(d, t, c.who, y.name); if (d > CLEAR && (!worst || d > worst.depth)) worst = { t, f, who: c.who, what: y.name + (foot ? " (pé)" : ""), depth: d }; }
      for (const sp of sps) { const r = sp(p); if (r) { track(r[1], t, c.who, r[0]); if (r[1] > CLEAR && (!worst || r[1] > worst.depth)) worst = { t, f, who: c.who, what: r[0] + (foot ? " (pé)" : ""), depth: r[1] }; } }
    };
    for (const p of c.pts) test(p, false);
    for (const p of c.feet) test(p, true);
    if (worst) hits.push(worst);
    if ((c.mode === "stand" || c.mode === "walk") && !c.noGround) {
      const gap = Math.min(...c.feet.map((p) => p.y - (set === "R" ? groundAt("R", p.x, p.z) : 0)));
      if (gap > CLEAR) feetLog.push({ t, f, who: c.who, what: "pé no ar", depth: gap });
    }
  }
  for (let i = 0; i < cards.length; i++) for (let j = 0; j < cards.length; j++) if (i !== j) { const d = cardCross(cards[i], cards[j]); if (d > CLEAR) hits.push({ t, f, who: cards[j].who, what: `${cards[i].who} (cartões se cruzando)`, depth: d }); }
}
// ---------------- relatório ----------------
const all = [...hits, ...feetLog], groups = new Map<string, Hit[]>();
for (const h of all) { const k = `${h.who} × ${h.what}`; if (!groups.has(k)) groups.set(k, []); groups.get(k)!.push(h); }
const worst = all.reduce<Hit | null>((m, h) => (!m || h.depth > m.depth ? h : m), null);
const lines = [`# C1 (NÃO POSTAR) — teste automático de penetração (${new Date().toISOString().slice(0, 10)})`, "",
  `Quadros testados: ${TOTALC} (30 fps). Reprova: qualquer penetração acima de 2 cm (e pé que deveria estar no chão a mais de 2 cm dele).`, "",
  `Maior penetração medida em todo o vídeo (qualquer valor, mesmo abaixo do limite): **${(maxAny.d * 100).toFixed(1)} cm aos ${maxAny.t.toFixed(2)} s** (${maxAny.who || "—"} × ${maxAny.what || "—"}).`, "",
  worst ? `**Acima do limite de 2 cm: ${(worst.depth * 100).toFixed(1)} cm aos ${worst.t.toFixed(2)} s (quadro ${worst.f}) — ${worst.who} × ${worst.what}.**` : "**Acima do limite de 2 cm: nada. Nenhum contato atravessando, nenhum pé no ar.**", ""];
if (groups.size) {
  lines.push("| quem | contra o quê | quadros | de | até | maior (cm) | no segundo |", "|---|---|---|---|---|---|---|");
  for (const [k, v] of [...groups.entries()].sort((a, b) => Math.max(...b[1].map((h) => h.depth)) - Math.max(...a[1].map((h) => h.depth)))) {
    const w = v.reduce((m, h) => (h.depth > m.depth ? h : m)), [who, what] = k.split(" × ");
    lines.push(`| ${who} | ${what} | ${v.length} | ${v[0].t.toFixed(2)} s | ${v[v.length - 1].t.toFixed(2)} s | ${(w.depth * 100).toFixed(1)} | ${w.t.toFixed(2)} s |`);
  }
}
const out = lines.join("\n") + "\n";
process.stdout.write(out);
if (process.argv[2]) writeFileSync(process.argv[2], out);
process.exit(groups.size ? 1 : 0);
