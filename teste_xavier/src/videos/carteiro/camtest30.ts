import { cam30, shotAt, SHOTS30, FPS, TOTAL30 } from "./f30";
const P = 0.05, A = 0.5, F = 0.3;   // limiares: m/s, graus/s, graus de fov/s
const dir = (c: any) => { const d = [0, 1, 2].map((i) => c.look[i] - c.pos[i]); const n = Math.hypot(...d); return d.map((x) => x / n); };
let moving = 0, run = 0, worst = { len: 0, end: 0 }; const rows: string[] = [];
const perShot = new Map<number, { m: number; n: number; minV: number }>();
for (let f = 0; f < TOTAL30; f++) {
  const t0 = f / FPS, t1 = (f + 1) / FPS, a = cam30(t0), b = cam30(Math.min(t1, (TOTAL30 - 0.001) / FPS));
  const cut = shotAt(t0) !== shotAt(t1);
  const v = Math.hypot(...[0, 1, 2].map((i) => b.pos[i] - a.pos[i])) * FPS;
  const da = dir(a), db = dir(b), ang = (Math.acos(Math.min(1, da[0] * db[0] + da[1] * db[1] + da[2] * db[2])) * 180) / Math.PI * FPS;
  const df = Math.abs(b.fov - a.fov) * FPS;
  const mv = cut || v > P || ang > A || df > F;
  if (mv) { moving++; run = 0; } else { run++; if (run > worst.len) worst = { len: run, end: f }; }
  const si = SHOTS30.indexOf(shotAt(t0)); const ps = perShot.get(si) ?? { m: 0, n: 0, minV: 1e9 }; ps.n++; if (mv) ps.m++; if (!cut) ps.minV = Math.min(ps.minV, v); perShot.set(si, ps);
}
console.log(`quadros: ${TOTAL30}  em movimento: ${moving} (${((100 * moving) / TOTAL30).toFixed(1)}%)`);
console.log(`maior trecho parado: ${worst.len} quadros (${(worst.len / FPS).toFixed(2)} s)${worst.len ? `, terminando em ${(worst.end / FPS).toFixed(2)} s` : ""}`);
for (const [si, ps] of perShot) { const s = SHOTS30[si]; console.log(`plano ${String(si + 1).padStart(2)} cena ${s.scene} ${s.a.toFixed(2)}-${s.b.toFixed(2)} s (${(s.b - s.a).toFixed(2)} s): ${((100 * ps.m) / ps.n).toFixed(0)}% em movimento, menor vel. ${ps.minV.toFixed(3)} m/s`); }
