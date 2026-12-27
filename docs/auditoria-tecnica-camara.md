# Auditoria técnica: 6 recursos de render (câmara de ar v2)

Data: 27/12/2026. Pedido do Bruno: responder item a item, com o lugar no código, os valores e o frame de prova,
e configurar o que faltava no projeto da câmara sem pesar o render sem GPU.

Máquina: contêiner sem GPU. O render roda em Chromium headless com SwiftShader (`--gl=swangle`, WebGL no processador).

## Projetos auditados

| Projeto | Onde fica |
|---|---|
| Câmara de ar | `pilotos/remotion-jarro/src/camara/` (Remotion + three.js). Os 6 recursos ficam em `src/camara/fx.ts`. |
| Piloto Jarro | `pilotos/remotion-jarro/src/Piloto.tsx` (Remotion + three.js). Já estava finalizado e não foi mexido. |
| animation-engine | `nocodehack/animation-engine` (Python + ModernGL). Usada nos vídeos da vila, Pagou caro, Perdeu, Torre e Jarro canal. Não foi mexida. |

## Como ligar e desligar cada recurso

A composição `Camara` aceita a prop `fx`, uma lista de itens separados por vírgula: `inst,pbr,refl,bloom,vol,grade`.
- Sem a prop, todos os seis ficam ligados.
- Com a prop, liga só o que estiver na lista.

A prop `debug=1` liga um painel com o número de draw calls, de triângulos e de malhas instanciadas.

Exemplo de quadro com todos os itens menos o reflexo:

```
npx remotion still build2 Camara x.png --frame=45 --props='{"fx":"inst,pbr,bloom,vol,grade"}' --gl=swangle
```

## Tabela-resumo

| # | Item | Câmara antes | Câmara agora | Piloto Jarro | animation-engine |
|---|---|---|---|---|---|
| 1 | Instanciamento procedural | não tinha | ligado | não tem | só nas partículas (spray) |
| 2 | Textura PBR com mapas completos | tinha | ligado (4–5 mapas por material) | tinha (cor, normal e rugosidade) | não tem (o material é pintado no shader) |
| 3 | Reflexos planares | não tinha | ligado | não tem | não tem |
| 4 | Bloom emissivo | não tinha | ligado | não tem | tem, no `finish.frag.glsl` |
| 5 | Luz volumétrica | não tinha | ligado (cones) | não tem | tem raios de luz em tela, só na cena de amanhecer |
| 6 | Color grading | só ACES 1,05 | ligado | ACES 1,18 | tem, no `finish.frag.glsl` |

Na câmara, todos os seis recursos estão ligados no render da prévia v2.

## Frames de prova

Ficam em `docs/auditoria/`.

| Arquivo | O que mostra |
|---|---|
| `prova-6-itens-liga-desliga.jpg` | Grade 6×2. Linha de cima: o item ligado. Linha de baixo: o mesmo quadro e a mesma câmera, só com aquele item desligado. |
| `<item>-ligado-x-desligado.jpg` | Um par por item, em tamanho maior: à esquerda ligado, à direita desligado. |
| `prova-instancing-drawcalls.jpg` | Painel `debug` com draw calls e triângulos, com e sem instanciamento. |
| `custo-render-tempos.tsv` | Tempos brutos do teste de custo. |

Para mostrar cada efeito de perto, os quadros de prova usam uma câmera de inspeção (prop `cam`). O quadro do
color grading usa a câmera do próprio filme.

| Item | Quadro | Câmera |
|---|---|---|
| inst | 300 | p [-2,2, 3,5, 3,1], mira [1,0, 1,0, -1,6], fov 62 |
| pbr | 300 | p [-1,4, 1,35, 1,4], mira [-2,6, 0,55, 0,1], fov 45 |
| refl | 45 | p [-2,6, 0,85, -2,9], mira [2,4, 0,25, -6,6], fov 52 |
| bloom | 1080 | p [0,0, 1,7, 1,9], mira [1,4, 2,5, -2,0], fov 55 |
| vol | 45 | p [0,3, 1,9, -2,9], mira [1,5, 2,7, -7,5], fov 58 |
| grade | 1500 | câmera do filme |

---

## 1. Instanciamento procedural

**Antes:**
- Câmara: não tinha. Cada parafuso, rebite, degrau, luminária e folha era uma malha separada.
- Piloto Jarro: não tem.
- animation-engine: só as partículas de spray são desenhadas com `instances=` (`engine/renderer/__init__.py:257`).

**Agora (câmara):**
- `src/camara/fx.ts:31`, função `instanciar(W, animados)`:
  - junta as malhas estáticas que têm a mesma geometria (tipo e parâmetros) e o mesmo material;
  - cada grupo com pelo menos `VAL.inst.minimo = 6` malhas vira um único `THREE.InstancedMesh`;
  - fica de fora tudo o que é transparente e os subgrupos animados (porta, válvula, ponteiro, ventilador, pessoas).
- `src/camara/fx.ts:52`, função `folhasProcedurais(area, mat)`:
  - espalha `VAL.folhas.n = 360` folhas com semente 11 numa área da calçada e da rua (x de -14 a 14, z de -8,15 a -11,0);
  - cada folha tem tamanho, giro e cor próprios (cor por instância);
  - tudo sai em um único draw call.
- Chamado em `src/camara/Camara.tsx:101-103`.

**Números** (painel `debug`, 1080x1920):

| Medida | Desligado | Ligado |
|---|---|---|
| Malhas juntadas | — | 358 malhas viram 8 InstancedMesh |
| Objetos desenháveis | 1021 | 684 (já contando as 360 folhas e os cones) |
| Draw calls em t = 1,5 s (galpão) | 1788 | 1159 (-35 %) |
| Draw calls em t = 36 s (câmara) | 1855 | 1205 (-35 %) |
| Triângulos | ~120 mil | ~145 mil (as folhas e os cones são novos) |

**Prova:**
- `docs/auditoria/inst-ligado-x-desligado.jpg`: o quadro fica igual, o que é o certo, porque o instanciamento não muda a imagem.
- `prova-instancing-drawcalls.jpg`: mostra a contagem de draw calls caindo.

**Custo (honesto):** sem GPU, ligar o instanciamento deixa o render **5,6 s mais lento a cada 30 quadros** (+0,19 s
por quadro). Os motivos:
- no SwiftShader o draw call é barato e o gargalo é pintar os pixels;
- as 360 folhas novas e a sombra do conjunto instanciado, desenhada inteira em cada mapa de sombra, custam mais do
  que os draw calls economizados.

O ganho real aparece com GPU (prévia no navegador, render em máquina com placa de vídeo). Ficou ligado porque é por
causa dele que as folhas do mundo exterior existem.

## 2. Textura PBR com mapas completos

**Antes:**
- Câmara: já tinha, pela biblioteca de cenário (`src/biblioteca/modulos.ts`, tabela `MATERIAIS` na linha 12 e função `mat()` na linha 43).
- Piloto Jarro: tem cor, normal e rugosidade (`src/Piloto.tsx:81`).
- animation-engine: não usa mapas. A cor e o relevo são pintados no shader (`model.frag.glsl`, `look.glsl`).

**Agora (câmara):** 15 materiais CC0 de Poly Haven e ambientCG. A fonte e a licença estão em
`public/biblioteca/tex/FONTES.json` (por material: fonte, id, url e licença CC0 1.0), e a lista de mapas está em `public/biblioteca/tex/mapas.json`:

| Material | Mapas |
|---|---|
| asfalto, casca_arvore, concreto_piso, folhagem, ferro_enferrujado, brita, chapa_azul, madeira | cor, normal, rugosidade, AO |
| chapa_xadrez, metal_pintado, faixa_alerta | cor, normal, rugosidade, metal, AO |
| grade_piso | cor, normal, rugosidade, metal, alfa (vazado) |
| aco_placas, aco_escovado | cor, normal, rugosidade, metal |
| concreto_pintado | cor, normal, rugosidade |

**O que não tem:** mapa de altura/deslocamento. Ele só funciona com malha muito subdividida, e isso multiplicaria os
triângulos e o tempo de render no processador. O relevo vem do mapa normal. `aco_placas`, `aco_escovado` e
`concreto_pintado` vêm sem AO porque o pacote CC0 original não traz esse mapa.

**Valores:**
- `MeshStandardMaterial` com `map`, `normalMap`, `roughnessMap`, `metalnessMap` e `aoMap` (`modulos.ts:48`);
- reflexo do ambiente (`envMapIntensity`) por material, entre 0,3 e 1,2 (tabela `MATERIAIS`);
- escala do normal 1,0 por padrão, ajustável por peça (`relevo`);
- repetição da textura (`tile`) entre 0,6 e 3,0 m por repetição, conforme o tamanho real da peça.

**Prova:** `docs/auditoria/pbr-ligado-x-desligado.jpg`. Ligado aparecem as chapas com rebites, o desgaste e o brilho
variando. Desligado, `semPBR()` (`fx.ts:68`) tira os mapas e a parede vira cinza liso.

**Custo:** é o item mais caro.

| Trecho | Custo a cada 30 quadros | Custo por quadro |
|---|---|---|
| Galpão | 31,3 s | 1,04 s |
| Câmara | 42,6 s | 1,42 s |

Ficou ligado: sem ele o cenário volta a ser a "parede chapada" que o Bruno reprovou.

## 3. Reflexos planares

**Antes:** nenhum dos três projetos tinha.

**Agora (câmara):**
- `src/camara/fx.ts:72`, função `pisoReflexivo(w, d, W, H)`:
  - é um `Reflector` do three.js, que renderiza a cena espelhada a partir do plano do piso;
  - o shader foi trocado para misturar o reflexo sobre o epóxi, com Fresnel.
- Colocado em `Camara.tsx:106`:
  - piso do galpão de 13,9 x 5,5 m, centro em (0; 0,012; -5,2);
  - fica 2 mm acima da camada de piso, que termina em y 0,01.

**Valores** (`VAL.refl`):
- resolução 0,35 da tela (378x672 na prévia);
- opacidade 0,22;
- Fresnel 3,0, ou seja, reflete mais olhando rente ao chão e quase nada olhando de cima;
- cor branca.

**Prova:** `docs/auditoria/refl-ligado-x-desligado.jpg`. Ligado, o carro vermelho, a parede e a bandeira aparecem
refletidos e esmaecidos no piso. Desligado, o piso fica fosco.

**Custo:**

| Trecho | Custo a cada 30 quadros | Custo por quadro |
|---|---|---|
| Galpão | 1,2 s | 0,04 s |
| Câmara | 10,2 s (dentro do ruído de ±8 s) | — |

O reflexo só existe no galpão. Dentro da câmara o Reflector fica fora do quadro e o three.js pula esse render.

## 4. Bloom emissivo

**Antes:**
- Câmara: não tinha.
- Piloto Jarro: não tem.
- animation-engine: tem, em `engine/renderer/shaders/finish.frag.glsl:37-43`:
  - soma os mips 2 a 7 acima do limiar 0,877, com peso 0,057;
  - tem um termo extra quente acima de 1,25 no canal vermelho, com peso 0,169.

**Agora (câmara):** `src/camara/fx.ts:116`, função `montarComposer`, com `UnrealBloomPass` entre o RenderPass e o
OutputPass. O render roda em HalfFloat, então o brilho acima de 1,0 sobrevive até o bloom.

**Valores** (`VAL.bloom`):
- força 0,45;
- raio 0,35;
- limiar 2,2 em HDR linear;
- cadeia de mips a partir de 1/2 da resolução.

O limiar alto faz só o que é emissivo de verdade brilhar:

| Fonte | Intensidade emissiva |
|---|---|
| Faixas de luz do teto | 3,4 |
| LEDs de parede | 3,0 |
| LED do sensor | 3,0 |
| Giroflex | 2,8 a 4,0, pulsando |
| Alarme vermelho | — |

Placa de metal e chapa xadrez ao sol não estouram. Testamos limiar 1,05 e 1,6: estourava o piso.

**Prova:** `docs/auditoria/bloom-ligado-x-desligado.jpg`, quadro 1080, na luz vermelha. Ligado, a faixa do teto e o
giroflex têm halo. Desligado, ficam secos.

**Custo:**

| Trecho | Custo a cada 30 quadros | Custo por quadro |
|---|---|---|
| Galpão | 5,2 s | 0,17 s |
| Câmara | -2,8 s (dentro do ruído; o custo real é parecido com o do galpão) | — |

## 5. Luz volumétrica

**Antes:**
- Câmara: não tinha.
- Piloto Jarro: não tem.
- animation-engine: tem raios de luz em tela (`finish.frag.glsl`, bloco `shafts`):
  - 12 amostras, peso 0,009;
  - só liga quando `dawn > 0,5` (cenas de amanhecer).

**Agora (câmara):** cones de luz feitos de geometria, sem ray-marching, porque ray-marching seria pesado demais no
processador.
- `src/camara/fx.ts:95`, função `coneLuz(rTopo, rBase, alt, cor)`:
  - cone aberto com shader aditivo;
  - some na silhueta (`pow(|N·V|, 1,6)`), apaga com a altura e tem um ruído lento de poeira no ar.
- Colocados em `Camara.tsx:109-113`:

| Onde | Quantidade | Tamanho (topo → base, altura) | Cor |
|---|---|---|---|
| Luminárias do galpão | 8 | 0,3 → 1,25 m, 4,45 m de altura, esticados 2x no eixo x | 0xfff1df |
| Faixas de luz da câmara | 2 | 0,1 → 0,7 m, 3,9 m | 0xe6efff |
| Spot sobre a cadeira | 1 | 0,07 → 1,25 m, 4,0 m | 0xf3f7ff |

**Valores** (`VAL.vol`):
- opacidade 0,16 no galpão;
- dentro da câmara a opacidade é multiplicada por 0,6, para não lavar o rosto no close;
- ruído 0,35;
- os cones da câmara seguem a cor do alarme e pulsam junto com ele (35 %).

**Prova:** `docs/auditoria/vol-ligado-x-desligado.jpg`. Ligado, os feixes descem das luminárias no ar do galpão.
Desligado, a luz só aparece no chão.

**Custo:**

| Trecho | Custo a cada 30 quadros | Custo por quadro |
|---|---|---|
| Galpão | 10,8 s | 0,36 s |
| Câmara | -0,6 s (ruído) | — |

O custo vem da sobreposição de pixels transparentes perto da câmera.

## 6. Color grading

**Antes:**
- Câmara: só tone mapping ACES, exposição 1,05 (`Camara.tsx:94`).
- Piloto Jarro: ACES 1,18 (`Piloto.tsx:472`).
- animation-engine: tem, no fim do `finish.frag.glsl`:
  - contraste 1,063 em torno de 0,43;
  - sombra levantada para o azul (+0,014; 0,019; 0,042);
  - ombro suave acima de 0,891;
  - vinheta 0,33;
  - grão 0,014.

**Agora (câmara):** `src/camara/fx.ts:104`, ShaderPass `GRADE`, aplicado depois do OutputPass, já em sRGB.

**Valores** (`VAL.grade`):

| Parâmetro | Valor |
|---|---|
| Lift | [0,008; 0,008; 0,012] |
| Gamma | [1,0; 1,0; 0,99] |
| Gain | [1,02; 1,01; 0,99] |
| Saturação | 1,06 |
| Contraste | 1,06 |
| Vinheta | 0,22 |

São valores pequenos de propósito: a regra de COR trava o padrão realista da rodada 1, sem laranja forte. O grade só
assenta o preto, aquece de leve o meio-tom e fecha as bordas.

**Prova:** `docs/auditoria/grade-ligado-x-desligado.jpg`, quadro 1500, câmera do filme. Ligado, o preto é mais firme e
a borda mais escura. Desligado, a imagem fica um pouco lavada.

**Custo:**

| Trecho | Custo a cada 30 quadros | Custo por quadro |
|---|---|---|
| Galpão | 0,9 s | 0,03 s |
| Câmara | 7,3 s (ruído) | — |

É um único passe de tela cheia.

---

## Custo de render: medição

**Método:**
- 30 quadros a 1080x1920, `--concurrency=4`, mesmo bundle.
- Dois trechos: o galpão (quadros 0–29, com reflexo e luminárias) e a câmara na luz vermelha (quadros 1080–1109).
- Cada configuração desliga um item só.
- O tempo inclui cerca de 8–10 s de inicialização: um único quadro leva 10,6 s.
- A configuração "todos" foi repetida para medir o ruído:
  - galpão: 106,3 s e 106,2 s (±0,1 s);
  - câmara: 128,2 s e 136,3 s (±8 s, porque a luz vermelha pulsa e a inicialização varia).

Diferenças abaixo de 8 s no trecho da câmara não dão para separar do ruído.

| Configuração | Galpão (30 q) | Câmara (30 q) | Custo do item, galpão | Custo do item, câmara |
|---|---|---|---|---|
| todos ligados | 106,2 s | 132,3 s (média) | — | — |
| sem inst | 100,6 s | 126,7 s | +5,6 s (+0,19 s/q) | +5,6 s (ruído) |
| sem pbr | 74,9 s | 89,7 s | **+31,3 s (+1,04 s/q)** | **+42,6 s (+1,42 s/q)** |
| sem refl | 105,0 s | 122,1 s | +1,2 s (+0,04 s/q) | +10,2 s (ruído) |
| sem bloom | 101,1 s | 135,1 s | +5,2 s (+0,17 s/q) | -2,8 s (ruído) |
| sem vol | 95,5 s | 132,9 s | +10,8 s (+0,36 s/q) | -0,6 s (ruído) |
| sem grade | 105,4 s | 125,0 s | +0,9 s (+0,03 s/q) | +7,3 s (ruído) |
| nenhum | 47,7 s | 68,4 s | **+58,5 s (+1,95 s/q)** | **+63,9 s (+2,13 s/q)** |

**Leitura:**
- Com todos ligados, um quadro de prévia custa cerca de 3,3 s (galpão) a 4,1 s (câmara) de relógio, com 4 processos.
- O filme de 1722 quadros fica em cerca de 100–115 min.
- Com tudo desligado ficaria em cerca de 50 min.
- Quase metade do custo é o PBR, que é justamente o que dá textura ao cenário.
- Reflexo, bloom e grade juntos custam menos de 0,25 s por quadro.
- A soma dos itens separados (+55 s no galpão) bate com o "nenhum" (+58,5 s).

Um GPU tiraria quase todo esse custo; neste contêiner não há placa de vídeo.

**Não configurado de propósito:**

| Recurso | Por quê |
|---|---|
| Ray-marching volumétrico | Custo alto demais no processador. Os cones fazem o papel. |
| SSR (reflexo em tela) | O reflector planar resolve o único piso brilhante, mais barato. |
| GTAO na câmara | O Piloto Jarro usa, mas na câmara somaria cerca de 1 s por quadro. A sombra de contato já vem do mapa de sombras suave e do AO das texturas. |
