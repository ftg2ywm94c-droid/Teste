// Vídeo 28: quem está em cena, pelo tempo do vídeo. Você (o mesmo personagem dos vídeos anteriores, de jaqueta verde) e os
// colegas de turno no patamar seco; três deles (Ananenko, Bespalov e Baranov) levantam a mão e descem para a água com as
// lanternas. Na água, o cartão é cortado pela superfície (a água no joelho esconde as canelas).
import { Outfit, Expr } from "./toon";
import { CamInfo, Stage, Who, person, lidAt, viewOf, blob } from "./cast";
import { E, MATES, youHandAt, matesHandAt, threeAt, torchAim, LAND, youAt } from "./f28";

const o = (x: Outfit) => x;
const YOU_W: Who = { i: 2701, o: o({ jacket: "#5b6b4e", pants: "#2c2f38", boots: "#1d1b1e", hat: null, hair: "#2a1d16", skin: "#f3dcc4", collar: true }), okey: "voce28" };
/** o uniforme branco dos operadores e o gorro branco */
const WORK = (skin: string, moustache?: string): Outfit => ({ jacket: "#d9ddd6", pants: "#c9cec6", boots: "#2a2a2c", hat: "cap", cap: "#eceee8", skin, moustache });
const MATE_W: Who[] = [
  { i: 2801, o: o(WORK("#f1d6bc")), okey: "ananenko" },
  { i: 2802, o: o(WORK("#ecceb0", "#5a3b2a")), okey: "bespalov" },
  { i: 2803, o: o(WORK("#f3dcc4")), okey: "baranov" },
  { i: 2804, o: o({ ...WORK("#e9c9a8"), jacket: "#4f6272", pants: "#3a4652" }), okey: "colega" },
];
export const CAST28 = (): Who[] => [YOU_W, ...MATE_W];

const SC = 0.86;

export const ep28 = (cam: CamInfo, t: number, out: Stage) => {
  // ---- você: o fio da câmera (chega pelo pátio, desce até o patamar, escolhe, sobe e sai pela porta) ----
  {
    const st = youAt(t), [x, y, z] = st.p;
    const hand = youHandAt(t);
    const ex: Expr = t < E.precisam ? "nervous" : t < E.A ? "nervous" : t < E.B ? "stern" : t < E.tres ? "nervous" : t < E.mentira ? "shock" : "stern";
    if (st.walk) {
      const v = viewOf(cam, x, z, st.dir[0], st.dir[2]);
      out.places.push(person(cam, YOU_W, x, y, z, v.side ? { side: true, mirror: v.mirror } : { side: false, mirror: false },
        { mode: "stroll", phase: st.phase, expr: ex, blink: lidAt(t, YOU_W.i) }, { mode: "march", phase: st.phase, expr: ex, blink: lidAt(t, YOU_W.i), stride: 0.7 * v.fs }, SC));
    } else if (t > 14.6 && t < 24.8) {
      // na grade, olhando a água (de perfil, de costas para o grupo): a câmera olha junto, por trás
      const fx = t < 16.6 || t > 22.4 ? -0.3 : 0.5, mirror = fx * cam.right.x + -1 * cam.right.z < 0;   // olha para a piscina (esq.) ou para as válvulas (dir.)
      out.places.push(person(cam, YOU_W, x, y, z, { side: true, mirror }, {}, { mode: "stand", expr: ex, blink: lidAt(t, YOU_W.i) }, SC));
    } else {
      out.places.push(person(cam, YOU_W, x, y, z, { side: false, mirror: false },
        { mode: "stand", expr: ex, blink: lidAt(t, YOU_W.i), ...(hand > 0.02 ? { wave: hand } : {}) }, {}, SC));
    }
    blob(out, x, y, z, SC);
  }
  // ---- os colegas: os três voluntários (andam para a água) e o quarto, que fica ----
  MATE_W.forEach((w, i) => {
    if (i < 3) {
      const st = threeAt(i, t);
      if (t > 52) return;
      const [x, y, z] = st.p;
      const hand = matesHandAt(i, t);
      const ex: Expr = t < E.levantaram ? "nervous" : t < E.com ? "stern" : t < E.abriram + 0.6 ? "stern" : "relief";
      if (st.walk) {
        const nx = threeAt(i, t + 0.1).p, dx = nx[0] - x, dz = nx[2] - z, v = viewOf(cam, x, z, dx, dz);
        const aim = torchAim(i, t);
        out.places.push(person(cam, w, x, y, z, v.side ? { side: true, mirror: v.mirror } : { side: false, mirror: false },
          { mode: "stroll", phase: st.phase, expr: ex, blink: lidAt(t, w.i) }, { mode: "march", phase: st.phase, expr: ex, blink: lidAt(t, w.i), stride: 0.7 * v.fs }, SC));
        void aim;
      } else {
        out.places.push(person(cam, w, x, y, z, { side: false, mirror: false },
          { mode: "stand", expr: ex, blink: lidAt(t, w.i), ...(hand > 0.02 ? { wave: hand } : {}) }, {}, SC));
      }
      if (y > LAND.y - 0.1) blob(out, x, y, z, SC);
    } else if (t < 46) {
      const [x, y, z] = MATES[i];
      out.places.push(person(cam, w, x, y, z, { side: false, mirror: false }, { mode: "stand", expr: "nervous", blink: lidAt(t, w.i), look: -0.5 }, {}, SC));
      blob(out, x, y, z, SC);
    }
  });
};
