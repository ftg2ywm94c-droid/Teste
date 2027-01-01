# Personagens gerados no Blender (MPFB / MakeHuman)

- `gen.py`: cria um personagem com o MPFB (corpo, pele, olhos, sobrancelhas, cabelo, roupa e esqueleto "game_engine") e exporta em GLB.
  Uso: `blender -b -P gen.py -- '{"race":{...},"skin":"young_caucasian_male","brow":"eyebrow001","hair":"short02","clothes":["male_elegantsuit01","shoes02"],"out":"pas.glb"}'`
- `slim.py`: converte as texturas para WebP e reduz o tamanho (`tweed` clareia o terno, `darkjeans` escurece a calça).
- `prev.py`: prévia rápida em Cycles.

Requer Blender 4.2 LTS, a extensão MPFB 2 e o pacote de assets "makehuman_system_assets" (CC0).
