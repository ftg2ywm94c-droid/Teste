# Fuga da prisão de segurança máxima (Raio-X Curioso)

Vídeo vertical de 57,8 s, no estilo zack-d-films: cenário modelado no Blender, raio-x do que impede a fuga e narração em português.

## Cenário (Blender 4.2)
- `bl/prison.py`: modela o bloco de celas, o pátio, o muro de 6,5 m, as torres, a faixa de micro-ondas e a cerca com cabo sensor. Tudo é brutalista, à noite e com chuva.
- `bl/bake.py`: faz o bake de oclusão ambiente e exporta `prison.glb`.
- `tex.py`: gera as texturas PBR procedurais (cor, rugosidade/metal e normal) para concreto de forma, piso, pátio molhado, aço, pinos giratórios, vergalhão, colchão, cerca e outros.

## Animação (three.js r128)
- `asm.py`: junta `head.part`, `mats.part`, `scene.part`, `rig.part`, `post.part` e `seek.part` em `src.html`.
- `build.py`: embute os modelos (`build.py full` gera `toolkit-fuga-prisao.html` na raiz do repositório).
- Física de toque: em `seek.part`, a função `gik()` faz uma IK iterativa que leva a palma exatamente ao ponto de contato. Isso vale para a serra, a barra, o joelho, o muro e a cerca. Os dedos fecham quando seguram algo e abrem quando empurram.

## Som
- `sfx.py`: gera os efeitos (ElevenLabs).
- `mix.py`: mixa os efeitos em -22 a -30 dB abaixo da voz, com ducking. Tem uma chuva baixa constante nas cenas externas e chuva abafada dentro da cela. Master em -14 LUFS.
- A narração está em `../amostras/narracao-prisao.mp3`.

## Render
`render.js` (Playwright, 3 processos) gera os quadros. Depois eles são concatenados e escalados para 1080x1920 em `raio-x-curioso-prisao.mp4`.
