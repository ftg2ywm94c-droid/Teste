# Jarro 15 s: correção fina com o pacote aprovado v6 (27/12/2026)

Mantive a mesma câmera, os mesmos beats e as mesmas posições da v5. Mudaram só os quatro pontos pedidos.

## Entregas
- `out/jarro-v6-15s.mp4`: 1080x1920, 30 fps, yuv420p, 450 quadros, 15,0 s, com áudio AAC (`out/jarro-v6-ffprobe.txt`).
- `out/jarro-v6-grade-2fps.jpg`: grade de 30 quadros com a hora em cada um.
- Folhas de prova:
  - `out/jarro-v6-transicao-jarro.jpg`: 12 quadros seguidos a partir de 2,7 s.
  - `out/jarro-v6-batida.jpg`: 8,2–9,4 s, um quadro sim, um não.
  - `out/jarro-v6-tapete-antes-depois.jpg`.
- `out/jarro-v6-camera.txt`: câmera e testes. Tempo: 98 s de render e 24 s de encode.

## O que fechou
1. **Jarro não pula mais (2,8–3,0 s).**
   - Sequência: baixando da orelha (v5) → jarro baixo ao lado da perna (2,80 s) → subindo (2,90 s) → no peito (3,00 s), com 3 quadros por desenho.
   - Daí em diante o Rafael segura o jarro sempre com o desenho "no peito" da v6, o mesmo da batida. Assim o jarro fica no mesmo lugar entre segurar e bater.
2. **A batida não é mais um corte seco entre duas imagens.**
   - É um ciclo de 3 desenhos aprovados: no peito → mão erguida (8,25 s) → mão no jarro (8,50 s, som 1) → mão erguida (8,65 s) → mão no jarro (8,85 s, som 2) → mão erguida (9,05 s) → no peito (9,30 s).
   - O som oco cai no quadro exato do toque. O corpo dá um tranco de 8 mm por 120 ms em cada toque.
3. **Prefeito com as poses novas.**
   - Desconfiado, com a mão no queixo, em 0–3,4 s.
   - Neutro em 3,4–8,75 s.
   - Incrédulo, de braços para cima e dentro do quadro, em 8,75–12,2 s.
   - Surpreso, com as mãos no rosto, em 12,2–15 s.
   - A mão do fim agora fica dentro da margem de 8 % o tempo todo (antes chegava a 4 % da borda).
4. **Tapete refeito.**
   - A faixa macia (perto de 340–440 × 1215–1540 na imagem) foi reconstruída com a textura do próprio palácio.
   - Cada ponto do piso foi deslocado 3,7 m ao longo da borda do tapete, até a parte nítida, com a perspectiva certa, e trazido de volta. Não há desenho novo.
   - A borda, a faixa clara e o padrão do tapete seguem retos até a franja (`public/v6/palacio_limpo.png`; a imagem da v4 ficou intacta).

## Testes (`out/jarro-v6-camera.txt`)
- **Velocidade:** vale/pico 0,218, PASS. A janela de 1 s mais lenta é 0,160 m/s, PASS. **Cobertura:** 0 px fora da imagem, PASS.
- **Rafael:** 41–56 % da altura do quadro. O rosto ocupa 37–40 % da largura no close.
- **Margem:** Rafael, Rival e Prefeito ficam sempre dentro da margem de 8 %, PASS.
- **Sobreposição:** Rival e Prefeito nunca ficam atrás do Rafael, PASS.
- **Cabeça travada:**
  - Rafael: o centro da cabeça fica a 1,208 m do chão em todos os corpos v5/v6, com raio fixo de 29,8 cm.
  - A cabeça muda de altura só na pose da orelha no jarro (1,292 m), que tem a cabeça inclinada no próprio desenho.
- **Prefeito:** o rosto fica a menos de 0,4 cm do ponto de apoio nas poses retas. No desconfiado fica a 7,5 cm, inclinado como no desenho.

## Ajuste que precisei fazer (para saber)
- A folha nova do Rafael foi desenhada com tronco e pernas cerca de 15 % mais longos em relação ao rosto.
- Se eu escalasse pelo rosto, o Rafael cresceria 15 % na troca para os desenhos novos.
- Escalei esses corpos para o pescoço ficar na mesma altura dos anteriores. A cabeça continua do mesmo tamanho e no mesmo lugar.
- Com isso, o tronco desses desenhos fica um pouco mais estreito que o do desenho "baixando o jarro" (v5), usado antes de 2,8 s.

## O que ainda fica
- **Piso à direita da borda nova do tapete:** a textura ficou um pouco esticada numa faixa estreita. Só aparece nos quadros em que o Rafael não cobre aquele ponto, e de longe.
- **Sem desenhos intermediários do braço:** a batida usa só os 3 desenhos da folha (o estilo da folha é pose a pose).
- **Áudio e legenda:** os efeitos sonoros são os do piloto, porque o pacote não traz áudio. Sem narração, não há legenda.

Sem a sua aprovação desta cena, não faço o vídeo completo.
