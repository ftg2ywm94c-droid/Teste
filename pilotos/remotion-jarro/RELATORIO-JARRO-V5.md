# Jarro 15 s: cena de teste com o pacote aprovado v5 (27/12/2026)

Usei só os desenhos do pacote v5:
- o palácio (`cena-palacio`, sem o Rafael embutido);
- as poses do Rafael da v4 (orelha no jarro e as cabeças de expressão);
- as folhas novas: `rafael-poses-extras`, `rival-poses` e `prefeito-poses`.

Os efeitos sonoros são os do piloto, porque o pacote não traz áudio. Sem narração, não há legenda.

## Entregas
- `out/jarro-v5-15s.mp4`: 1080x1920, 30 fps, yuv420p, 450 quadros, 15,0 s, com áudio AAC (`out/jarro-v5-ffprobe.txt`).
- `out/jarro-v5-grade-2fps.jpg`: grade de 30 quadros com a hora em cada um.
- `out/jarro-v5-camera.txt`: câmera de cada beat e todos os testes.
- Tempo: 110 s de render e 25 s de encode (`out/jarro-v5-tempo.txt`).

## Atuação
| beat | Rafael | Rival (fundo, à esquerda, no tapete) | Prefeito (fundo, à direita) |
|---|---|---|---|
| 0–3 s | orelha no jarro (pose v4); 0,95 s baixa o jarro (extra 3); 1,2 s realização (cabeça surpresa) + push-in 10 % | deboche, rindo e apontando para ele | desconfiado: sobrancelha erguida, mão no queixo |
| 3–8 s | 2,9 s segura o jarro (extra 6); 3,4 s curioso; 7,6 s atento | 3,0 s superioridade (braços cruzados); 5,4 s aponta para a frente | neutro, observando |
| 8–12 s | ergue a mão (extra 1) e bate (extra 2) duas vezes, em 8,50 e 8,85 s, no quadro do som oco; sorriso de quem sabe | 8,75 s choque, mãos no rosto | 8,75 s incredulidade |
| 12–15 s | 12,2 s confiante para a câmera + push-in 8 %, aproximação | 12,2 s humilhado, cabeça baixa | 12,2 s surpreso, braços para cima |

- Os três nunca fazem a mesma expressão ao mesmo tempo.
- Todos piscam a cada 2,4–4,0 s, respiram (0,6 % a cada 2,8 s) e balançam levemente.
  - Ficam sem piscar as poses de olho fechado ou meio fechado (deboche, superioridade) e a de olho colado na sobrancelha (Rival apontando).
- Sombra de contato e sombra projetada nos três.
- Quem está mais longe é desenhado atrás.

## Cabeça travada
- **Rafael:** as cabeças trocáveis da v4 têm raio fixo de 29,8 cm e encaixam sempre no pescoço do corpo da vez.
  - Entre os corpos usados, a altura do rosto varia de 1,203 a 1,225 m (2 cm). Isso é a altura do pescoço em cada desenho aprovado.
- **Rival e Prefeito:** a pose é o desenho inteiro, com a escala de todo o elenco pelo mesmo raio de rosto.
  - O centro do rosto fica a menos de 1,3 cm do ponto de apoio nas poses retas.
  - As exceções vêm do próprio desenho aprovado:
    - Rival deboche: −5 cm;
    - Prefeito incredulidade: −7,5 cm, cabeça inclinada e rosto 8 % menor;
    - Rival humilhado: cabeça baixa por desenho, 14 cm mais baixa.
  - Escolhi manter o pé fixo na troca de pose (sem deslizar) e deixar a cabeça seguir o desenho.

## Câmera (números completos em `out/jarro-v5-camera.txt`)
- Órbita em volta do Rafael:
  - olho de 2,5 a 3,0 m, olhando para baixo;
  - distância de 3,85 a 4,75 m;
  - FOV de 44–45° com zoom de 1,00→1,10 ao longo da cena.
- Push-ins: 10 % em 400 ms chegando em 1,2 s (realização), 10 % chegando em 8,5 s (primeira batida) e 8 % chegando em 12,2 s (virada).
- Deriva constante (órbita de 1,2–2°/s mais aproximação/recuo de 0,18–0,21 m/s), com a direção alternando a cada beat.
- **Velocidade:** vale/pico 0,218, PASS. A janela de 1 s mais lenta é 0,160 m/s, PASS.
- **Cobertura:** 0 px fora da imagem aprovada, PASS.
- **Rafael:** ocupa 40–56 % da altura do quadro e fica sempre dentro da margem de 8 %. Rival e Prefeito nunca ficam atrás dele.

## O que não bate (honesto)
1. **Rosto no close:** 37–39 % da largura em 12–15 s, dentro da meta de 35–50 %. Fora do close fica em 29–35 %.
2. **Prefeito no fim:** nos últimos 0,6 s (14,4–15 s) a mão erguida passa a margem de 8 % da borda direita, chegando a 4 % da borda. A mão não sai do quadro.
3. **Jarro entre 2,9 e 3,0 s:** no corte de "baixando o jarro" (jarro na mão, ao lado da perna) para "segurando" (jarro no peito), o jarro pula da mão para o peito. Não existe desenho de subir o jarro.
4. **Batida:** é um corte seco entre dois quadros (mão erguida / mão no jarro), sem interpolação, no estilo da folha.
5. **Desenhos não usados:** braços separados e ciclo de andar não foram usados, porque os beats não pedem andar nem gesto livre.
6. **Prefeito "desconfiado" (0–3 s) e "incredulidade" (8–12 s):** usam o mesmo desenho, porque a folha não traz um desconfiado separado.
7. **Tapete:** ficou um pouco macio onde estava o Rafael original da imagem, como na v4.

Sem a sua aprovação desta cena de teste, não faço o vídeo completo.
