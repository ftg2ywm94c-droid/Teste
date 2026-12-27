# PACOTE COMPLETO — E se? nível a nível com a referência
Bruno, 26/12/2026. Qualidade acima de pressa. Nada rápido e capenga.

## 1. Decisão de pipeline
Personagem principal = imagem de referência recortada e articulada (boneco 2.5D) sobre cenário 3D realista em Remotion + Three.js. Modelo de primitiva/script não é caminho principal. Blender só para cenário e objetos-herói quando necessário, sem Cycles no render de produção.

## 2. Assets entregues
- Rafael corpo inteiro alta resolução.
- Rafael 8 cabeças de expressão, depois versão normalizada pele quente mesmo tamanho/posição.
- Rafael partes: tronco túnica com textura, braços, pernas andar/parado/sentado.
- Rafael folha de poses de ação: andar, correr, sentar, segurar jarro, ouvir jarro, apontar surpreso.
- Rival: corpo, 8 cabeças, tronco magenta faixa dourada, braços/pernas.
- Elenco de apoio corpo inteiro: Prefeito, Bruno, Dono, Hóspede, Hóspede 2, Motorista, cachorro caramelo.
- Folhas das 67 expressões sem rosto + mapa de nomes.
- Props: jarro, tigela, pedestal, mesa, tocha, arco, baú, corda, escada.
Faltando gerar sob demanda, sem improvisar desenho inferior: cabeças normalizadas dos demais personagens, poses específicas de cada história, cenários novos por tema.

## 3. Padrão visual inegociável
- Fidelidade total à referência: proporção, rosto, cabelo, roupa, cor e acabamento iguais às folhas.
- Pele quente pêssego, nunca porcelana branca, nunca laranja, nunca degradê roxo.
- Branco branco no olho e na túnica; céu azul; cores separadas.
- Corpo vestido com tecido, dobra, costura e forma. Nada de ovo liso.
- Cabelo esculpido com mecha e borda dourada. Nada de capacete liso.
- Cenário realista rodada 1: pedra, barro, luz dourada sem tingir a cena.
- Contorno grosso constante, sombra de contato sob personagem e objeto.

## 4. Boneco articulado 2.5D
- Peças: tronco base, cabeça trocável, braços com pivô no ombro, pernas com pivô no quadril.
- Todas as cabeças normalizadas: mesma largura, altura e pivô de pescoço. Trocar expressão nunca muda tamanho nem posição. Defeito bloqueante se pular.
- Recorte com borda limpa, sem halo branco, sem serrilhado em close 1080x1920.
- Movimento: respiração sutil, balanço, gesto de braço, andar por alternância de pernas + deslocamento, sentar com pose própria, segurar objeto com mãos no objeto, inclinar cabeça, parallax entre planos.
- Limites honestos: não gira 360, pose nova exige asset novo. Pedir asset em vez de improvisar.

## 5. Expressões
- Biblioteca de 67 presets com mapa de uso já especificado.
- Troca em 120–200ms, pico 400–800ms, piscar 2,4–4,0s, olhar antes da cabeça, expressão de pico no frame da palavra de impacto.
- Contraste: personagens em cena nunca com a mesma expressão.
- Leitura a 120px e brilho 50%.

## 6. Câmera numérica
- Altura 2,2–3,5m plano geral mirando para baixo; close reação 1,6–1,9m.
- Personagem 40–60% da altura; rosto close 35–50% da largura.
- FOV 40–50 graus. Câmera nunca para: deslize 0,15–0,35 m/s, aproximação 0,10–0,25 m/s.
- Push-in de reação 8–12% em 400ms.
- Cada beat declara altura, distância, FOV, movimento, expressão, intensidade e tempo de entrada.

## 7. Roteiro e estrutura
- Gancho consequência mortal/aposta em 0–3s, segunda pessoa quando couber.
- "Você vê:" como dobradiça, recompensa/regra até ~13s, escalada a cada ~5s.
- Objeto-herói plantado cedo, paga na analogia e no clímax, final em loop no objeto/porta do gancho.
- Narração 55–65s cortando texto, nunca acelerando voz. Título 5–7 palavras com aposta/consequência e emoji no YouTube.
- Thumbnail frame-herói por beat, sujeito 40–60%, legível a 120px, thumb-1/2/3 com timestamp.

## 8. Cena de teste de aceitação: Jarro 15s
0–3 gancho orelha no jarro realização push-in, Rival deboche fundo, Prefeito desconfiado, cachorro olhando.
3–8 câmera abre, Rival superioridade aponta, Rafael curioso animado, eco do jarro.
8–12 virada bate no jarro som oco, Rival choque, Prefeito incredulidade, cachorro orelha/latido.
12–15 Rafael confiante para câmera, Rival humilhação, câmera aproxima e segura.
Sem narração nesta etapa. MP4 1080x1920 30fps yuv420p + ffprobe + tempo.

## 9. Pente fino obrigatório antes de aprovar
- Grade de frames 2 fps do início ao fim, timestamps, contact sheet.
- Caçar: cabeça pulando/mudando tamanho, pé deslizando, mão atravessando objeto, clipping, borda de recorte, legenda, luz, tonalidade, expressão ilegível.
- Movimento só afirmado com vídeo rodando ou extração densa.
- Nenhum render final sem aprovação explícita de Bruno.
- Comparativo lado a lado com referência em personagem, expressão e frame-herói.

## 10. Ordem de execução sem pressa
1. Normalizar cabeças e corrigir salto da gargalhada, provar com frames da troca.
2. Trocar corpo ovo por tronco com textura e pele quente.
3. Montar Rival e elenco de apoio no mesmo padrão.
4. Cena Jarro 15s.
5. Pente fino completo, correções, nova rodada.
6. Só então vídeo completo de 55–65s e decisão de migração de produção.
Cada etapa entrega comparativo e relatório honesto do que empatou e do que não empatou.
