# Relatório: "Ele fechou a porta e o ar acabou", prévia completa para pente fino

Prévia apenas. Nenhum render final foi feito; ele depende da aprovação explícita do Bruno. Nada foi postado.

## Entregas
- `pilotos/remotion-jarro/out/camara/previa-camara-1080x1920.mp4`: mestre (H.264 CRF 17, 169 MB).
- `previa-camara-1080x1920-leve.mp4`: a mesma prévia em CRF 23 (72 MB), para assistir no celular.
- `grade-2fps.jpg`, `ffprobe.txt`, `quadros/` (13 quadros de contato e frames-herói), `checks.json`, `camspeed.json`.
- Biblioteca: `docs/biblioteca-cenario.md` (lista de módulos + fontes/licenças) e `docs/biblioteca/folha-modulos.jpg`.

## ffprobe
Vídeo h264 1080x1920, 30/1, yuv420p, 1722 quadros, 57,40 s. Áudio AAC 57,41 s. Loudness integrado -16,9 LUFS (LRA 9,2).

## Tempo de render
Prévia completa: **58 min 41 s** (Remotion + Three.js, GPU emulada swangle, 4 processos, 1722 quadros, cerca de 2 s por quadro).
Pós-processamento (encode, grade, quadros, loudness): 3 min. Testes antes do render: menos de 10 s.

## O que foi construído (novo)
- Biblioteca modular `src/biblioteca/modulos.ts`: 14 módulos pedidos (parede, piso, porta, janela, mesa, cadeira, cano, painel,
  válvula, veículo, árvore, poste, trilho, plataforma) + relógio de O₂, dinheiro, giroflex e ventilador. Todos em metros, com
  textura PBR CC0 (16 materiais do Poly Haven e do ambientCG, fonte e licença em `FONTES.json`) e sombra de contato.
- Mundo do vídeo `src/camara/mundo.ts`, só com módulos: câmara 5,2 x 5,4 x 3,2 m (porta-cofre Ø 2,10 m), corredor 14 x 5,6 x 3,4 m
  e rua lá fora (árvores ao vento, postes, carro passando). Nenhuma imagem gerada no cenário: a imagem do Muse foi descartada.
- Objetos-herói: relógio de O₂ (contagem, alerta, parada, zera) e válvula de alívio atrás do painel (gira e solta vapor).
- Cenário vivo: porta fecha/trava/abre/bate, vidro embaça e desembaça, luz vermelha com giroflex, cadeira treme, ventilador,
  tela do painel, relógio, carro e árvores lá fora.
- Roteiro numérico `src/camara/roteiro.mjs` e testes `tools/camara/check_camara.mjs` + `tools/camara/check_camspeed.py`
  (mesma métrica de `tools/check_camspeed.py`).

## O que foi reutilizado
- Elenco aprovado do pacote: Rafael (corpos v4 1/3/6/7/8 e v5 4/5/7–10 + cabeças v4 com piscada) e Rival (v5 1/2/3/4).
  Montagem 2.5D da v7 (`escala`, `ancoraX`, `poseRafael`; cabeça com raio travado em 0,298 m: tamanho e posição nunca mudam).
- Voz Luciano (FOhTvAmqIK234DPck9zT, eleven_multilingual_v2, velocidade 1.0) com o texto do roteiro; 15 efeitos ElevenLabs.

## Testes antes do render (todos passaram)
| teste | resultado |
|---|---|
| câmera dentro de geometria / perto da folha da porta / de móveis / de personagem | 0 / 0 / 0 / 0 quadros |
| pé fora do apoio (chão, piso do vão, assento) | 0 (fora os 2 saltos curtos declarados: sentar 10,55 s, levantar 35,85 s) |
| personagem atravessando cadeira/mesa/painel/válvula/parede | 0 |
| pé na faixa da legenda com legenda na tela | 0 |
| dedo no aro do volante da válvula | erro 0,0 cm (posição calculada a partir do desenho v5-4) |
| cabeça | raio 0,298 m fixo, variação 0 |
| frames-herói (rosto dentro de 12–88 % x 6–62 % y) | 16/16 OK |
| velocidade da câmera (vale ÷ menor pico, 18 pares) | todos entre 13,5 % e 61 %; 0 janelas de 1 s paradas |

## Câmera por movimento (escala 1,00→1,10 em cada beat + deriva circular 0,35 m / 7 s ≈ 0,31 m/s, que nunca para)
| tempo (s) | movimento | curva | destino |
|---|---|---|---|
| 0.0–2.6 | B1 gancho: aproxima do Rafael na porta (chega em "minutos") | freioLongo | p 0.55, 2.05, 1.9 → alvo 0, 1.05, -2.1, fov 45 |
| 2.2–2.6 | B1 push-in de impacto em "minutos" | picoSuave | push-in 12 % da distância |
| 2.4–8.3 | B2 "Você vê": recua e sobe revelando a câmara (Rafael entra andando) | picoSuave | p -1.9, 2.6, 3.1 → alvo 0.4, 0.45, -0.5, fov 48 |
| 7.0–9.2 | B2 desliza até o dinheiro na mesa (chega em "mil") | freioLongo | p -1.2, 2.1, 3 → alvo -0.5, 0.8, 1, fov 40 |
| 8.0–10.8 | B2 abre para a cadeira com o vão aberto ao fundo (chega em "sentado") | picoSuave | p 0.3, 2.05, 3.2 → alvo 0.9, 0.85, -1.6, fov 48 |
| 9.5–12.9 | B2 desliza para o Rafael sorrindo (chega em "aceitou") | picoSuave | p 0.75, 2, 3.1 → alvo 0.55, 1, -1.9, fov 45 |
| 11.7–15.3 | B2 desliza para a direita: Rafael sentado + Rival rindo pelo vão (chega em "riu") | picoSuave | p 0.9, 2, 2.9 → alvo -0.25, 1.15, -1.5, fov 44 |
| 14.2–18.7 | B3 aproxima da porta fechando (chega em "travou") | picoSuave | p -0.9, 1.9, 1.4 → alvo -0.4, 1.2, -2, fov 44 |
| 17.5–19.7 | B3 sobe para o relógio de O2 (chega em "relógio") | pico | p -0.6, 1.75, 0.85 → alvo 0, 2.55, -2, fov 44 |
| 18.5–23.6 | B3 desce para o vidro embaçando (chega em "embaçou") | freioLongo | p 0.25, 1.75, 0.65 → alvo -0.06, 1.2, -2, fov 42 |
| 22.4–26.1 | B3 gira até o Rafael sentado (chega em "estalou") | picoSuave | p 0.1, 1.85, 3.1 → alvo 0.8, 1, -0.06, fov 42 |
| 25.7–26.1 | B3 push-in de reação no ouvido | picoSuave | push-in 10 % da distância |
| 24.9–29.5 | B4 volta ao vidro: Rival bate (chega em "bateu") | picoSuave | p 0.45, 1.75, 0.75 → alvo -0.04, 1.3, -2, fov 43 |
| 28.3–33.1 | B4 recua: sala fica vermelha (chega em "vermelha") | picoSuave | p -1.85, 2.6, 3.1 → alvo 0.6, 0.9, -0.6, fov 48 |
| 31.9–34.7 | B4 aproxima da cadeira tremendo (chega em "tremer") | picoSuave | p -0.6, 1.95, 2.85 → alvo 0.8, 0.95, -0.1, fov 44 |
| 33.5–37.4 | B5 Rafael percebe: acompanha o salto | picoSuave | p -0.9, 2.3, 3.1 → alvo 0.95, 0.3, 0.3, fov 46 |
| 36.2–39.3 | B5 vira para a válvula atrás do painel (chega em "válvula") | freioLongo | p -0.6, 2.45, 2.9 → alvo 1.6, 0.05, -0.8, fov 44 |
| 38.1–42.1 | B5 empurra na analogia (chega em "panela") | picoSuave | p -0.4, 2.2, 2.7 → alvo 1.6, 0.55, -1.2, fov 42 |
| 43.6–44.2 | B5 push-in de impacto em "girou" | picoSuave | push-in 12 % da distância |
| 40.9–46.1 | B6 abre: ar volta, Rafael gargalha (chega em "ar voltou") | picoSuave | p 1.2, 2, 1.9 → alvo 1.5, 0.75, -1.5, fov 45 |
| 44.9–48.4 | B6 vira para a porta abrindo (chega em "abriu") | picoSuave | p 1.2, 2, 1.4 → alvo 0.1, 0.45, -2, fov 45 |
| 47.6–49.8 | B6 viagem: segue o Rafael pelo vão da porta | picoSuave | p -0.5, 1.6, -2.9 → alvo 0.5, 0.75, -4.2, fov 46 |
| 48.6–51.4 | B6 viagem: recua pelo corredor revelando porta + Rafael | picoSuave | p -0.7, 2, -7.3 → alvo 0, 0.7, -2.6, fov 46 |
| 50.2–52.1 | B6 empurra para a porta batendo (chega em "fechou") | pico | p -0.5, 1.95, -6.6 → alvo 0.3, 0.7, -2.3, fov 45 |
| 50.9–56.0 | B6 desliza para o relógio de fora, ao lado da porta (chega em "zero") | picoSuave | p -0.2, 1.85, -6.4 → alvo 1.3, 0.85, -2.4, fov 44 |
| 54.8–57.4 | B6 recua para o quadro final (loop na porta) | picoSuave | p -0.75, 2, -7.35 → alvo 0.35, 0.75, -2.4, fov 46 |

## Desvios e problemas honestos (para o pente fino)
1. **Poses que faltam (pedir asset; não improvisei desenho novo):** Rafael girando o volante com as duas mãos (usei o v5-4 apontando,
   com o dedo no aro); Rafael com a mão no ouvido (usei a cabeça de susto); Rafael sentando/levantando (salto curto de 0,3 s);
   ciclo de caminhada de frente e de costas (o ciclo v5 é lateral e foi usado andando em profundidade); **Rival andando/correndo**
   ("entrou correndo" acontece fora de quadro: troca de posição escondida atrás da câmera, 47,9 s); Rafael com expressão de medo.
2. Trocas de lugar sem caminhada: o Rival vai para a janela da porta enquanto a folha cobre o vão (18,45 s) e aparece na janela
   no quadro da batida (52,12 s).
3. **Trechos fracos vistos na grade:** 16,5–18,0 s (o quadro fica só no aço da porta, sem personagem); 48,5–49,8 s (câmera muito
   perto do Rafael e depois só o chão do corredor justamente em "o Rival entrou"). Proposta: reposicionar essas duas chaves
   e re-renderizar só o trecho.
4. Narração: 50,7 s natural, abaixo dos 55–65 s da regra. Inseri pausas nos fins de frase (+0,7 s depois de "minutos", +0,3 s
   nos outros 14), total 55,6 s. A voz não foi acelerada nem desacelerada.
5. O deslize do pé no ciclo de caminhada é inerente aos 4 desenhos (passo de 0,55 m por 2 desenhos), não é contato físico medido.
6. Loudness -16,9 LUFS integrado (o alvo usual é por volta de -14). Ajusto na versão final, se aprovada.
