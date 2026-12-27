# FÓRMULA COMPLETA — essência da referência, em código
Extraída da análise quadro a quadro do vídeo de referência de 26/12/2026
(127 frames a 2fps, início ao fim) e das folhas aprovadas por Bruno.
Personagem é original do E se?, mesma essência/simplicidade, nunca cópia.

## Personagem (onde o Claude mais erra — travado em código)
Arquivo: codigo/personagem.py. Geometria única para qualquer personagem.
- Cabeça: 42% da altura, centro a 24%, tamanho e pivô TRAVADOS.
  Trocar expressão nunca muda tamanho nem posição. Salto = defeito bloqueante.
- Olho oval 10,5% x 14% da altura, íris marrom, pupila, brilho.
- Sobrancelha grossa com ângulo por expressão (tabela EXPRESSOES).
- Boca: linha, sorriso, aberta com língua/dentes, dentes cerrados, tremendo, O.
- Corpo curto vestido 42–72% da altura, dobra, cinto, laço/detalhe no peito.
- Braço palito 2,2%, perna 2,6%, mão redonda, pé pequeno.
- Pele quente, bochecha rosada, branco branco, sem banho laranja/roxo.
- Qualquer personagem novo = nova entrada em ELENCO (cabelo, roupa, cor,
  acessório). Geometria nunca muda. 68 expressões na tabela, 8 poses.
Uso: personagem("rafael","gargalhada","apontando",H=1600) -> PNG transparente.
No Three.js: usar o PNG como textura de plano 2.5D ou redesenhar a mesma
geometria em canvas/SVG com os mesmos números de GEO e EXPRESSOES.

## Estrutura de vídeo (medida na referência)
0–3,8s consequência mortal/aposta em segunda pessoa, rosto grande.
4,3s "Você vê:" dobradiça. Até ~13s recompensa/regra clara.
Escalada do ambiente a cada ~5s, um elemento novo por beat.
Objeto-herói plantado cedo (~17s), reaparece, paga analogia no clímax.
Última frase volta ao objeto/porta do gancho, loop, sem moral, sem CTA.
Narração 55–65s cortando texto. Título 5–7 palavras aposta/consequência + emoji.

## Câmera numérica
Altura 2,2–3,5m plano geral mirando baixo; close reação 1,6–1,9m.
Personagem 40–60% da altura; rosto 35–50% da largura no close.
FOV 40–50. Câmera nunca para: deslize 0,15–0,35 m/s, aproximação 0,10–0,25.
Push-in reação 8–12% em 400ms. Beat declara altura/distância/FOV/movimento/
expressão/intensidade/tempo. Teste de velocidade mínima antes do render.

## Expressão em cena
Troca 120–200ms, pico 400–800ms no frame da palavra de impacto.
Piscar 2,4–4,0s. Olhar antes da cabeça. Personagens nunca mesma expressão.
Leitura a 120px e brilho 50%.

## Cenário e luz
Realista PBR pedra/barro/madeira, textura CC0 Poly Haven/ambientCG.
Luz dourada como luz, não filtro. Branco branco, céu azul, saturação contida.
Sombra de contato sob personagem e objeto. Objeto-herói novo por vídeo,
cenário e elenco reutilizados (biblioteca).

## Validação obrigatória (codigo/validar.py)
1. Cabeça mesmo tamanho/posição em todas as expressões (teste automático).
2. Grade 2fps início ao fim, timestamps, contact sheet.
3. Caçar salto de cabeça, pé deslizando, mão atravessando, clipping,
   borda de recorte, legenda, tonalidade, expressão ilegível.
4. Comparativo lado a lado com referência. Sem aprovação de Bruno, sem final.

## Ordem de produção
Roteiro medido -> beats numéricos -> assets pelo gerador -> cena teste 15s
-> pente fino -> correção -> vídeo completo -> pacote publicação por campo.

## DECISAO 27/12/2026
Bruno aprovou testar personagem simples estilo referencia (rosto branco,
olho ponto, cabelo mancha, tronco capsula, palito longo) em cenario
detalhado. Personagem Pixar/porcelana e vetor chapado colorido reprovados.
