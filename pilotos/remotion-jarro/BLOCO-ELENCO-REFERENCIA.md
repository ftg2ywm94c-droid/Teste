# BLOCO — ELENCO IDÊNTICO À REFERÊNCIA (piloto Remotion + Three.js)

> Alvo visual único: `out/ref/elenco-referencia.jpg` (folha do Bruno: 8 closes do Rafael à esquerda, elenco à direita).
> Regra: **igual à referência em tudo**: forma, proporção, cor, material, luz, rosto, roupa, pose da folha, enquadramento.
> Onde houver dúvida, a imagem manda, não este texto. Nada de estilo toon/cel, nada de borda dourada, nada de contorno grosso.
> Vale só para o piloto e a cena de teste até o Bruno aprovar (a regra PERSONAGENS FIXOS do canal continua até lá).

## 1. Material e luz (o "acabamento 3D" da referência)
- Aparência de **vinil/massinha de colecionável** (render de estúdio), não desenho: sombreamento contínuo e macio, sem faixas de cor.
- Luz principal suave pela frente-esquerda-alto (~35° acima, ~30° à esquerda); preenchimento do céu frio e fraco; rebatimento
  do chão quente. Sombras de contato macias e curtas sob os pés; sombra projetada difusa para trás-direita.
- Brilho especular: **alto e pequeno** em membros pretos, sapatos e cabelo (vinil lustroso); **baixo e largo** na pele e nos
  tecidos (fosco acetinado). Leve brilho de borda claro (sheen), nunca dourado.
- Oclusão de ambiente visível nas dobras: pescoço sob a cabeça, axilas, entre pernas, sob o cabelo, sob a gola.
- Contorno: **fino e marrom-escuro (~1,5–2 px a 1080)**, só na silhueta. Sem contorno nas roupas do elenco da direita.
- Cor final neutra-quente de estúdio: fundo off-white `#f6f1ea`, sem gradação laranja, sem saturação extra.

## 2. Proporção (medida na folha; altura total = 100 %)
- **Rafael (feijão):** cabeça 34 % da altura (largura = 1,15 × largura do corpo); corpo-feijão 37 % (largura ≈ 0,8 × altura do
  feijão, mais largo embaixo, costura lateral visível); pernas + sapatos 29 %. Pescoço: nenhum, a cabeça encosta no feijão.
- **Elenco vestido:** cabeça 33–36 % (chibi), tronco 30 %, pernas 34 %. Ombros ≈ largura da cabeça. Hóspede um pouco mais
  esguia (cabeça 30 %), Hóspede 2 mais baixa e redonda.
- Cabeça: esfera levemente achatada nas laterais, bochechas cheias embaixo, **queixo largo e macio**; vista de frente mais larga
  embaixo do que em cima (forma de "pão de forma arredondado").
- Braço/perna do Rafael: palito preto lustroso, espessura ≈ 4 % da largura da cabeça, cotovelo/joelho sem junta visível (curva
  contínua). Mãos de luva preta de desenho animado (4 dedos gordinhos + polegar, punho fechado quando cerrado). Sapatos pretos
  ovais grandes (comprimento ≈ 40 % da largura da cabeça).

## 3. Rosto (todos)
- Pele **marfim/porcelana** `#f2ebe1`, sombra quente `#d9c6b4`; leve rubor rosado só nas bochechas (fraco, grande, difuso).
- **Nariz:** pequeno volume esculpido (bolinha baixa no centro, sem linha desenhada), visível pela luz.
- **Olhos:** pequenos-médios (largura ≈ 13 % da largura do rosto), ovais verticais, distância entre eles ≈ 1,2 × largura do olho,
  centro um pouco abaixo da metade da cabeça. Íris **marrom-escura grande** (~75 % do olho) com degradê para preto em cima,
  pupila preta, **1 brilho grande + 1 pequeno**. Esclera branca pouco visível. **Linha de cílios preta grossa só na pálpebra de
  cima**, 1 cílio curto no canto externo. Sem anel preto grosso em volta do olho. Pálpebra esculpida (relevo) quando semicerrado.
- **Sobrancelhas:** curtas, finas a médias, cor do cabelo um tom mais escuro, esculpidas em relevo (não só pintadas).
- **Boca:** pequena, linha fina marrom-avermelhada nas expressões calmas, com covinhas nos cantos; aberta: interior vermelho
  escuro, língua rosa, dentes de cima em faixa. Relevo de lábio/bochecha em volta (sulco nasolabial suave no sorriso).
- Expressões fortes (raiva, gargalhada, desprezo) ganham **relevo esculpido**: testa franzida, bochechas subindo, pálpebra apertada.

## 4. Cabelo
- Bloco esculpido sólido, lustroso, com **mechas sulcadas** acompanhando o penteado e risca lateral. Cobre topo e laterais até a
  altura das orelhas; franja varrida para o lado. Brilho especular em faixa sobre o topo. Nada de casca lisa em forma de tigela.

## 5. Elenco (folha da direita) — identidade fixa
| Personagem | Cabelo | Roupa | Pose da folha | Expressão |
|---|---|---|---|---|
| Rafael | castanho `#6a3c22`, risca à direita, franja varrida | feijão marfim com costura, gravata-borboleta vermelha | 8 closes da folha esquerda | ver §6 |
| Rival | preto `#1b1720`, topete alto para trás com mecha caindo | túnica transpassada magenta `#9c1c5a`, faixa dourada diagonal `#c8962e` + cinto com nó e pontas, calça preta | encostado de pernas cruzadas, aponta para a câmera | deboche |
| Prefeito | grisalho `#9e9a96`, penteado para trás/lado, costeletas | terno preto-azulado, camisa branca, gravata vermelha | mãos para trás, em pé firme | desconfiado (sobrancelha grossa grisalha, bigode cheio grisalho) |
| Bruno | preto curto sob boné preto aba curva | moletom cinza-azulado `#5c6d86` com capuz e cordões, bolso canguru, jeans azul, tênis branco | mão no bolso, joinha com a outra | alegre de boca aberta |
| Dono | castanho bagunçado com mechas | camisa branca de manga, avental marrom `#6e4526` de couro com alças, pano branco no braço, calça marrom | mãos na cintura | sorriso calmo |
| Hóspede | longo, ondulado, castanho-escuro `#2a1a14` até o peito | vestido roxo `#6b2f8f` evasê na altura do joelho, salto preto | mão no rosto, braço cruzado | sorriso suave, cílios longos, batom |
| Hóspede 2 | grisalho em coque alto | casaquinho rosa `#c99aa0` sobre blusa creme, saia verde-água `#2f8a7e` longa | mãos juntas na frente | sorriso de vó, óculos redondos finos |
| Motorista | castanho curto sob quepe azul-marinho com aba preta e emblema dourado | uniforme azul-marinho, botões dourados, gravata | inclinado, gesto de "por favor/vem" | sorriso |
| Cachorro | — | filhote caramelo `#c47a2c`, peito e focinho claros, orelhas caídas grandes, rabo levantado | sentado de frente | boca aberta, língua para fora, olhos grandes brilhantes |

## 6. Folha do Rafael (8 closes, ordem da imagem)
1 raiva (punhos erguidos, boca quadrada gritando com dentes) · 2 deboche (inclinado, aponta, sorriso de canto, olho semicerrado)
· 3 confiante (braços cruzados, sorriso fechado) · 4 pensando (mão no queixo, olhar para cima, boca pequena) · 5 desconfiado
(mãos na cintura, pálpebras baixas) · 6 gargalhada (olhos fechados em arco, boca aberta grande, mão na barriga) · 7 desprezo
(braços cruzados, cabeça de lado, boca torta para baixo) · 8 surpreso (salto, braços abertos, boca em O).

## 7. Enquadramento das folhas de comparação
- Câmera frontal na altura do peito, lente ~35 mm equivalente (pouca perspectiva), figura ocupando **75–80 % da altura do quadro**,
  pés com margem de 6 %. Fundo off-white liso, sombra de contato. Mesma ordem e mesma pose da referência, lado a lado.

## 8. Aceite
- Comparação lado a lado com a referência, mesma escala: proporção (±5 %), cor (ΔE visual pequeno), forma do cabelo, roupa e
  rosto. Rosto lido a 120 px. Onde não bater, listar no relatório com o quadro, sem esconder.
- Limite técnico declarado: a referência é um render de estúdio com escultura detalhada; em Three.js procedural chega-se perto
  em forma, cor, material e rosto. Relevo fino (rugas, costuras, mechas) depende de modelagem esculpida; ficará registrado o que
  ainda não empata.
