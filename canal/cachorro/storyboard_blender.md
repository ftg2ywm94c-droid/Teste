# Storyboard Blender — Cachorro "Nunca puxe a perna da mordida" (31,0 s, voz Mark, texto do Bruno sem alteração)

> **APROVADO pelo Bruno (02/01/2027).** Próximo: modelo do cachorro → quadros de teste T1–T6 (1080x1920) → prévia 540x960.

**Ferramentas e formato**
- Blender 5.2.6 LTS, Cycles CPU, sem animation-engine.
- Vídeo = voz + 0,20 s. O "Mas" cai aos **3,19 s**. A última palavra termina aos 29,32 s, depois vem 1,7 s fechando o loop no quadro da abertura → **31,0 s = 930 quadros a 30 fps**.

**Regras do vídeo**
- Rótulos: 0. Números exatos: 0.
- Sem música. Voz em −14 LUFS e efeitos 6–10 dB abaixo, com ducking. **Todo efeito é gerado no ElevenLabs** (regra nova do CLAUDE.md).
- Legendas de 1–2 palavras na faixa inferior segura, nunca sobre os dentes nem sobre a panturrilha.

**Personagem:** o fixo, `assets/personagem-raio-x.blend`, com a camiseta "Raio X / Curioso" em pano simulado e a marca nas costas.
- Corrida de corpo inteiro (exceção do Bruno), com os pés plantados por IK, no asfalto.
- Base da corrida: captura de movimento real CMU, a mesma fonte da skill de história. Ajustada ao rig, sem mexer no rosto, nas proporções nem no rig. Checagem com `check_corpo` no corpo inteiro.

**Cachorro (tudo no Blender):** vira-lata caramelo de porte médio (~20 kg), pelo curto com fios de cabelo (hair curves), focinho escuro, orelhas médias, caninos curvos, gengiva rosa e língua.
- Não achei modelo CC0 realista de cachorro em fonte confiável, então **modelo e faço o rig eu mesmo**. Se aparecer um CC0 com licença clara, registro fonte e licença antes de usar.
- Galope com ciclo real: patas plantadas (pata deslizando reprova o quadro), coluna flexionando e rabo rígido para trás.
- Expressão: dentes à mostra e focinho enrugado, assustado e territorial, sem virar monstro.

**Cenário:** rua de bairro brasileiro (asfalto, meio-fio, calçada, muro com portão de grade, poste, placa "cuidado com o cachorro").
- Peças duras no **Sculta** (portão, placa, fivela da coleira, poste, meio-fio), importadas em escala real.
- Resto no Blender. Luz de dia, fim de tarde, com HDRI de rua CC0 da Poly Haven.

**Cores fixas no vídeo inteiro**
- pelo: caramelo;
- gengiva: rosa;
- sangue: vermelho vivo úmido;
- músculo: vermelho com fibras;
- pele: a do personagem;
- saliva: transparente com brilho.

- **Cena do gancho:** beat 1 (macro da mordida).
- **Cena mais escura:** o interior do beat 5. Testada com brilho de 50%.
- **Cortes secos: 0.** As passagens são o rebobinar (efeito contínuo), as órbitas e o push-in até o corte.

## Beats palavra por palavra (tempo no vídeo)

| # | Tempo | Narração (palavra de chegada) | Imagem | Câmera (números) | Frame-herói | Contato e física | Som (ElevenLabs) |
|---|---|---|---|---|---|---|---|
| 1 | 0,00–0,60 | "Um cachorro (0,27)" | **O 1º quadro já é a mordida:** macro fechado dos caninos cravados na panturrilha, a pele afundando em volta dos dentes, a saliva esticando em fios. | Distância de 25 cm, lente 85 mm, altura de 0,35 m (altura da panturrilha). Deriva 0,00→0,60: escala 1,00→1,04, deslize → 0,5 cm. | **0,30 s:** dentes cravados com saliva (thumb-1) | Os caninos entram só até o que o roteiro mostra; os outros dentes só encostam; a pele cede em volta (proxy); a saliva liga a boca e a perna | Rosnado abafado, mordida úmida |
| 2 | 0,60–1,10 | "morde (0,83)" | **Rebobina por 0,5 s:** a mordida se desfaz, o cachorro recua, a imagem corre para trás com leve distorção. | Pull-out invertido 1,04→0,80 (pico, de trás para a frente), com distorção radial de 2% no pico. | — | O tempo volta com as mesmas trajetórias físicas ao contrário | Rebobinar baixo, sob a voz |
| 3 | 1,10–4,30 | "sua perna (1,55) e não solta (2,37). Mas (3,19) o perigo não é…" | **Corrida:** o personagem corre na rua (portão de grade e muro ao fundo). Aos 1,50 s o cachorro entra pelo fundo do quadro, focinho baixo e orelhas para trás, e vai se aproximando. | M1 1,10→4,30 pico_suave: **órbita de 180° em volta da panturrilha, raio de 1,2 m, altura de 0,6 m**, começando de lado (altura da cintura) e terminando atrás. A câmera acompanha a corrida a ~3,2 m/s; o fundo rola. | 2,40 s: o personagem correndo e o cachorro atrás | Pés plantados sem patinar; patas plantadas; `check_corpo` a cada quadro; pano da camiseta atrasado 2–4 quadros (Seção 16) | Passos no asfalto, patas correndo, respiração ofegante |
| 4 | 4,30–7,30 | "o dente (4,46) entrando (4,79). É o que acontece quando você puxa (7,10)." | **A mordida de verdade:** o cachorro alcança e morde a panturrilha. **Câmera lenta de 0,25x por 0,5 s (4,40–4,90 s de vídeo = 0,125 s reais)**. Tremida curta no impacto. Aos 4,79 s o enquadramento é **o mesmo do 1º quadro** (fecha o loop). Até 7,30 s, a perna tenta ir para a frente e o dente segura. | M2 3,90→4,79 pico: push-in do raio de 1,2 m até 25 cm, chegando no "entrando". Tremida de 4 quadros com ±3 mm, amortecida. M3 4,80→7,10 pico_suave: escala 1,00→1,10, deslize ← 1 cm. | **4,79 s:** o impacto (thumb-3) | Dente × pele só com a pele cedendo antes de furar; a saliva estica em fios no impacto | Mordida seca + rosnado, em câmera lenta no impacto |
| 5 | 7,30–15,50 | "Correndo (7,99), seu músculo está contraído e duro (10,57). O dente atravessa a pele (12,30), rasga o músculo (13,45) e trava como um anzol (14,81)." | **Por dentro:** a panturrilha abre em corte transversal (pele, gordura, músculo contraído em fibras tensas). Os caninos entram, atravessam a pele, rasgam as fibras e ficam travados. Um vaso sanguíneo encosta no dente, sem ser atravessado. | M4 7,10→8,80 pico: push-in 1,00→1,45 pelo caminho aberto da seção (sem atravessar pele nem dente). M5 8,40→15,40 pico_suave: **órbita macro de 40° em volta do corte, raio de 12 cm**, escala 1,45→1,55, subida de 1 cm. | **14,50 s:** o dente travado no músculo (thumb-2) | Os dentes passam só pelo canal que abriram; o vaso encosta no dente sem entrar; `check_contact` por quadro | Rasgo fibroso baixo, pulsação |
| 6 | 15,50–20,40 | "Se você arranca a perna (16,60), o rasgo abre de lado (18,28) e sangra muito mais (19,80)." | **O erro:** no corte, a perna puxa, e o rasgo se abre de lado em volta dos dentes, com o tecido rasgando e o sangue aumentando e escorrendo com gravidade. Ciência, não terror: sem jato, sem pedaço solto. | M6 15,30→16,60 pico: pull-out 1,55→1,25 chegando no "perna"; deslize → 2 cm. M7 16,20→19,80 pico_suave: escala 1,25→1,35, descida de 1 cm. | 18,30 s: o rasgo aberto de lado | O rasgo cresce por deformação contínua; o sangue é partícula/metaball com gravidade; nada some nem aparece em 1 quadro | Rasgo úmido, gotejar |
| 7a | 20,40–25,50 | "Por isso, não puxe (21,31). Pare (22,06), proteja o rosto (23,20) e espere o cachorro soltar (24,81)." | **O certo:** o tempo volta um instante (rebobinar de 0,4 s de 20,40 a 20,80 s). De fora: o personagem para, protege o rosto com o antebraço e fica imóvel. O cachorro solta e recua. | M8 20,40→20,80 rebobinar (pull-out invertido 1,35→1,00). M9 20,60→23,20 pico_suave: plano médio (altura de 1,1 m, a 1,8 m), subida até o rosto chegando no "rosto". M10 22,80→24,81 freio: descida até a panturrilha, no cachorro soltando. | 23,20 s: o antebraço protegendo o rosto | Antebraço × rosto sem atravessar (`check_corpo`); pés parados plantados; o cachorro solta sem os dentes atravessarem; a saliva estica e parte | Rebobinar; rosnado diminuindo; patas recuando |
| 7b | 25,50–31,00 | "A mordida machuca (26,30). Fugir dela machuca mais (28,61)." | **Fechamento:** a câmera volta ao macro da mordida, no mesmo enquadramento e no mesmo estado do 1º quadro. O último quadro é igual ao 1º (loop perfeito). | M11 25,20→28,61 pico_suave: push-in de 1,8 m para 25 cm (mesma posição, lente e altura do beat 1). M12 28,40→31,00: deriva 0,96→1,00 (termina exatamente no quadro 0). | 31,00 s = quadro 0 | O estado da mordida do quadro final é copiado do quadro 0 (pele, saliva, dentes) | Rosnado abafado (o mesmo do começo) |

**Câmera nos beats:** nenhum movimento é linear, exceto a rolagem do fundo na corrida. Vizinhos se sobrepõem 0,3–1,3 s, e o deslize alterna. O `camtest` vai no relatório.

## Thumbnails (Seção 15)
- **thumb-1**, 0,30 s: a abertura da mordida (macro dos caninos com saliva).
- **thumb-2**, 14,50 s: o corte transversal com o dente travado no músculo.
- **thumb-3**, 4,79 s: o impacto.

Os três saem do render limpo, com conferência a 120 px.

## Quadros de teste pedidos (1080x1920, com contact sheet e zoom em cada contato)
- **T1:** mordida de abertura.
- **T2:** rebobina.
- **T3:** corrida com órbita.
- **T4:** impacto.
- **T5:** corte transversal.
- **T6:** fechamento em loop.

Os testes de contato (`check_contact` e `check_corpo`) cobrem:
- dente na pele;
- pata no chão;
- pé no asfalto;
- mão e antebraço protegendo o rosto;
- saliva ligando a boca e a perna.

## Ordem e tempo
1. **O mais longo é o cachorro** (modelagem, pelo, rig e galope).
   - Começo com ele e com os dentes e a saliva, porque são os que mais aparecem.
   - Depois vêm a rua com as peças do Sculta e a corrida do personagem.
2. **Fila de máquina:** os quadros de teste do cachorro só renderizam quando os da flecha e do tiro terminarem. Nunca dois pesados ao mesmo tempo.
3. **Aprovações:**
   - prévia 540x960 com ffprobe e LUFS;
   - render final 720x1280 ampliado para 1080x1920 só com o seu ok depois do pente fino;
   - nada postado.
