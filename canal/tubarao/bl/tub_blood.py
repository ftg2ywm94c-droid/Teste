# Sangue na água: partículas (emitidas pelas feridas, com arrasto, leve afundamento, turbulência e difusão) -> grade VDB por quadro.
# Executado depois de tub_world/tub_pose (mesmo namespace).
import openvdb as vdb

def box(D, r, ax):
    c = np.cumsum(D, axis=ax, dtype=np.float64); n = D.shape[ax]
    pad = [(0, 0)] * 3; pad[ax] = (1, 0); c = np.pad(c, pad)
    i = np.arange(n); a = np.clip(i - r, 0, n); b = np.clip(i + r + 1, 0, n)
    out = (np.take(c, b, axis=ax) - np.take(c, a, axis=ax)) / (2 * r + 1)
    return out.astype(np.float32)

class Blood:
    def __init__(self, seed=3):
        self.rng = np.random.RandomState(seed)
        self.P = np.zeros((0, 3)); self.Vv = np.zeros((0, 3)); self.A = np.zeros(0); self.M = np.zeros(0)
        self.t = 0.0
    def emit(self, pts, dirs, n, speed=1.0, spread=0.35, mass=1.0):
        if n <= 0 or len(pts) == 0: return
        idx = self.rng.randint(0, len(pts), n)
        p = pts[idx] + self.rng.normal(0, 0.06, (n, 3))
        d = dirs[idx] + self.rng.normal(0, spread, (n, 3))
        d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
        v = d * speed * self.rng.uniform(0.5, 1.2, (n, 1))
        self.P = np.vstack([self.P, p]); self.Vv = np.vstack([self.Vv, v]); self.A = np.concatenate([self.A, np.zeros(n)]); self.M = np.concatenate([self.M, np.full(n, mass)])
    def curl(self, P, t):
        # campo de turbulência suave (soma de senos) — divergência ~0 aproximada
        x, y, z = P[:, 0] * 0.21, P[:, 1] * 0.19, P[:, 2] * 0.23
        u = np.sin(y + 1.3 * t) * np.cos(z * 1.1) + 0.5 * np.sin(2.1 * z - 0.7 * t)
        v = np.sin(z + 0.9 * t) * np.cos(x * 1.2) + 0.5 * np.sin(1.7 * x + 0.5 * t)
        w = np.sin(x - 1.1 * t) * np.cos(y * 0.9) + 0.5 * np.sin(1.9 * y - 0.6 * t)
        # oitava fina: quebra o jato em filetes
        x2, y2, z2 = P[:, 0] * 0.9, P[:, 1] * 0.85, P[:, 2] * 0.95
        u += 0.7 * np.sin(y2 + 2.3 * t) * np.cos(z2); v += 0.7 * np.sin(z2 - 1.9 * t) * np.cos(x2); w += 0.7 * np.sin(x2 + 2.1 * t) * np.cos(y2)
        return np.stack([u, v, w], 1)
    def step(self, dt, current=(0.0, 0.0, 0.0), sink=0.18, turb=0.9, drag=1.6):
        if len(self.P) == 0: self.t += dt; return
        self.Vv += (-drag * self.Vv + turb * self.curl(self.P, self.t) + np.array([0, 0, -sink]) + np.array(current) * drag) * dt
        self.P += self.Vv * dt; self.A += dt; self.t += dt
        keep = self.A < 9.0
        self.P, self.Vv, self.A, self.M = self.P[keep], self.Vv[keep], self.A[keep], self.M[keep]
    def grid(self, path, vox=0.16, clip=None):
        """Splat gaussiano (raio cresce com a idade) numa grade densa só onde há partículas; grava VDB."""
        if len(self.P) == 0:
            g = vdb.FloatGrid(); g.name = "density"; g.transform = vdb.createLinearTransform(voxelSize=vox); vdb.write(path, grids=[g]); return
        lo = self.P.min(0) - 2.5; hi = self.P.max(0) + 2.5
        n = np.ceil((hi - lo) / vox).astype(int); n = np.minimum(n, 420)
        voxx = (hi - lo) / n
        D = np.zeros(tuple(n), np.float32)
        r = 0.18 + 0.55 * np.sqrt(self.A)                         # cm
        dens = self.M * np.clip(self.A / 0.4, 0.15, 1) * (1.0 / (1 + 0.25 * self.A))
        # splat em 3 tamanhos para velocidade: cada partícula vai para a célula + vizinhança via blur depois
        ijk = np.floor((self.P - lo) / voxx).astype(int); ijk = np.clip(ijk, 0, n - 1)
        np.add.at(D, (ijk[:, 0], ijk[:, 1], ijk[:, 2]), dens.astype(np.float32))
        # blur separável (raio médio) — aproxima o crescimento do raio
        rv = 2
        for _ in range(2):
            for ax in range(3): D = box(D, rv, ax)
        D /= float(np.prod(voxx))
        print("BLOOD GRID", D.shape, "p50/p99/max", np.percentile(D[D > 1e-4], [50, 99]) if (D > 1e-4).any() else 0, D.max())
        if clip is not None:
            gx = lo[0] + (np.arange(n[0]) + 0.5) * voxx[0]; gy = lo[1] + (np.arange(n[1]) + 0.5) * voxx[1]; gz = lo[2] + (np.arange(n[2]) + 0.5) * voxx[2]
            X, Y, Z = np.meshgrid(gx, gy, gz, indexing="ij")
            D *= clip(X, Y, Z).astype(np.float32)
        g = vdb.FloatGrid(); g.copyFromArray(D.astype(np.float32))
        g.name = "density"
        m = vdb.createLinearTransform(voxelSize=1.0)
        # transformação: escala por eixo + translação (usamos matriz 4x4)
        Mt = [[voxx[0], 0, 0, 0], [0, voxx[1], 0, 0], [0, 0, voxx[2], 0], [lo[0], lo[1], lo[2], 1]]
        g.transform = vdb.createLinearTransform(Mt)
        vdb.write(path, grids=[g])

BLOOD_K = 1.0
def blood_material():
    m, nt, out = node_mat("blood")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (*L3((0.85, 0.10, 0.07)), 1)
    pv.inputs["Absorption Color"].default_value = (*L3((0.35, 0.02, 0.02)), 1)
    pv.inputs["Density"].default_value = 1.0; pv.inputs["Anisotropy"].default_value = 0.35
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_type = "GEOMETRY"; at.attribute_name = "density"
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = BLOOD_K
    nt.links.new(at.outputs["Fac"], mul.inputs[0]); nt.links.new(mul.outputs[0], pv.inputs["Density"])
    nt.links.new(pv.outputs[0], out.inputs["Volume"]); return m
blood_material()
BLOOD_DIR = None
BLOOD_OB = None
def blood_object(path):
    global BLOOD_OB
    if BLOOD_OB is None:
        vd = bpy.data.volumes.new("blood"); vd.filepath = path
        BLOOD_OB = bpy.data.objects.new("blood", vd); COL.objects.link(BLOOD_OB); vd.materials.append(bpy.data.materials["blood"])
    else:
        BLOOD_OB.data.filepath = path
    BLOOD_OB.data.grids.load()
    return BLOOD_OB
