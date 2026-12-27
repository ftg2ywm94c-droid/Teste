# Cachalote — storyboard Blender (aguarda ok do Bruno)

Narração aprovada (90 palavras), voz Mark gerada: 35,85 s. **Tempo do vídeo = tempo da voz + 0,30 s** → "Mas" cai em **4,19 s**. Duração do vídeo **36,3 s = 1089 quadros** a 30 fps.
Blender 5.2.6 LTS, Cycles CPU, sem animation-engine. Render por cena em pasta separada (retomável). Personagem fixo `assets/personagem-raio-x.blend` (MPFB 2), sem remodelar.

## Palavras-chave (tempo do vídeo)
fecha 1,64 · língua 3,40 · **Mas 4,19** · engolir 5,28 · nada 7,56 · ombros 12,83 · quarenta 14,53 · centímetros 15,15 · passar 17,97 · Músculos 18,76 · ondas 20,56 · baixo 22,00 · escuridão 24,49 · Depois 25,46 · câmara 27,08 · engolida 29,04 · ácido 30,08 · seguinte 31,74 · apaga 33,49 · digerido 35,33

## Mundos (um só mundo contínuo, sem corte seco)
- **A — mar:** superfície do mar (plano com ondas por deslocamento + reflexo planar), céu claro, cabeça e parte da frente do cachalote (pele cinza enrugada e molhada, mandíbula estreita com dentes só embaixo, língua). Escala real: 1 unidade = 1 m.
- **B — boca/garganta em corte:** a parede da boca abre em corte anatômico (camadas: pele/gordura, músculo vermelho com fibras em anel, mucosa rosada úmida). Tubo da garganta com anel de 40 cm e ondas de contração (Geometry Nodes: deslocamento radial que viaja; a parede só empurra o corpo, nunca atravessa).
- **C — estômago em corte:** 1ª câmara muscular (revestimento claro e resistente, bicos de lula no chão) + dobra + 2ª câmara com líquido digestivo. Base: a cena-teste da auditoria, com material e escala ajustados.

## Itens técnicos (aprovados 27/12): onde cada um entra
| Item | Onde |
|---|---|
| Instanciamento | bolhas no mar (beat 1), gotas de saliva na língua (2), muco e bolhas na garganta (5), bicos de lula na 1ª câmara (6–7), bolhas no ácido (7) |
| PBR 5 mapas | pele do cachalote (assada: rugas + fissuras), mucosa da língua/garganta, revestimento da câmara |
| Reflexo planar | superfície do mar (1) e topo do líquido digestivo (7), com a transmissão do líquido em ~0,6 para o espelho aparecer |
| Bloom | brilhos do sol na água e na pele molhada (1–2); limiar 2,0, força 0,18 |
| Luz volumétrica | **só nos beats 6 e 7** (névoa dentro da câmara + feixe pelo corte) |
| Color grading | vídeo inteiro: mar frio verde-azulado; interior quente avermelhado; lift sobe as sombras para ler com brilho 50% |

## Beats
| # | Tempo | Narração | O que se vê | Câmera (escala, deslocamento, curva, início → chegada na palavra) | Frame-herói |
|---|---|---|---|---|---|
| 1 | 0,0–2,3 | "Você nada quando a boca fecha." | Câmera alta sobre o mar: o personagem nada no centro, rosto virado para a câmera, a mão aberta na água; a cabeça do cachalote sobe ao redor dele e a boca começa a fechar já no 1º segundo. Ondas e gotas (instâncias) onde a cabeça desloca a água. | **M1** escala 1,00→1,32; desliza 2,4 m para a direita e 1,1 m para baixo; **Pico** (0.825,0,0.15,1); 0,00 → **1,64 "fecha"** | **1,70 s** (thumb-1): boca envolvendo o personagem, 55% da altura |
| 2 | 2,3–4,2 | "Sua mão empurra a língua." | Close da mão aberta empurrando a língua molhada; a mucosa afunda em volta dos dedos e a mão escorrega; filme de saliva com gotas. Rosto desfocado ao fundo. | **M2** escala 1,32→1,45; 0,35 m para a esquerda e 0,18 m para baixo; **Pico suave** (0.695,0,0.29,1); 1,14 → **3,40 "língua"** (sobreposição 0,5 s) | **3,50 s**: mão + língua afundada, 50% da altura |
| 3 | 4,2–7,8 | "Mas o cachalote pode engolir você inteiro, sem mastigar nada." | A câmera segue junto do ombro até a parede da boca; a parede **abre em corte** na frente da câmera (as bordas se afastam, sem tecido fechado na lente) e aparece o personagem inteiro na entrada da garganta, em vista lateral interna. Dentes só embaixo, pontudos (não mastigam). | **M3** escala 1,45→1,22; 0,9 m para a frente e 0,45 m para a direita; **Freio longo** (0.35,0,0,1); 2,80 → **5,28 "engolir"** (o corte começa a abrir em **4,19 "Mas"**; sobreposição 0,6 s). **D3** deriva 1,22→1,30, sobe 0,10 m; 4,90 → 8,30 | **6,80 s**: personagem inteiro no corte da garganta, 55% |
| 4 | 7,8–18,4 | "Nenhuma outra baleia consegue: a garganta delas é estreita demais para seus ombros. A dele chega a uns quarenta centímetros, o bastante para um corpo magro passar." | Corte lateral único: um **contorno translúcido estreito** (gargalo de outra baleia) aparece na frente dos ombros e não deixa passar (só gráfico, sem tocar o corpo). O contorno some e o **anel muscular real** abre em volta do personagem; **barra de escala "40 cm"** ao lado, fora do corpo (rótulo 1 de 2). Braços recolhidos, a mucosa comprime de leve. | **M4a** escala 1,30→1,34; 1,2 m para a esquerda; **Pico suave**; 7,60 → **12,83 "ombros"** (sobreposição 0,7 s com D3). **M4b** escala 1,34→1,42; 0,8 m para a direita **e 0,4 m para baixo** (a descida evita que os deslizes opostos se anulem — lição do espinho); **Pico**; 12,03 → **15,15 "centímetros"**. **D4** deriva 1,42→1,40, desce 0,15 m; 14,70 → 18,40 | **15,80 s**: anel aberto em volta do tronco + barra 40 cm, 55% |
| 5 | 18,4–25,2 | "Músculos da garganta apertam em ondas e empurram você para baixo. Lá dentro não há ar, só escuridão." | O personagem desce pelo tubo; ondas de contração viajam de cima para baixo (encostam primeiro nas costas e depois em volta do tronco); a luz da boca some ao fundo; restam contorno do corpo (luz de recorte), muco escorrendo e bolhas pequenas subindo (instâncias). **Cena mais escura do vídeo**: o corpo continua legível com brilho 50%. | **M5** escala 1,42→1,45; 2,0 m para baixo e 0,35 m para a esquerda; **Pico**; 17,40 → **24,49 "escuridão"** (sobreposição 1,0 s com D4) | **20,50 s** (thumb-2): onda abraçando o tronco, 50% |
| 6 | 25,2–29,8 | "Depois, uma primeira câmara muscular esmaga a comida engolida." | Pull-out de revelação: o personagem chega à 1ª câmara, que se contrai em volta dele como uma bolsa muscular (sem gore); bicos de lula no chão da câmara (é o que o cachalote come). Névoa leve + feixe pelo corte. A dobra apoia quadril e cabeça com sombra de contato. | **M6** escala 1,45→1,20; 1,4 m para a direita e 0,8 m para baixo; **Freio longo**; 23,70 → **29,04 "engolida"** (sobreposição 0,8 s) | **29,10 s**: câmara contraída em volta do personagem, 55% |
| 7 | 29,8–36,3 | "O ácido só aparece na câmara seguinte. Você apaga sem ar antes de ser digerido." | A câmera revela a divisão: o personagem parado na 1ª câmara e, depois da dobra, a 2ª câmara com o líquido digestivo (reflexo no topo, bolhas). Os olhos fecham em ~33,6 s, antes de qualquer contato com o líquido; o líquido nunca respinga nele. | **M7** escala 1,20→1,00; 0,7 m para a esquerda e 0,4 m para cima; **Pico suave**; 28,50 → **35,33 "digerido"** (sobreposição 0,5 s). **D7** deriva 1,00→1,03 até 36,3 | **35,60 s** (thumb-3): personagem de olhos fechados na 1ª câmara + câmara do ácido ao lado, 55% |

Direção dos deslizes: → ← ↗ ← ↘ ↙ ↘ ↖ — nunca o mesmo movimento 3 vezes seguidas. Teste de velocidade com `tools/camera_num.py` no camtest (vale entre picos: 10–85% do menor pico) antes de renderizar.

## Rótulos e números
- Rótulo 1: "40 cm" na barra de escala (beat 4). Rótulo 2: nenhum (reserva).
- Número exato no vídeo: só "quarenta centímetros".

## Contato e física (o que o check confere)
- `tools/check_corpo.py` (regra nova): autocolisão do personagem em **todos** os quadros de teste e trechos — braços × tronco × roupa, mão × rosto, dedos.
- `tools/check_contact.py`: mandíbula/dentes × personagem (beat 1, nunca encostam); mão × língua (a língua cede antes, unha não fura); parede da garganta × corpo (a parede deforma por proximidade, sem cruzar costelas/clavículas); dobra/câmara × corpo (apoio com sombra, sem afundar); líquido × pele (sem contato); câmera × toda a geometria (a entrada só pelo corte aberto).
- A parede da garganta e da câmara cede pelo corpo (Geometry Nodes por proximidade, como a pele cedendo do T1 do arrepio).

## Som (um efeito por beat, voz a −14 LUFS, música mínima)
0–2 s água abrindo + baque grave da mandíbula · 2–4 s palma molhada escorregando · 4–7 s whoosh abafado na entrada · 7–17 s tensão muscular grave quando o anel abre · 17–24 s contrações ritmadas abafadas · 24–30 s aperto muscular grave · 30–36 s borbulha distante e queda do ambiente quando os olhos fecham.

## Ordem de produção (só trabalho leve enquanto a toupeira renderiza)
1. Quadros de teste do personagem na situação: rosto, mão aberta/fechada, close da mão na língua (com check_corpo).
2. Quadros de teste do cachalote, do corte interno, da entrada da câmera pela parede e de cada contato, com zoom.
3. Camtest + teste de velocidade da câmera.
4. Render por beat (retomável), rascunho 540x960 completo + contact sheet + check_contact/check_corpo com timestamps.
5. thumb-1/2/3 conferidas a 120 px.
6. Enviar ao Bruno. Render final 1080x1920 só com o ok.
