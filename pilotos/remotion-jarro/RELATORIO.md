# Piloto de render: Remotion + Three.js (Jarro, 0–10 s)

Este é um teste de qualidade contra tempo. Não é um vídeo novo e não tem narração nem legenda. Nada foi postado, e nenhuma migração acontece sem aprovação.

## Veredito
- **Cenário:** passa. A textura do piso, da parede e do barro do jarro ficou mais rica que a do original (relevo e rugosidade de verdade).
- **Personagens:** ficaram abaixo do original. O contorno de tinta está mais fino, falta a borda dourada de luz no rosto e a pele está pálida e chapada. Ao lado de uma pedra quase fotográfica, os bonecos destoam.
- **Luz:** mais lavada e com menos contraste quente que o original.
- **Tempo:** mais rápido. São 15 min 25 s para os 300 quadros, contra cerca de 28 min no pipeline atual para o mesmo trecho em 1080x1920.
- **Conclusão:** como está, não substitui o pipeline atual. Ver "Onde ficou abaixo".

## 1. Arquivo (`out/piloto.mp4`)
```
codec_name=h264  profile=High  width=1080  height=1920  pix_fmt=yuvj420p
r_frame_rate=30/1  nb_frames=300  duration=10.000000  size=18238275  bit_rate=14590620
```
- O `yuvj420p` é a faixa cheia do JPEG que o Remotion grava. Se for usado de verdade, convém converter para `yuv420p`.

## 2. Tempo medido (relógio real deste ambiente)

| etapa | início (UTC) | fim (UTC) | total |
|---|---|---|---|
| **Setup** (feito uma vez) | | | |
| instalação npm (remotion, three, R3F, drei, ajuste do three) | | | 18 s + 6 s + 2 s = 26 s |
| download das texturas e do HDRI (Poly Haven, ~29 MB) | | | ~1 min (não cronometrado à parte) |
| exportação da câmera e das articulações da engine (leitura, 300 quadros) | | | 3,7 s |
| build (bundle do Remotion) | 20:33:06.891 | 20:33:10.135 | 3,2 s |
| **Render** | | | |
| 300 quadros + encode h264 (concorrência 4) | 20:33:10.191 | 20:48:35.651 | **925,5 s = 15 min 25 s** |
| tempo por quadro | | | **3,08 s/quadro** (relógio de parede; com 4 abas, cada aba leva ~12 s por quadro) |

- **Pipeline atual, mesmo trecho e mesmo tamanho:** pelo log da prévia do Jarro, as cenas 1–3 levaram 1567 s para 279 quadros, e as cenas 1–3 da prévia andaram entre 4,6 e 6,0 s por quadro. Com os 21 quadros iniciais da cena 4, o trecho de 0–10 s fica em cerca de 1700 s (~28 min), em média ~5,6 s por quadro.
  - A engine roda um quadro por vez e faz motion blur por subamostragem. O piloto não tem motion blur.
  - A comparação não é exatamente igual por igual: no piloto, aproveitar os 4 núcleos com 4 abas é o que dá a vantagem.

## 3. Ambiente e versões
- **Sem GPU** (não há `nvidia-smi`). WebGL por software: ANGLE + SwiftShader (`--gl=swangle`). CPU Intel Xeon 2,1 GHz, 4 núcleos, 15 GB de RAM.
- Node v22.23.5 e npm 10.9.9.
- remotion, @remotion/cli e @remotion/three 4.0.551.
- three 0.170.0. A 0.188 não tem mais o passe de oclusão GTAO, por isso fixei a 0.170.
- @react-three/fiber 8.18.0, @react-three/drei 9.122.0, react e react-dom 18.3.1.
- Navegador: o headless shell do Chromium que já vem no ambiente (Chrome for Testing 158).
- @react-three/postprocessing não foi instalado. O `postprocessing` exige three abaixo de 0.188 e não foi preciso: usei os passes do próprio three (EffectComposer, GTAOPass, BokehPass e OutputPass).
- **Tamanho do projeto:** 991 MB no total.
  - node_modules: 821 MB
  - build: 87 MB
  - out: 44 MB
  - texturas: 29 MB
  - dados exportados: 12 MB
  - código: 60 KB
- O projeto fica em `pilotos/remotion-jarro`, separado. O animation-engine e o Blender não foram tocados: a engine só foi lida pelo script de exportação.

## 4. O que foi baixado (fonte e licença)

| item | fonte | licença | uso |
|---|---|---|---|
| large_sandstone_blocks (cor, normal, rugosidade; 2k) | Poly Haven | CC0 | parede do salão |
| large_sandstone_blocks_01 (2k) | Poly Haven | CC0 | piso |
| marble_01 (1k) | Poly Haven | CC0 | pedestal e mesinha |
| clay_plaster (só normal e rugosidade; 2k) | Poly Haven | CC0 | relevo do barro do jarro e da tigela |
| fabric_pattern_05 (normal e rugosidade; 1k) | Poly Haven | CC0 | trama das roupas (o mapa de cor não veio no catálogo; a cor é pintada) |
| castle_wall_slates (1k) | Poly Haven | CC0 | muralha ao fundo |
| dirt (1k) | Poly Haven | CC0 | terra do lado de fora |
| grass_path_2 (1k) | Poly Haven | CC0 | grama do morro |
| HDRI kloofendal_43d_clear_puresky (1k .hdr) | Poly Haven | CC0 | reflexo e luz ambiente (intensidade 0,35) |
| pacotes npm acima | registro npm | MIT (three, R3F, drei, react); Remotion tem licença própria (gratuita para indivíduos e empresas pequenas, paga acima disso) | stack |

- Não baixei nenhum modelo de personagem nem asset de origem duvidosa.
- `tools/baixar_texturas.sh` baixa tudo de novo. As texturas ficam fora do git.

## 5. Como a cena foi montada
- **Câmera:** a mesma da engine, quadro a quadro (olho, direção e campo de visão vertical), exportada da câmera numérica do Jarro. Olho entre 2,4 e 3,5 m, mirando para baixo.
- **Rafael e Rival:** refeitos no Three.js com primitivas, nos mesmos tamanhos e articulações da engine (exportados por quadro).
  - Corpo e cabeça são lathe, o cabelo é uma grade, as pernas e os braços são tubos, as mãos são esferas.
  - Os pés ficam nos mesmos pontos plantados do original. Sombra de contato via shadow map + GTAO.
  - Rosto, jaqueta do garçom e terno ameixa com faixa dourada são pintados em canvas (procedural), com a trama de tecido CC0 por cima.
- **Salão, jarro, pedestal, tigela, mesinha e muralha:** as mesmas malhas do Blender 5.2.6 do projeto (`stories/jarro-vazio/assets/*.npz`), sem remodelar.
  - Pedra e piso usam UV em metros: sem esticar e na mesma escala em todos os modelos.
  - O desenho do jarro (losangos, zigue-zague, rachaduras) é o mesmo do look.glsl, refeito como textura procedural.
- **Render:** antialiasing MSAA 4x, sombras PCFSoft 4096, oclusão de contato GTAO, tone mapping ACES (exposição 1,18), profundidade de campo (BokehPass com o foco da engine), névoa quente para clarear o fundo e céu em shader com o mesmo gradiente do original.

## 6. Comparação lado a lado (`out/comparativo.jpg`: original | piloto em 0 s, 5 s e 10 s)
Fiz duas rodadas de ajuste de cor, luz e contorno antes do render final.

**Igual ou melhor**
- **Textura do cenário:** piso de pedra com desgaste e relevo, parede de blocos com argamassa, barro do jarro com relevo e desenho nítido no close. No original essas superfícies são mais lisas e ilustradas.
- **Enquadramento e movimento:** a câmera é a mesma, e as posições e a pose de mão erguida do Rafael também.
- **Sombra:** sombra suave dos bonecos, do pedestal e do jarro no piso, mais oclusão nos cantos.
- **Vidro da taça:** translúcido, com reflexo.

**Onde ficou abaixo (sem maquiagem)**
1. **Personagens:**
   - O contorno de tinta está mais fino e irregular.
   - Falta a borda dourada (rim light) que o shader da engine põe no rosto e no corpo.
   - A pele está pálida e com luz chapada.
   - Os olhos e a boca são um desenho mais simples que o da engine.
   - O cabelo do Rival saiu quase preto e sem brilho.
   - Ficaram com cara de "boneco de plástico" ao lado de pedra realista.
2. **Luz:**
   - O original tem sol dourado forte e sombras arroxeadas. O piloto está mais neutro e lavado.
   - A muralha ao fundo e a terra de fora ficaram mais cinzentas e menos quentes.
3. **Estilo:** a mistura de textura fotográfica (Poly Haven) com bonecos cartoon perde a unidade visual do original, que é todo ilustrado.
4. **Sem motion blur:** o original tem desfoque de movimento na viagem da câmera; o piloto não.
5. **Profundidade de campo:** existe, mas é bem sutil.
6. **Não refiz os testes automáticos de contato e clipping no piloto:** só herdei as posições da engine, que já passavam.
7. **Saída:** em `yuvj420p` (faixa cheia).

## 7. Arquivos
- `out/piloto.mp4`: 1080x1920, 30 fps, 10 s.
- `out/piloto-0s.png`, `out/piloto-5s.png`, `out/piloto-10s.png`: 1080x1920.
- `out/original-0s.png`, `out/original-5s.png`, `out/original-10s.png`: mesmos quadros da prévia atual.
- `out/comparativo.jpg` e `out/folha-piloto.jpg` (1 quadro por segundo).
- `out/ffprobe.txt` e `out/tempo.log`.
- `src/` é a cena Remotion/R3F. `tools/export_engine.py` exporta a câmera e as articulações; `tools/baixar_texturas.sh` baixa as texturas.

Não rendi mais nada além deste piloto de 10 s.
