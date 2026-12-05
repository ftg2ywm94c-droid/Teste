// Vídeo 27: quem está em cena, pelo tempo do vídeo. Só você, sentado ao volante do carro que anda (referencial do carro).
// As duas mãos vão até o aro do volante pelo raio da câmera até o plano do cartão (handPt, como no vídeo 26).
import { Outfit, Expr } from "./toon";
import { CamInfo, Stage, Who, person, lidAt, SU } from "./cast";
import { carToWorld, E, V3, WHEEL, SEAT_D, lookRightAt } from "./f27";

const o = (x: Outfit) => x;
const YOU_W: Who = { i: 2701, o: o({ jacket: "#5b6b4e", pants: "#2c2f38", boots: "#1d1b1e", hat: null, hair: "#2a1d16", skin: "#f3dcc4", collar: true }), okey: "voce27" };
export const CAST27 = (): Who[] => [YOU_W];

/** ponto 3D -> ponto no canvas do cartão em (x, y, z), pelo raio da câmera */
const handPt = (cam: CamInfo, x: number, y: number, z: number, P: V3, sc: number): [number, number] => {
  const yaw = Math.atan2(cam.pos.x - x, cam.pos.z - z), nx = Math.sin(yaw), nz = Math.cos(yaw);
  const dx = P[0] - cam.pos.x, dy = P[1] - cam.pos.y, dz = P[2] - cam.pos.z;
  const den = dx * nx + dz * nz, num = (x - cam.pos.x) * nx + (z - cam.pos.z) * nz, s = Math.abs(den) < 1e-6 ? 1 : num / den;
  const X = cam.pos.x + s * dx, Y = cam.pos.y + s * dy, Z = cam.pos.z + s * dz;
  const lx = (X - x) * Math.cos(yaw) - (Z - z) * Math.sin(yaw), ly = Y - y;
  return [Math.round(300 + lx / (SU * sc)), Math.round(975 - ly / (SU * sc))];
};

/** altura do assento acima do chão do carro (m) e a escala do cartão dentro do carro (cabeça de ~0,53 m) */
const SEAT_H = 0.22, SC = 0.72;

export const ep27 = (cam: CamInfo, t: number, out: Stage) => {
  const [x, y, z] = carToWorld(SEAT_D, t);
  const ex: Expr = t < E.uma ? "nervous" : t < E.muda ? "neutral" : t < E.passa ? "stern" : t < E.farois ? "nervous" : t < E.acende ? "stern"
    : t < E.A ? "shock" : "nervous";
  // as mãos no aro do volante (10 e 2 horas), em mundo
  const wl = carToWorld([WHEEL[0] - 0.15, WHEEL[1] + 0.08, WHEEL[2] + 0.03], t), wr = carToWorld([WHEEL[0] + 0.15, WHEEL[1] + 0.08, WHEEL[2] + 0.03], t);
  const pa = handPt(cam, x, y, z, wl, SC), pb = handPt(cam, x, y, z, wr, SC);
  // o lado R do desenho é o lado +x da câmera: põe cada mão no lado certo
  const ra = (wl[0] - x) * cam.right.x + (wl[2] - z) * cam.right.z, rb = (wr[0] - x) * cam.right.x + (wr[2] - z) * cam.right.z;
  const reach = ra > rb ? { reachR: pa, reachL: pb } : { reachR: pb, reachL: pa };
  // visto por trás (a câmera atrás do banco): a nuca, sem rosto
  const lz = cam.pos.z - carToWorld(SEAT_D, t)[2], lx = cam.pos.x - x, back = lz > 0.3 && lz > 0.8 * Math.abs(lx);
  out.places.push(person(cam, YOU_W, x, y, z, { side: false, mirror: false },
    { mode: "sit", seatH: Math.round(SEAT_H / (SU * SC)), expr: ex, blink: lidAt(t, YOU_W.i), look: lookRightAt(t), back, ...reach }, {}, SC));
};
