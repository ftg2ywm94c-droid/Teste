// Espinho · baixa as texturas CC0 (Poly Haven) do cenário para public/tex/.
//   NODE_USE_ENV_PROXY=1 node shorts/espinho/blender/baixar_texturas.mjs
// Depois: python3 shorts/espinho/blender/texturas.py  e  blender -b -P shorts/espinho/blender/cenario.py -- q11  (e -- q08)
import { writeFile, mkdir, stat } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
const OUT = join(dirname(fileURLToPath(import.meta.url)), "..", "..", "..", "public", "tex"), PH = "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k";
await mkdir(OUT, { recursive: true });
for (const n of ["asphalt_02", "smooth_concrete_floor", "painted_plaster_wall", "concrete_wall_008"]) for (const [k, a] of [["diff", "col"], ["nor_gl", "nor"], ["rough", "rough"]]) {
  const to = join(OUT, `${n}_${a}_1k.jpg`); try { if ((await stat(to)).size) continue; } catch {}
  const r = await fetch(`${PH}/${n}/${n}_${k}_1k.jpg`); if (!r.ok) { console.log("FALHOU", n, k, r.status); continue; }
  await writeFile(to, Buffer.from(await r.arrayBuffer())); console.log("ok", to);
}
