# Piloto Remotion + Three.js, rodada 2: personagem e luz (Jarro, 0–10 s)

Esta rodada mexeu só nos bonecos, na luz e na cor. Cenário, câmera, posições e modelos são os da rodada 1. Nada foi postado, e a migração continua dependendo de aprovação explícita.

## Veredito
- **Luz e cor:** empatou com o original. Sol dourado de fim de tarde, céu rosado e laranja, muralha e terra do fundo quentes, sem o cinza da rodada 1.
- **Personagem:** empatou no que foi pedido. Pele quente com sombra em dois tons (clara e amarelada do lado do sol, rosada e arroxeada do outro), contorno escuro grosso e constante, borda dourada no rosto e no corpo, cabelo do Rival castanho-ameixa e sem brilho de plástico.
- **Ainda um pouco abaixo, em detalhe:**
  1. Olhos um pouco menores e expressão do Rafael menos marcada (a sobrancelha erguida do original ficou mais discreta).
  2. Borda dourada mais fina que no original, principalmente no Rival. No original ela também se espalha pelo brilho da finalização da engine.
  3. O piso perdeu parte das juntas marcadas: está mais liso e uniforme que o desenho de lajotas do original.
  4. Continua sem desfoque de movimento na viagem da câmera.
- **Decisão:** o quadro parado empatou no essencial na 3ª tentativa, então renderizei os 10 s.

**Atenção sobre o quadro de 5 s:** no original ele é a vista pela janela da muralha e não tem personagem (só a taça na borda). Por isso calibrei luz e cor no quadro de 5 s e os bonecos no de 2,45 s (o momento do thumb-1, com Rafael e Rival no quadro). Nos comparativos, a linha de cima é 5 s e a de baixo é 2,45 s.

## 1. Arquivo (`out/piloto-r2.mp4`)
```
codec_name=h264  profile=High  width=1080  height=1920  pix_fmt=yuv420p  color_range=tv
r_frame_rate=30/1  nb_frames=300  duration=10.000000  size=14835867  bit_rate=11868693
```
- A cor foi convertida para `yuv420p` em faixa de TV. A saída da rodada 1 era `yuvj420p`.

## 2. Tempo medido (mesmo método da rodada 1, sem GPU, SwiftShader, 4 abas)

| etapa | início (UTC) | fim (UTC) | total |
|---|---|---|---|
| build (bundle, sem cache) | 21:25:56.403 | 21:26:11.964 | 15,6 s |
| render, 300 quadros + encode | 21:26:11.970 | 21:41:59.949 | **948,0 s = 15 min 48 s** |
| tempo por quadro | | | **3,16 s/quadro** (rodada 1: 3,08) |
| conversão para yuv420p (ffmpeg) | | | 15,1 s |

- O sombreamento cartoon e a gradação de cor somaram só ~2,5 % ao tempo.
- O pipeline atual continua em ~28 min para o mesmo trecho.

## 3. Testes de contato e clipping (os que faltavam na rodada 1)
Rodei `tools/check_contact.py` (passo 1, todos os 300 quadros) e `tools/check_clipping.py` (passo 1) numa cópia da cena limitada a 0–10 s. São as mesmas posições, pés, mãos e câmera que o piloto desenha. Os relatórios do filme inteiro ficaram intactos.

| teste | resultado |
|---|---|
| corpo × objeto/cenário | 0 falhas; pior penetração 0,019 m, abaixo da tolerância de 0,035 (braço de um escavador fora do quadro, 6,97 s) |
| corpo × corpo | 0 falhas |
| pés (enterrado/flutuando) | 0 falhas |
| locomoção (deslize, marcha no lugar) | 0 falhas |
| câmera dentro de geometria | 0 falhas; menor folga 1,70 m (3,8 s) |
| cabeças contra o cenário | 0 falhas; menor folga 0,565 m |
| **resultado** | **PASS / PASS** (`out/testes-r2/contato.json` e `clipping.json`) |

**Limite:** os testes medem a geometria da engine, não os pixels do piloto. O piloto monta as mesmas primitivas com os mesmos parâmetros (mesmo perfil do corpo e da cabeça, mesmos centros e raios, mesmo caminho das pernas). A diferença de tesselagem fica abaixo de 1 mm (esfera de 24x16 lados: erro ≤ 0,9 % do raio, ou seja, < 0,8 mm na mão). O contorno é só desenho, sem corpo.

## 4. O que mudou no shader e na luz
**Bonecos:** troquei o material PBR (MeshStandard) por um shader próprio (`src/toon.ts`), portado do `model.frag.glsl` da engine.
- **Rosto:**
  - Luz lateral em dois tons: tom de sombra (0,432; 0,302; 0,459) e tom da luz (1,19; 0,996; 0,76), com a transição da engine (smoothstep −0,49..0,32 sobre a luz lateral projetada na tela).
  - Faixa de sombra sob o cabelo e escurecimento próprio na borda da cabeça.
- **Roupa e cabelo:** dois tons, de arroxeado (0,48; 0,462; 0,677) a quente (1,16; 1,057; 0,981).
- **Membros, mãos e botões:** o termo dos membros da engine, com brilho especular dourado.
- **Grade quente:** multiplicador do fim de tarde (1,076; 0,959; 0,879) e preenchimento do céu por cima.
- **Borda dourada:** cor (1,73; 1,05; 0,42), do lado oposto à luz lateral, exatamente como a engine faz. No original ela também aparece do lado direito do rosto.
  - Força 1,8.
  - Faixa um pouco mais larga que a da engine (nv 0,36..0,55 em vez de 0,31..0,47), para compensar o brilho que o pós da engine espalha.
- **Contorno:** casco de faces de trás deslocado no espaço da tela em 8,5 px. A espessura é constante e não afina com a distância. Antes eram 0,02–0,04 m no mundo.
- **Cabelo:**
  - Rafael #56301f.
  - Rival #40263a, castanho-ameixa conferido contra o original (antes #1e1830, quase preto).
- **Rosto pintado:** olhos 28 % maiores, traço 45 % mais grosso, boca e bochechas maiores.

**Luz e cor:**
- **Sol:** #ffbc74, intensidade 4,4 (antes #ffc48a, 3,9).
- **Hemisférica:** céu lavanda #b8a4ec e chão quente #c98a74, intensidade 0,8. É ela que dá a sombra arroxeada do original.
- **HDRI:** baixado de 0,35 para 0,15. O céu azul neutro dele era o que lavava a cena.
- **Névoa:** #ffb49c.
- **Céu:** gradiente mais saturado (horizonte 1,15/0,66/0,40; meio 1,05/0,50/0,55).
- **Gradação final:** nova etapa depois do ACES, no espírito do `finish.frag.glsl` da engine. Saturação 1,32, tom quente (1,05; 0,985; 0,90), contraste 1,10 em torno de 0,43, teto suave dos brancos em 0,891 (mesma curva da engine) e vinheta de 0,30.
- **Textura menos fotográfica:**
  - O mapa de cor de parede, piso, muralha e terra é puxado para a média (55–78 % da textura), e o normal map cai para 0,8.
  - O relevo da pedra e do barro continua visível.
  - Muralha, terra e grama ficaram mais quentes.

## 5. Tentativas de quadro parado (3, o máximo)
Todas estão em `out/tentativas-r2/`: 5 s e 2,45 s de cada tentativa, mais o comparativo original | rodada 1 | tentativa.
1. **Tentativa 1:** shader cartoon, contorno em pixels e luz nova.
   - O salto foi grande: pele quente, dois tons, contorno e borda dourada.
   - Ainda faltava calor no cenário. O contorno, os olhos e a borda dourada estavam finos.
2. **Tentativa 2:** contorno de 6 para 8,5 px, borda dourada mais forte, olhos maiores e céu.
   - Ajustes tímidos demais: mudou pouco.
3. **Tentativa 3:** gradação final (saturação, contraste, tom quente, vinheta), céu mais quente e borda dourada mais larga.
   - Empatou no essencial. Foi a versão renderizada.

## 6. Arquivos
- `out/piloto-r2.mp4`: 1080x1920, 30 fps, 10 s, yuv420p. O `out/piloto-r2-raw.mp4` saído do Remotion fica só local.
- `out/rodada2-5s.png`, `out/rodada2-2.45s.png`, `out/rodada2-0s.png`, `out/rodada2-10s.png`: 1080x1920.
- `out/comparativo-r2.jpg`: original | rodada 1 | rodada 2, em 5 s (em cima) e 2,45 s (embaixo).
- `out/folha-r2.jpg`: 1 quadro por segundo.
- `out/ffprobe-r2.txt`, `out/tempo-r2.log`, `out/testes-r2/`.
- `src/toon.ts` (novo); `src/Piloto.tsx` e `src/paint.ts` alterados.
- **Projeto:** 1,1 GB no total, dos quais 803 MB são node_modules.

Só renderizei estes 10 s. Migração de pipeline só com aprovação explícita.
