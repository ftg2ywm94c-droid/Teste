// Ferramenta de enquadramento: onde caem no quadro (x, y em 0..1) o rosto e o pé de cada personagem e pontos do cenário, num instante t,
// com a câmera do roteiro ou uma câmera de teste. uso: node tools/camara/projetar.mjs t [p0,p1,p2 a0,a1,a2 fov]
import * as R from '../../src/camara/roteiro.mjs';
const sub = (a, b) => a.map((v, i) => v - b[i]), dot = (a, b) => a.reduce((s, v, i) => s + v * b[i], 0), len = (a) => Math.hypot(...a);
const [t, P, A, F] = [+process.argv[2], process.argv[3], process.argv[4], process.argv[5]];
const c = P ? {p: P.split(',').map(Number), a: A.split(',').map(Number), fov: +F} : R.cam(t);
function pr(X) { const d = sub(X, c.p), fw = sub(c.a, c.p).map((v) => v / len(sub(c.a, c.p)));
  const rt = [-fw[2], 0, fw[0]].map((v, _, Q) => v / Math.hypot(Q[0], Q[2])), up = [rt[1] * fw[2] - rt[2] * fw[1], rt[2] * fw[0] - rt[0] * fw[2], rt[0] * fw[1] - rt[1] * fw[0]];
  const z = dot(d, fw); if (z <= 0.05) return 'atrás'; const th = Math.tan(c.fov * Math.PI / 360);
  return [0.5 + dot(d, rt) / (z * th * 1080 / 1920) / 2, 0.5 - dot(d, up) / (z * th) / 2].map((v) => +v.toFixed(2)); }
const Ra = R.rafael(t), Vi = R.rival(t);
console.log(JSON.stringify({t, cam: c, rafael: {pe: pr(Ra.pos), rosto: pr([Ra.pos[0], 1.4, Ra.pos[2]])}, rival: {pe: pr(Vi.pos), rosto: pr([Vi.pos[0], 1.4, Vi.pos[2]])},
  valvula: pr([1.91, 1.135, R.VZ]), sensor: pr([-0.55, 0, -0.75]), porta: pr([0, 1.09, -2.0]), bandeira: pr([1.9, 2.75, -2.97]), saida: pr([-0.9, 2.35, 3.4])}));
