# Pacote completo · etapa 1: cabeças normalizadas · 27/12/2026

## O que chegou e o que não chegou
- **Chegou nesta mensagem** (recortado em `public/recorte/`, borda limpa, sem a sombra do estúdio):
  - folha de poses do Rafael: andar, correr, sentar, segurar jarro, ouvir jarro, apontar surpreso;
  - Rival completo: 4 corpos, 8 cabeças, tronco, 3 braços, 3 pernas;
  - elenco de apoio: Prefeito, Bruno, Dono (2x), Hóspede, Hóspede 2, Motorista, cachorro;
  - 9 props.
- **Citado no documento, mas não chegou:**
  - cabeças do Rafael normalizadas com pele quente;
  - partes do Rafael com tronco de túnica com textura;
  - as 4 folhas das 67 expressões com o mapa de nomes.

## Etapa 1: normalização (feita com as 8 cabeças que eu tenho)
- **Como:** `tools/normalizar_cabecas.py`.
  - O crânio é um disco. Ajustei um círculo à borda de baixo da silhueta, onde não há cabelo, sempre no mesmo trecho de arco da referência ("confiante").
  - Cada cabeça foi escalada e deslocada com precisão abaixo de 1 pixel até o disco coincidir com o da referência.
  - Todas ficam numa tela comum de 440 px com o mesmo pivô de pescoço: `public/recorte/cabecas_n/`.
- **Medida nas texturas** (`tools/prova_cabecas.py`, `out/prova-cabecas.jpg`): o diâmetro do crânio varia no máximo 0,37 %, e o centro, no máximo 0,9 px.
- **Medida no render** (`ProvaTroca25D` → `out/prova-troca.mp4`, folha `out/prova-troca-quadros.jpg`, números em `out/prova-troca.txt`):
  - Câmera parada e as 8 trocas seguidas, com o corpo e só com a cabeça.
  - Registro direto da silhueta antes e depois de cada troca: deslocamento máximo de **1,2 px numa cabeça de 676 px** (0,18 %). Diâmetro do crânio: no máximo 0,5 %. **PASS**.
  - O ajuste de círculo no render oscila até 3 px, porque o contorno desenhado não é um círculo perfeito. O registro direto é a medida do salto.
- **Gargalhada:** tirei o pulo do corpo e o "pop" de escala da troca. No riso, a cabeça só inclina para trás no pescoço (−2,9°) e balança ±0,8°. O teste de 5 s foi re-renderizado: `out/teste25d-5s-v2.mp4`, render de 278 s.

## O que não empatou (honesto)
- **O cabelo muda de desenho entre as cabeças.** Em deboche e gargalhada, a franja e a lateral estão viradas, como em 3/4. Em desprezo e surpreso, o topo é cerca de 2 % mais alto. Com o crânio travado, na troca o rosto fica parado, mas o contorno do cabelo muda um pouco. Isso vem do desenho das referências e só some com as cabeças normalizadas que você citou.
- **Pele:** as 8 cabeças atuais são porcelana clara. O padrão pede pêssego quente. Não pintei por cima. Preciso da versão com pele quente.

## Bloqueios para seguir na ordem
- **Etapa 2 (tronco vestido):** depende da folha de partes do Rafael com o tronco de túnica com textura. A folha de poses que chegou ainda mostra o corpo feijão.
- **Etapa 4 (Jarro de 15 s):**
  - O Prefeito e o cachorro têm uma pose e uma expressão só. Os beats pedem o Prefeito desconfiado e depois incrédulo, e o cachorro olhando, de orelha em pé e latindo.
  - O Rafael não tem cabeça de "realização" nem braço batendo no jarro.
  - A pose "ouvir jarro" segura um pote liso pequeno, que não é o jarro decorado da folha de props.
  - O Rival não tem cabeça de "humilhação".
