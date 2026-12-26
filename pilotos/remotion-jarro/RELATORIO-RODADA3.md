# Piloto Remotion + Three.js · Rodada 3: expressões, câmera e cor

Escopo: só o trecho de teste de 10 s do Jarro. Nada além disso. A migração de pipeline continua dependendo do ok do Bruno.

## 1. Biblioteca `expressoes.json` (versão 3)
- **67 presets prontos:** os 10 base com os números da especificação, mais 57 adicionais (10 positivas, 15 negativas,
  21 de reação/virada e 11 neutras de cena), na ordem das folhas 1–4.
- Gerada por `tools/gerar_expressoes.py`. Nenhuma expressão fica solta no código do vídeo: o trecho lê
  `roteiro-expressoes.json`, que diz qual preset entra em cada palavra.
- **Campos novos, só de desenho** (pedidos pelas folhas). Os números dos presets não mudaram por causa do desenho:
  - `sobrancelha_assimetria`: deboche, superior, desconfiado, pensando etc.
  - `boca_assimetria`: canto único erguido.
  - `boca_ondulada`: segurando o choro.
  - `iris`: 0 normal, 1 coração, 2 brilho úmido, 3 só ponto.
  - `dentes`: 0 auto, 1 cerrados, 2 sorriso com dentes.
  - `simbolo`: veia de raiva, lâmpada, linhas de susto, bolha de sono.
  - `olheira` e `pele_verde`.
- **Leram fracas no celular** (rosto a 120 px, brilho a 50 %) e ganharam +20 % em olho, sobrancelha e boca (`leitura: 1.2`):
  confiante, ouvindo atento, superioridade, concentrado, desconfiado, irritação leve, tédio, alegria contida.
- **Divergência entre folha e nome** (vale o nome, como pedido):
  - comendo: a célula lê como grito.
  - concentrado: a célula lê como raiva.
  - bebendo: a célula mostra lábios em bico, sem copo.
- **Folha de conferência dos 67:** `out/biblioteca-67.jpg`, renderizada pelo mesmo shader, cabeça de frente.

## 2. Rig facial paramétrico (`src/rig.ts` + `drawFace` em `src/toon.ts`)
- O rosto é desenhado no shader a partir dos números, sem troca de textura. A cabeça gira e inclina em volta do
  próprio centro, e o cabelo acompanha. O squash do corpo puxa cabeça, ombros e gravata.
- **Tempos:**
  - troca em 160 ms (easeOutCubic, overshoot de 10 % em olho e boca);
  - pico segurado 400–850 ms, depois relaxa em 300 ms;
  - cabeça em 250 ms easeInOut, começando 80 ms depois do olhar;
  - piscar a cada 2,4–4,0 s (fecha 70 ms, abre 110 ms), nunca a menos de 0,35 s de um pico;
  - respiração 0,4 % em 2,8 s e balanço da cabeça de 1°.

### O que mudou no desenho (refino pelas referências do Bruno)
- **Olho:**
  - Branco oval vertical, 0,23 da largura do rosto (altura 1,3x), contorno grosso inteiro.
  - Íris marrom com 56 % da largura do branco, pupila preta e 2 brilhos.
  - Pálpebra pesada: área acinzentada com linha reta que desce conforme `olho_abertura` (em 0,5 o branco aparece inteiro).
  - Fechado: arco para cima no sorriso, para baixo nos demais, ">" na dor. Cílios curtos só no canto externo.
- **Sobrancelha:**
  - Curva de Bézier afunilada, com 3,6–4,8 % da altura do rosto, um tom mais escura que o cabelo.
  - O arco muda com altura e ângulo: reta e inclinada na raiva, alta e curta na surpresa.
  - Assimetria no deboche e no superior.
- **Boca:**
  - Fechada: linha espessa com os cantos marcados e covinha no sorriso.
  - Aberta: interior vermelho-escuro, língua rosa, faixa de dentes no topo acima de 0,4 de abertura e brilho no lábio inferior.
  - Formas: "O" quando a boca é estreita, retângulo arredondado com dentes em cima e embaixo no grito,
    meia-lua na gargalhada, canto único no deboche, ondulada no choro segurado, dentes cerrados na fúria contida e na dor.
- **Pele:**
  - Saiu o degradê roxo de baixo do rosto. A pele é quente e uniforme, com sombra quente só nas bordas.
  - Bochecha rosada pequena, controlada por `bochecha`. Sem nariz, como nas referências.
- **Comparativo:** `out/comparativo-rosto.jpg` (referência × antes × depois) e `out/teste-120px-50pct.png`.
- **Limite conhecido:** com o Rival em três quartos, a franja dele cobre parte da sobrancelha direita. Ela ainda lê
  (o superior e o desprezo mostram a inclinação), mas fica menos visível que no Rafael.

## 3. Cor (decisão do Bruno, 26/12)
- Cenário, textura e luz voltaram exatamente à rodada 1: sem a passada GRADE e sem `soften`.
  - Céu, névoa, sol `#ffc48a` 3,9, hemisfério e env 0,35 como na rodada 1.
- O calor ficou só no personagem: o shader toon tem saturação 1,22 e borda dourada, e o cenário não é lavado.

## 4. Trecho de teste (0–10 s)
- Expressões sincronizadas com as palavras: o pico entra no quadro da palavra.
- **Rafael (7 trocas, 7 presets diferentes):**
  - confiante em "Rafael" 0,00;
  - **raiva 1,15** em "calar" 0,72 (gancho; mudei de fúria contida para raiva porque a referência da fúria tem boca aberta com dentes);
  - ouvindo atento em "ouvir" 1,75;
  - concentrado em "vazio" 2,54;
  - desconfiado em "guardas" 3,99;
  - irritação leve em "velho" 7,72;
  - curioso animado em "Rafael" 9,55 (último quadro, não é neutro).
- **Rival (9 trocas, 7 presets diferentes):**
  - deboche em "mandou" 0,45;
  - superioridade em "para" 1,56;
  - gargalhada em "vazio" 2,54;
  - tédio em "guardavam" 4,39;
  - confiante em "rival" 5,98;
  - **gargalhada 1,25 segurada 850 ms** em "riu" 6,27 (clímax, com push-in);
  - desprezo em "pote" 7,44, com boca falando de 7,08 a 8,95;
  - deboche em "agora?" 8,62;
  - superioridade em 9,55.
- Os dois nunca estão com a mesma expressão ao mesmo tempo. Intensidade acima de 1,0 só no gancho e no clímax.
- **Push-in de reação:**
  - +8 % da distância em 400 ms em "calar", segura até 2,0 s;
  - +10 % em 400 ms em "riu", segura até 8,9 s.
- A narração original está mixada no MP4 só para julgar a sincronia. Sem legenda.

### Câmera por beat (câmera do Jarro aprovado + push-in novo)
| Beat | Tempo | Altura (m) | Distância (m) | FOV | Velocidade média (mín–máx) | Personagem / expressão |
|---|---|---|---|---|---|---|
| Gancho "calar" | 0–2,0 s | 3,00→2,80 | 11,6→11,5 (push-in 8 %) | 49,6° | 1,08 m/s (0,29–6,0) | Rafael raiva 1,15 / Rival deboche |
| Jarro vazio | 2,0–3,4 s | 2,80→3,50 | 11,5→9,0 | 45,5° | 6,7 m/s (viagem) | Rafael concentrado / Rival gargalhada |
| Janela/muralha | 3,4–5,8 s | 3,50→3,23 | 9,0→10,3 | 45,1° | 2,6 m/s | (fora do quadro) |
| Rival riu | 5,8–7,0 s | 3,23→2,77 | 10,3→11,6 (push-in 10 %) | 38,5° | 2,4 m/s | Rival gargalhada 1,25 |
| Frase do rival | 7,0–9,0 s | 2,77→2,70 | 11,6→9,1 | 36,0° | 2,5 m/s | Rival desprezo→deboche / Rafael irritação |
| Rafael ao jarro | 9,0–10 s | 2,70→2,99 | 9,1→8,6 | 38,1° | 1,6 m/s | Rafael curioso / Rival superior |

- O trecho de 1 s mais lento tem 0,49 m/s (1,1 s): a câmera nunca para.
- Desvio honesto: nos beats 4–6 a câmera do Jarro usa FOV de 36–38,5°, abaixo da faixa de 40–50° da regra nova.
  Ela não foi refeita, porque o pedido era só o trecho de teste. Num vídeo novo, a câmera já nasce dentro da faixa.

## 5. Tempos
- **Render dos 10 s com o rosto refinado: 977,0 s (3,26 s/quadro)**, CPU sem GPU (swangle), concorrência 4.
- Bundle: ~15 s. MP4 final: `out/piloto-r3.mp4` (1080x1920, 30 fps, yuv420p, h264 + narração AAC, 10,0 s; `out/ffprobe-r3.txt`).
- Render com o rosto antigo, mantido só para medir tempo: 931,0 s (3,10 s/quadro). O rig não pesou no render
  (a rodada 2 levou 948 s).
- Conversão para yuv420p com o áudio: 13,6 s.
