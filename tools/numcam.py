"""Câmera numérica do E se? (regra do Bruno, 23/12/2026).

A câmera é um estado contínuo (olho, alvo, escala) somado por MOVIMENTOS que se sobrepõem. Cada movimento tem:
hora de CHEGADA (a palavra da narração), duração, curva nomeada, deslocamento do olho e do alvo (m) e razão de
escala. Escala = zoom pela lente: tan(fov/2) = tan(fov0/2) / escala. Como os movimentos se somam, o próximo começa
antes de o anterior terminar e a velocidade nunca cai a zero entre beats.

Curvas (cubic-bezier, como no CSS):
  pico         (0.825, 0, 0.15, 1)  mudar de enquadramento/escala
  pico_suave   (0.695, 0, 0.29, 1)  empurrão de câmera
  freio_longo  (0.35, 0, 0, 1)      entrada de objeto/personagem
Movimento linear é recusado (regra 7).

Uso numa história:
    from numcam import Cam, Move
    cam = Cam(eye0, aim0, fov0=46)
    cam.add(Move("b1_desliza", arrive=2.1, dur=2.4, curve="pico", eye=(4, 0, 0), aim=(3, 0, 0), scale=1.10, beat="b1"))
    SHOTS = cam.shots([("b1", 0.0), ("b2", 3.1), ...], end=60.2, light="golden", shadow=...)
    CAM_PLAN = cam.plan()       # o check_camspeed lista isso no relatório
"""

from dataclasses import dataclass, field
from math import atan, degrees, log, radians, tan

import numpy as np

CURVES = {
    "pico": (0.825, 0.0, 0.15, 1.0),
    "pico_suave": (0.695, 0.0, 0.29, 1.0),
    "freio_longo": (0.35, 0.0, 0.0, 1.0),
}


def bezier(curve, u):
    """y(x) de uma cubic-bezier (0,0)-(x1,y1)-(x2,y2)-(1,1), vetorizado; x por bisseção (monótono)."""
    x1, y1, x2, y2 = CURVES[curve]
    u = np.clip(np.asarray(u, float), 0.0, 1.0)
    lo, hi = np.zeros_like(u), np.ones_like(u)
    for _ in range(40):
        s = (lo + hi) / 2
        x = 3 * (1 - s) ** 2 * s * x1 + 3 * (1 - s) * s * s * x2 + s ** 3
        lo, hi = np.where(x < u, s, lo), np.where(x < u, hi, s)
    s = (lo + hi) / 2
    return 3 * (1 - s) ** 2 * s * y1 + 3 * (1 - s) * s * s * y2 + s ** 3


@dataclass
class Move:
    name: str
    arrive: float          # hora de chegada (palavra da narração)
    dur: float             # duração; o começo é arrive - dur
    curve: str
    eye: tuple = (0.0, 0.0, 0.0)
    aim: tuple = (0.0, 0.0, 0.0)
    scale: float = 1.0     # razão de escala do movimento (1,10 = aproxima 10 %)
    beat: str = ""
    word: str = ""         # palavra em que chega (relatório)
    drift: bool = False    # camada de deriva (regra 2)
    parallel: bool = False # impacto somado por cima (fora da corrente)
    abs_eye: tuple = None  # pose absoluta pedida (resolvida em resolve(): absorve a deriva acumulada)
    abs_aim: tuple = None
    abs_scale: float = None

    def __post_init__(self):
        if self.curve not in CURVES:
            raise ValueError(f"{self.name}: curva '{self.curve}' não é Pico, Pico suave nem Freio longo (linear é proibido)")
        if self.dur <= 0:
            raise ValueError(f"{self.name}: duração deve ser > 0")

    @property
    def start(self):
        return self.arrive - self.dur

    def e(self, t):
        return bezier(self.curve, (np.asarray(t, float) - self.start) / self.dur)


@dataclass
class Cam:
    eye0: tuple
    aim0: tuple
    fov0: float = 46.0
    moves: list = field(default_factory=list)

    def add(self, mv):
        self.moves.append(mv)
        return mv

    def target(self):
        """Estado final planejado (todos os movimentos já somados): olho, alvo, escala."""
        eye, aim = np.asarray(self.eye0, float).copy(), np.asarray(self.aim0, float).copy()
        s = 1.0
        for mv in self.moves:
            eye += np.asarray(mv.eye, float)
            aim += np.asarray(mv.aim, float)
            s *= mv.scale
        return eye, aim, s

    def go(self, name, arrive, dur, curve, eye=None, aim=None, scale=None, beat="", word="", parallel=False):
        """Movimento até uma pose ABSOLUTA (olho, alvo, escala absoluta), a partir do estado final planejado."""
        mv = self.add(Move(name, arrive, dur, curve, beat=beat, word=word, parallel=parallel,
                           abs_eye=None if eye is None else tuple(map(float, eye)),
                           abs_aim=None if aim is None else tuple(map(float, aim)), abs_scale=scale))
        self.resolve()
        return mv

    def resolve(self):
        """Em ordem de chegada, cada movimento com pose absoluta vira o deslocamento que leva do estado acumulado até
        ela: a deriva de um beat nunca empurra o enquadramento seguinte para fora do planejado."""
        eye, aim, s = np.asarray(self.eye0, float).copy(), np.asarray(self.aim0, float).copy(), 1.0
        for mv in sorted(self.moves, key=lambda m: m.arrive):
            if mv.abs_eye is not None:
                mv.eye = tuple(np.asarray(mv.abs_eye) - eye)
            if mv.abs_aim is not None:
                mv.aim = tuple(np.asarray(mv.abs_aim) - aim)
            if mv.abs_scale is not None:
                mv.scale = mv.abs_scale / s
            eye += np.asarray(mv.eye, float)
            aim += np.asarray(mv.aim, float)
            s *= mv.scale

    def drift(self, name, arrive, dur, ratio=1.10, eye=(0, 0, 0), beat="", word=""):
        """Deriva mínima do beat (regra 2): escala x1,08–1,12 com Pico suave, mais um deslize pequeno do olho."""
        return self.add(Move(name, arrive, dur, "pico_suave", tuple(eye), (0, 0, 0), ratio, beat, word, drift=True))

    def chain(self, overlap=1.0, layer_overlap=1.0):
        """Regras 3 e 4: mantém a hora de CHEGADA de cada movimento e adianta só o começo, para que cada um comece
        `overlap` s (0,3–1,3) antes de o anterior terminar. Movimentos de enquadramento formam uma corrente; as derivas
        (camada de baixo) formam outra, cada uma do fim da anterior menos `layer_overlap` até a sua chegada.
        Movimentos marcados com beat terminando em '!' (impacto em paralelo) ficam fora das correntes."""
        assert 0.3 <= overlap <= 1.3 and 0.3 <= layer_overlap <= 1.3
        for drift_layer in (False, True):
            ms = sorted([m for m in self.moves if m.drift == drift_layer and not m.parallel], key=lambda m: m.arrive)
            for a, b in zip(ms, ms[1:]):
                b.dur = max(0.6, b.arrive - (a.arrive - (layer_overlap if drift_layer else overlap)))
        return self

    def state(self, t):
        """olho (N,3), alvo (N,3), escala (N,), fov (N,) nos tempos t."""
        t = np.atleast_1d(np.asarray(t, float))
        eye = np.tile(np.asarray(self.eye0, float), (len(t), 1))
        aim = np.tile(np.asarray(self.aim0, float), (len(t), 1))
        ls = np.zeros(len(t))
        for mv in self.moves:
            e = mv.e(t)
            eye += e[:, None] * np.asarray(mv.eye, float)
            aim += e[:, None] * np.asarray(mv.aim, float)
            ls += e * log(mv.scale)
        s = np.exp(ls)
        fov = np.degrees(2 * np.arctan(tan(radians(self.fov0) / 2) / s))
        return eye, aim, s, fov

    def shots(self, beats, end, fps=30, sd=0.16, pad=1.0, **shot_kw):
        """Uma Shot da engine por beat (render por cena), com chaves a cada quadro do estado contínuo: as emendas
        entre beats têm a mesma posição e a mesma velocidade (nenhuma parada)."""
        from engine.camera import Shot
        out = []
        for i, (name, t0) in enumerate(beats):
            t1 = beats[i + 1][1] if i + 1 < len(beats) else end
            ts = np.arange(t0 - pad, t1 + pad, 1.0 / fps)   # chaves além das emendas: a suavização não freia na borda
            eye, aim, _, fov = self.state(ts)
            keys = [(float(a), tuple(map(float, e)), tuple(map(float, q)), float(f)) for a, e, q, f in zip(ts, eye, aim, fov)]
            out.append(Shot(name, t0, keys, sd=sd, **shot_kw))
        return out

    def speed(self, t0, t1, fps=30):
        """Mesma medida do check_camspeed (quadros/s), direto do estado contínuo (sem a spline da engine)."""
        from scipy.ndimage import gaussian_filter1d
        ts = np.arange(t0, t1, 1.0 / fps)
        eye, aim, _, fov = self.state(ts)
        k = 0.16 * fps   # mesma suavização da spline da engine (sd 0,16 s): o ajuste mede o que vai ser renderizado
        eye, aim = gaussian_filter1d(eye, k, axis=0, mode="nearest"), gaussian_filter1d(aim, k, axis=0, mode="nearest")
        fov = gaussian_filter1d(fov, k, mode="nearest")
        d = aim - eye
        dist = np.linalg.norm(d, axis=1)
        d /= dist[:, None]
        ang = np.arccos(np.clip(np.sum(d[1:] * d[:-1], 1), -1, 1))
        f = np.radians(fov[1:])
        v = ang / f + np.linalg.norm(np.diff(eye, axis=0), axis=1) / (dist[1:] * 2 * np.tan(f / 2)) + np.abs(np.diff(np.log(np.tan(np.radians(fov) / 2))))
        v = np.concatenate([[v[0]], v]) * fps
        return ts, gaussian_filter1d(v, 3.0)

    def troughs(self, t0, t1, fps=30):
        from scipy.signal import find_peaks
        ts, vs = self.speed(t0, t1, fps)
        pk, _ = find_peaks(vs, prominence=0.06 * vs.max(), distance=int(0.45 * fps))
        out = []
        for a, b in zip(pk[:-1], pk[1:]):
            j = a + int(np.argmin(vs[a:b + 1]))
            out.append((ts[j], vs[j] / min(vs[a], vs[b])))
        return out

    amp_max = 4.0   # órbita lateral máxima da deriva (m)

    def tune_drift(self, beats, end, ratios, sides, overlap=1.0, amp0=1.2, lo=0.14, iters=24):
        """Camada de deriva por beat: escala x ratio + órbita lateral do olho com a mira fixa (lado alternado; o assunto fica no quadro) de amplitude ajustada até
        todo vale entre picos ficar >= lo (12 %, folga sobre os 10 % da regra) do menor pico vizinho."""
        base = [m for m in self.moves if not m.drift]
        ends = [b[1] for b in beats[1:]] + [end]
        rights = []
        for (bn, b0), b1 in zip(beats, ends):
            self.moves = list(base)
            self.resolve()
            self.chain(overlap, overlap)
            e, a, _, _ = self.state([(b0 + b1) / 2])
            d = a[0] - e[0]
            r = np.cross(d / np.linalg.norm(d), (0, 1, 0))
            rights.append(r / np.linalg.norm(r))
        amps = [amp0] * len(beats)
        sides = list(sides)
        flipped = [False] * len(beats)
        for _ in range(iters):
            self.moves = list(base)
            for i, ((bn, b0), b1) in enumerate(zip(beats, ends)):
                de = rights[i] * sides[i] * amps[i] + np.array([0, 0.12, 0])
                self.add(Move(f"{bn}_deriva", b1 + 0.3, b1 - b0, "pico_suave", tuple(de), (0.0, 0.0, 0.0), ratios[i], bn,
                              "(fim do beat)", drift=True))
            self.resolve()
            self.chain(overlap, overlap)
            bad = [t for t, r in self.troughs(0.0, end) if r < lo]
            if not bad:
                break
            for t in bad:
                i = max(k for k, (_, b0) in enumerate(beats) if b0 <= t)
                if amps[i] >= self.amp_max and not flipped[i]:   # no teto e ainda reprovando: a órbita briga com o
                    sides[i], amps[i], flipped[i] = -sides[i], amp0, True   # movimento; inverte o lado uma vez
                else:
                    amps[i] = min(self.amp_max, amps[i] * 1.45)
        self.drift_amps = amps
        self.drift_sides = sides
        return amps

    def handoff_drift(self, beats, end, ratios, lo=0.14, half=1.6, amp_max=3.0, iters=12):
        """Deriva (regra 2) posta nas EMENDAS: em cada chegada de enquadramento entra um Pico suave curto (±half s)
        centrado nela, no mesmo sentido do fluxo (soma dos deslocamentos do movimento que sai e do que entra), com
        escala x ratio^(1/n) para o beat somar 1,08–1,12. O pico de velocidade da deriva cai no vale da emenda, então
        nada cancela; a amplitude sobe só onde o vale ainda fica abaixo de `lo` do menor pico vizinho."""
        base = sorted([m for m in self.moves if not m.drift], key=lambda m: m.arrive)
        self.moves = list(base)
        self.resolve()
        chainm = [m for m in base if not m.parallel]
        ends = [b[1] for b in beats[1:]] + [end]
        hs = []
        for i, mv in enumerate(chainm):
            nxt = chainm[i + 1] if i + 1 < len(chainm) else None
            flow = np.asarray(mv.eye, float) + (np.asarray(nxt.eye, float) if nxt else 0)
            if np.linalg.norm(flow) < 1e-3:
                flow = np.array([1.0, 0, 0])
            k = max(j for j, (_, b0) in enumerate(beats) if b0 <= mv.arrive)
            hs.append([mv.arrive, flow / np.linalg.norm(flow), k, 0.6])
        nb = [sum(1 for h in hs if h[2] == j) or 1 for j in range(len(beats))]
        for _ in range(iters):
            self.moves = list(base)
            for n, (t, f, k, amp) in enumerate(hs):
                self.add(Move(f"{beats[k][0]}_deriva{n}", t + half, 2 * half, "pico_suave", tuple(f * amp), (0, 0, 0),
                              ratios[k] ** (1.0 / nb[k]), beats[k][0], "(emenda)", drift=True))
            self.resolve()
            self.chain(1.3, 1.3) if False else None
            bad = [t for t, r in self.troughs(0.0, end) if r < lo]
            if not bad:
                break
            for t in bad:
                h = min(hs, key=lambda h: abs(h[0] - t))
                h[3] = min(amp_max, h[3] * 1.5)
        self.drift_amps = [round(h[3], 2) for h in hs]
        return self.drift_amps

    def plan(self):
        """Tabela por movimento para o relatório (números usados)."""
        rows = []
        for mv in sorted(self.moves, key=lambda m: m.start):
            rows.append(dict(beat=mv.beat, movimento=mv.name + (" (deriva)" if mv.drift else ""), curva=mv.curve, inicio=round(mv.start, 2),
                             chegada=round(mv.arrive, 2), duracao=round(mv.dur, 2), palavra=mv.word,
                             desloc_olho_m=round(float(np.linalg.norm(mv.eye)), 2),
                             desloc_alvo_m=round(float(np.linalg.norm(mv.aim)), 2),
                             escala=round(mv.scale, 3), lado="dir" if mv.eye[0] > 0.15 else "esq" if mv.eye[0] < -0.15 else "—"))
        return rows
