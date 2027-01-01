# Storyboard Blender — Tiro "Por que o médico deixa a bala dentro de você?" (32,0 s, voz Mark aprovada)

**Ferramentas e formato**
- Blender 5.2.6 LTS, Cycles CPU, sem animation-engine.
- Objeto-herói: projétil feito no Sculta (`sculta/projetil.glb`, Ø 9,0 x 15,5 mm, escala real conferida com régua na cena).
- Vídeo = voz + 0,20 s de entrada (o "Mas" cai aos **3,62 s**). Última palavra termina aos 29,91 s, depois a imagem final fica 2,1 s → **32,0 s = 960 quadros a 30 fps**.

**Regras do vídeo**
- Rótulos: 0. Números exatos: 0.
- Sem gore: sem sangue esguichando e sem rosto. **A arma aparece no 1º segundo (pedido do Bruno, 01/01)**: só a boca do cano, genérica, sem marca e sem pessoa segurando. Há risco de restrição de idade no YouTube.
- Estilo abelha: só a coxa, em macro. Nenhum personagem de corpo inteiro.
- Sem música, como na flecha: só voz (−14 LUFS) e efeitos 6–10 dB abaixo, com ducking. Se preferir música mínima, é só dizer.
- Legendas de 1–2 palavras na faixa inferior segura (y ≈ 1640 de 1920), nunca sobre a bala.

## Dois mundos, um só bloco contínuo
- **W0 — o tiro (0,00–2,30 s):** a frente de uma pistola genérica (Sculta, sem marca); a bala em voo num fundo de rua de bairro desfocado; luz de dia.
- **W1 — a coxa por fora (macro)**
  - bloco da coxa (~14 cm) com a mesma pele do personagem fixo (poros, pelos finos, SSS);
  - barra de bermuda jeans desfocada no alto do quadro e sala desfocada ao fundo;
  - luz de dia suave, janela à esquerda, rim light na bala.
- **W2 — a coxa em corte (o raio-X)**
  - o mesmo bloco abre em seção, sem corte seco;
  - camadas: epiderme bege-rosada, derme rosa, gordura amarela, músculo vermelho com fibras e fêmur marfim poroso ao fundo (a bala nunca toca o osso);
  - luz própria dentro do corte, sombras nunca pretas.
- **Cores fixas no vídeo inteiro**
  - bala: cobre;
  - túnel esmagado: vermelho escuro úmido;
  - cicatriz: branco-perolado fibroso;
  - sujeira: grãos marrons e fiapos;
  - bactérias: bastonetes translúcidos verde-oliva, em tamanho exagerado.

**Cortes secos: 0.** Tudo é câmera viajando: do cano, junto da bala, até a coxa, e depois o bloco abrindo e fechando.
- **Cena do gancho:** beat 1.
- **Cena mais escura:** beats 3–6 (interior do músculo). Testada com brilho de 50%.

## Beats palavra por palavra (tempo no vídeo, palavra de chegada entre parênteses)

| # | Tempo | Narração | Imagem | Câmera (números) | Frame-herói | Contato e física | Som |
|---|---|---|---|---|---|---|---|
| 1a | 0,00–1,20 | "Isso é o que acontece (1,35)" | **Pedido do Bruno (01/01): a bala sai da arma e viaja, como a flecha.** Câmera lenta extrema. O 1º quadro já mostra a boca do cano de uma pistola genérica (sem marca, feita no Sculta), em macro, de três-quartos, com a bala já saindo. Junto saem gás e um clarão curto e pequeno. Ninguém segura a arma em cena; só a frente do ferrolho e o cano. | M1 0,00→1,35 pico_suave: recuo lateral de 4 cm acompanhando a bala, escala 1,00→1,10. | **0,50 s:** a bala saindo do cano, com o gás (candidato a thumb) | A bala sai pelo centro do cano sem tocar a borda (folga medida); o gás é volume/partícula com fumaça que se abre | Estampido abafado, grave, em câmera lenta |
| 1b | 1,20–2,30 | "quando você leva (2,15)" | A bala viaja girando sobre o eixo, como a flecha no voo. A câmera corre ao lado dela, perto, e o fundo (rua e muro desfocados) rola. A coxa aparece desfocada à frente, crescendo. | M2 1,05→2,20 pico_suave: travelling paralelo à bala (deslize ←, o único movimento linear é a rolagem do fundo), escala 1,10→1,18. | 1,80 s: a bala em voo, grande, com o fundo em rolagem | A bala gira em volta do próprio eixo (as estrias do cano); a trajetória é reta e cai de leve com a gravidade | Zumbido grave da bala passando |
| 1c | 2,30–3,50 | "um tiro (2,39) na coxa (2,82)." | A câmera desacelera e a bala chega à pele da coxa em macro. No "tiro", a ponta encosta e a pele afunda em cone antes de furar. No "coxa", a bala entra e a pele fecha em volta dela. | M3 1,95→2,82 pico: push-in 1,18→1,45 chegando no "coxa", deslize → 1,5 cm (alterna com o M2). | **2,60 s:** a bala encostada na pele que afunda (thumb-1) | A pele cede antes de furar (deformação por proxy); a bala nunca fica dentro da pele sem o furo aberto; `check_contact` a cada quadro em 2,2–3,2 s | Impacto seco abafado no 2,82 |
| 2 | 3,50–7,40 | "Mas (3,62), muitas vezes (4,85), o médico nem tira a bala (7,33)." | W1→W2 sem corte: o bloco abre em seção a partir da entrada; a bala avança devagar pela gordura e entra no músculo. | M3 2,90→4,85 pico, pull-out de revelação 1,45→1,00, chegando no "vezes". M4 4,20→7,33 pico_suave, escala 1,00→1,10, deslize ← 3 cm (alterna com o M1). | 6,80 s: as camadas visíveis e a bala no meio do músculo | Seção limpa, sem a câmera atravessar a pele; a bala empurra as fibras (deslocamento), não passa por dentro delas | Rasgo de pano fino abafado na abertura da seção |
| 3 | 7,40–9,70 | "A bala esmaga (8,08) um túnel no músculo (9,12)." | W2: as fibras atrás da bala ficam esmagadas, num túnel vermelho-escuro úmido (cavidade permanente). | M5 6,80→9,12 pico_suave, acompanhando a bala: escala 1,10→1,22 e subida de 1,5 cm (troca o deslize por subida). | **8,90 s:** a bala grande no túnel com as fibras esmagadas (thumb-2) | O túnel só existe onde a bala já passou; as fibras se deformam em volta, nada atravessa | Esmagamento úmido curto, fibroso |
| 4 | 9,70–13,50 | "Em volta, o tecido estica (11,39) de uma vez, e volta (12,86)." | O músculo em volta do túnel infla de uma vez, como um balão (cavidade temporária), e volta, com ondulação amortecida. Sem sangue esguichando. | M6 9,40→11,39 pico, pull-out 1,22→1,00, chegando no "estica". M7 11,00→13,40 pico_suave, escala 1,00→1,10, deslize → 2 cm. | 11,40 s: o músculo no pico do estiramento | Deformação por shape key, volume preservado, volta com easing e 2 oscilações amortecidas | Estiramento elástico grave + estalo suave na volta |
| 5 | 13,50–15,90 | "Ela para (13,91) ainda dentro da coxa (15,20)." | A bala desacelera e para entre as fibras; o fêmur marfim fica desfocado ao fundo, sem contato. | M8 13,00→15,20 freio, push-in 1,10→1,30 até a bala. | 15,20 s: a bala parada, com o osso ao fundo | A desaceleração segue a curva freio; a bala para com as fibras apertando em volta; a folga até o osso é medida no relatório | Baque surdo curto no 13,91 |
| 6 | 15,90–18,60 | "A bala leva sujeira e bactérias (17,18) para dentro." | Close da bala e da parede do túnel: grãos de sujeira e fiapos grudados; bastonetes translúcidos verde-oliva, exagerados, no túnel. | M9 15,20→17,18 pico_suave, push-in 1,30→1,45 e descida de 1 cm. | 17,20 s: a bala com a sujeira grudada | As partículas ficam presas na superfície (grudadas), não flutuam | Crepitar granulado bem baixo |
| 7 | 18,60–21,10 | "Por isso, o médico limpa a ferida (20,41)." | O corte fecha; a câmera sobe para fora da pele (W1). Mão de luva azul (só a mão, sem rosto) com seringa de soro: jato de água na entrada da ferida; gaze absorvendo; a água escorre com gravidade. | M10 18,00→20,41 pico, pull-out 1,45→1,00 e subida para fora do bloco, pelo caminho aberto da seção (sem atravessar a pele). | 20,40 s: o jato de soro entrando na ferida | A água é simulada com partículas e gravidade; a mão é checada com `check_corpo` (dedos × dedos, luva × seringa); seringa presa à mão | Jato curto de seringa + gotejar |
| 8 | 21,10–24,00 | "Mas cavar atrás dela (22,12) rasgaria mais músculo (23,37)." | A seção reabre. Uma pinça translúcida ("fantasma", cinza-azulado a 35%) desenha o caminho até a bala, e as fibras boas no caminho ficam com um brilho vermelho, mostrando o que rasgaria. A pinça some. A bala não se move. | M11 20,50→22,12 pico_suave, push-in para dentro da seção 1,00→1,25, deslize ← 2 cm. M12 22,00→23,37 pico_suave, escala 1,25→1,35 e subida de 1 cm. | 23,00 s: a pinça fantasma e as fibras marcadas | A pinça fantasma não toca nada (ela é só o caminho); contato conferido mesmo assim | Tilintar metálico suave, abafado |
| 9 | 24,00–25,40 | "Então ela fica (24,69)." | A câmera contorna a bala parada. | M13 23,40→24,69 pico_suave, órbita de 25° em volta da bala, escala 1,35→1,40. | 24,70 s: a bala parada, de perfil | Órbita sem entrar na geometria (raio mínimo conferido) | Silêncio + grave leve |
| 10 | 25,40–32,00 | "E o corpo envolve a bala numa casca de cicatriz (27,87), que a prende ali (29,91)." | Time-lapse: tecido branco-perolado fibroso cresce a partir das fibras e fecha uma casca em volta da bala; o túnel se fecha atrás dela. No fim, a bala presa na casca dentro da coxa (fecha o loop com o 1º quadro). | M14 24,80→27,87 pico, pull-out 1,40→1,05 chegando no "cicatriz". M15 27,20→32,00 pico_suave, deriva 1,05→1,13, deslize → 1,5 cm. | **30,50 s:** a bala dentro da casca de cicatriz (thumb-3) | A casca cresce só por fora da bala, encostando sem atravessar; o túnel fecha por deformação, sem pular quadros | Rangido fibroso lento; fim limpo |

**Regras da câmera em todos os beats**
- Nenhum movimento é linear.
- Vizinhos se sobrepõem 0,3–1,3 s.
- O deslize alterna ou troca por subida/descida.
- O `camtest` (vale entre picos de 10–85%) roda antes dos quadros de teste e vai no relatório.

## Thumbnails (Seção 15)
- **thumb-1** (externo), 2,60 s: bala encostando na pele que afunda.
- **thumb-2** (interior), 8,90 s: a bala no túnel de fibras esmagadas.
- **thumb-3** (interior), 30,50 s: a bala presa na casca de cicatriz.

Os três saem do render limpo, com o sujeito em 40–60% da altura, margem de 8% e conferência a 120 px.

## Materiais e texturas (CC0, fonte e licença no relatório)
- **Bala:** metal PBR do ambientCG (o mesmo tipo usado na flecha), tingido de cobre por nó, com micro-riscos.
- **Pele:** a do personagem fixo, com os poros e o SSS aprovados.
- **Camadas do corte:** as do arrepio e do espinho.
- **Feitos no Blender (procedurais):** músculo com fibras, fêmur poroso, cicatriz perolada, sujeira, bactérias e soro.
- **Jeans desfocado:** tecido CC0 do ambientCG.

## Reaproveitado × novo
- **Reutiliza:** pele e camadas do corte; a mão do rig do personagem fixo (com luva); `camtest`, `check_contact`, `check_corpo`; render por cena; legenda, overlay, montagem e mixagem da flecha.
- **Novo:**
  - o projétil (Sculta);
  - a frente da pistola (Sculta), com gás e clarão de saída;
  - o bloco da coxa com o fêmur;
  - o túnel animável;
  - a cavidade temporária (shape keys);
  - a casca de cicatriz crescendo;
  - a seringa com o jato de soro;
  - a pinça fantasma.

## Ordem de produção (a próxima etapa espera o seu ok)
1. **Quadros de teste** em 1080x1920, com `check_contact`, `check_corpo` (na mão de luva), zoom nos contatos e teste de brilho em 50%:
   - T0: beat 1a, a bala saindo do cano (gancho);
   - T1: beat 1c, bala afundando a pele;
   - T2: beat 3, túnel no músculo (cena mais escura);
   - T3: beat 4, pico da cavidade temporária;
   - T4: beat 7, luva + jato de soro;
   - T5: beat 10, casca de cicatriz.
2. Depois do seu ok: animação, rascunho 540x960 completo, relatório (câmera, contato, Seção 16, loudness, efeitos) e ffprobe.
3. Render final 1080x1920 só com a sua aprovação explícita. Nada é postado.

**Fila de máquina:** os quadros de teste do tiro só rodam quando o render do rascunho da flecha terminar. Nunca dois pesados ao mesmo tempo.
