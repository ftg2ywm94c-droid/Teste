# Teste de 5 s do boneco 2.5D (caminho 1) · 27/12/2026

**Entrega:** `out/teste25d-5s.mp4`. Rafael recortado das suas referências, no palácio da rodada 1, sem narração.
- **Vídeo:** h264, 1080x1920, 30 fps, yuv420p, 150 quadros, 5,000 s (`out/teste25d-ffprobe.txt`).
- **Folha de contato:** `out/teste25d-folha.jpg`, um quadro a cada 0,5 s.
- **Câmera:** `out/teste25d-camera.txt`. Velocidade: vale/pico 0,133, **PASS** (mínimo 0,10). Janela de 1 s mais lenta: 0,51 m/s, PASS.
- **Tempo de produção:** cerca de 1 h de trabalho no total.
  - Recorte e pivôs: cerca de 15 min.
  - Boneco e cena: cerca de 30 min.
  - Ajustes de enquadramento e câmera: cerca de 15 min.
- **Tempo de render:** 261 s para 150 quadros (swangle, 4 abas), mais 11 s de codificação.

## Como foi montado
- **Recorte:** `tools/recortar.py`. O fundo branco ligado à borda vira transparência. O branco do rosto e da túnica fica protegido porque o contorno marrom o separa do fundo. A borda tem 2 px de transição e a cor puxada do interior, então não sobra halo claro. A sombra clara do estúdio colada nos braços e nas pernas foi removida. Saem 1 corpo, 8 cabeças e 17 peças.
- **Escala e pivôs:** `tools/rig25d.py`.
  - As escalas foram medidas no corpo inteiro: largura da cabeça 618 px e do tronco 351 px.
  - Cada braço e perna tem o pivô na ponta do tubo, que fica no ombro ou no quadril.
  - Tudo vai para `public/recorte/rig.json`.
- **Boneco:** `src/boneco25d.ts`. Tem o tronco como base, a cabeça trocável e os braços e pernas como planos separados com pivô. O boneco inteiro gira para a câmera, então a câmera pode viajar com parallax sem mostrar o recorte de lado. As cores não passam pelo tone mapping, o que mantém o branco branco e a pele limpa da referência. Debaixo dele há sombra de contato (uma mancha macia e uma mais escura em cada pé) e sombra projetada do sol.
- **Cena:** `src/Teste25D.tsx`, composição `Teste25D`.
  - **0–1,6 s, confiante:** câmera desliza para a esquerda e aproxima.
  - **1,6 s, troca para surpreso:** push-in de 8 % em 400 ms chegando na troca. O braço sobe girando no ombro, vira a mão aberta e acena.
  - **3,3 s, troca para gargalhada:** push-in de 8 %. O corpo pula de leve no ritmo do riso e a cabeça vai para trás. Depois a câmera aproxima em freio longo.
  - **O tempo todo:** respiração em ciclo de 2,8 s e balanço de 0,7°.
  - **Troca de cabeça:** corte seco no quadro, com pop de escala (0,97 → 1,045 → 1,00 em 200 ms). O cruzamento entre as duas cabeças deixava um rosto fantasma semitransparente, então saiu.

## O que o boneco 2.5D faz bem
- O personagem e as expressões são a própria referência. O traço, a cor, o cabelo e o acabamento empatam por definição.
- As expressões trocam no quadro exato e leem muito bem, inclusive em close.
- A câmera numérica viaja pelo cenário 3D com parallax real. Com sombra de contato e sombra do sol, o boneco fica no chão.
- O render é leve, perto do custo do boneco de primitiva.

## Onde o recorte entrega o truque
- **Giro:** o boneco está sempre de frente para a câmera. Uma órbita grande, acima de uns 35°, faria ele "acompanhar" a câmera de um jeito estranho. Por isso as órbitas do teste são curtas.
- **Andar:** com só duas pernas retas, andar vira deslizar. As 5 pernas de passo da folha ajudam, mas para andar de verdade é preciso o ciclo completo.
- **Braço que gira:** girar a peça de repouso para levantar o braço mantém o desenho da mão. Por isso, na subida, a mão fechada aparece por uns 10 quadros antes de virar a mão aberta.
- **Borda:** no close máximo (4–5 s) o contorno ainda está limpo. Num close maior que o rosto inteiro, a resolução das cabeças (cerca de 330 px de largura) começa a ficar mole.
- **Luz:** a luz está pintada na imagem e vem da esquerda e de cima. Se o cenário tiver sol do lado oposto, fica incoerente. Hoje o sol do palácio é compatível.

## O que falta de asset para a cena de 15 s do Jarro
1. **Rafael de lado (perfil), curvado com a orelha no jarro:** corpo e cabeça de perfil, para o gancho "ouvindo o jarro". É o asset mais importante, porque de frente a pose não lê.
2. **Rafael batendo no jarro:** braço com a mão fechada na horizontal, nos quadros de batida e de afastar.
3. **Cabeça "realização / curioso animado" de frente e de perfil:** a cabeça "ouvindo" serve para o curioso. Falta a de realização, com olhos arregalados e sorriso.
4. **Rival:** corpo inteiro e cabeças de deboche, superioridade, choque e humilhação, mais braço apontando, no mesmo formato do Rafael.
5. **Prefeito:** corpo inteiro e cabeças de desconfiado e incredulidade.
6. **Cachorro caramelo:** sentado de frente, olhando para o lado, uma orelha levantada e latindo de boca aberta.
7. **Cabeças em resolução maior (cerca de 700 px de largura):** só se você quiser close mais fechado que o rosto inteiro.
8. **Opcional:** cada cabeça em 3/4 (virada uns 30°), para a órbita da câmera não denunciar o recorte.
