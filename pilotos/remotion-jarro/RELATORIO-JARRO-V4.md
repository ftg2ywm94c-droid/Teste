# Jarro 15 s: cena de teste com o pacote aprovado v4 (27/12/2026)

Só usei o que veio no v4: `imagens-aprovadas/poses-simples.webp` e `cena-palacio.webp`. O `personagem_v3.py` serviu só de régua.
Nenhum asset antigo foi usado (recortes, cabeças, palácio 3D e o boneco v3 ficaram de fora).
Os efeitos sonoros são os do piloto (`public/sfx`), porque o v4 não traz áudio. Se eles também estiverem reprovados, sai a trilha.

## Entregas
- `out/jarro-v4-15s.mp4`: 1080x1920, 30 fps, yuv420p, 450 quadros, 15,0 s, áudio AAC (`out/jarro-v4-ffprobe.txt`).
- `out/jarro-v4-grade-2fps.jpg`: grade com 30 quadros e a marca de tempo em cada um.
- `out/jarro-v4-camera.txt`: a câmera beat a beat e os testes.
- Tempo de render: 71 s para os 450 quadros mais 21 s de encode (`out/jarro-v4-tempo.txt`).

## Como foi feito
- **Palácio:** a imagem aprovada, sem o Rafael que vinha desenhado nela.
  - A limpeza é `tools/v4/limpar_palacio.py`: inpaint e clonagem Poisson em faixas ao longo da borda do tapete.
  - A imagem limpa é projetada num corredor 3D ajustado ao ponto de fuga (`tools/v4/corredor.py`): piso, duas paredes, teto e fundo.
  - Assim a câmera anda com parallax real sem sair da imagem. O teste de cobertura dá 0 px fora da imagem em todos os quadros.
- **Rafael:** as 8 poses da folha aprovada foram recortadas em 3x a resolução (`tools/v4/recortar_poses.py`).
  - Cada pose foi separada em corpo e cabeça: a cabeça é a região branca do rosto, mais o traço e o cabelo.
  - As cabeças são trocáveis entre as poses de pé, e cada cabeça tem uma versão piscando.
  - O tamanho da cabeça fica travado: toda cabeça é escalada para o mesmo raio de rosto (263 px na folha, 0,298 m na cena).
  - A cabeça encaixa sempre no mesmo ponto do pescoço. Isso é garantido pela própria construção; não medi no render.
  - Movimento: respiração (0,6 % a cada 2,8 s), balanço de ±0,46°, inclinação da cabeça no pescoço e piscadas de 70 ms.
  - Contato: sombra de contato e sombra projetada no piso.

## Atuação (só assets aprovados)
| tempo | corpo (pose) | cabeça (pose) | intenção |
|---|---|---|---|
| 0–1,2 s | 5 orelha no jarro | (própria) | ouvindo |
| 1,2 s | 4 segurando jarro | 7 surpreso | realização + push-in 10 % |
| 3,4 s | 4 | 3 sorriso, sobrancelha erguida | curioso |
| 7,6 s | 4 | 1 neutro | atento |
| 8,6 / 8,95 s | 4 + tranco de 1 cm | — | duas batidas ocas (som) + push-in 10 % |
| 8,75 s | 4 | 7 surpreso | susto com o som oco |
| 10,3 s | 4 | 3 | curioso (o jarro é oco) |
| 12,2 s | 4 | 2 sorriso de canto | confiante, push-in 8 % e aproximação |

## Câmera (números em `out/jarro-v4-camera.txt`)
- Altura da câmera de 2,7 a 3,3 m, olhando para baixo; FOV de 45 a 46° com zoom de 1,00→1,10 ao longo da cena (lente final de 40,3°).
- Push-ins de 10 %, 10 % e 8 % em 400 ms, chegando na realização (1,2 s), na batida (8,6 s) e na virada (12,2 s).
- Deriva de 0,15 m/s com a direção alternando a cada beat.
- **Teste de velocidade:** vale/pico 0,362, **PASS** (mínimo 0,10). A janela de 1 s mais lenta é 0,20 m/s, **PASS**.
- **Tamanho:** o Rafael ocupa 38–54 % da altura do quadro. O rosto ocupa 33–40 % da largura no trecho de close (12–15 s).
  - Na abertura (5–6,6 s) o rosto cai a 27 %, abaixo da meta de 35–50 %, porque é o plano aberto que revela o palácio.

## O que NÃO bate com os beats (honesto)
Os beats pedem personagens e uma pose que não existem no pacote v4. Pela regra, não improvisei nada, e por isso:
1. **Rival** (deboche ao fundo em 0–3 s, superioridade apontando em 3–8 s, choque em 8–12 s, humilhado em 12–15 s) não aparece.
2. **Prefeito** (incredulidade em 8–12 s) não aparece.
3. **Rafael batendo no jarro** não existe na folha: a batida é só som, mais um tranco de 1 cm no corpo. A mão não bate.
4. A "realização" é um corte seco da pose 5 (orelha no jarro) para a pose 4 com a cabeça surpresa. Não há quadro intermediário de baixar o jarro.
5. O Rafael fica parado no lugar: não há andar nem gesto de braço, porque a folha tem uma pose por ação e não tem membros separados.
6. Sem narração, não há legenda.
7. O tapete ficou um pouco macio onde estava o Rafael original (perto de 340–400, 1370–1520 na imagem). Só aparece em close nessa região.

## Assets que preciso receber (mesmo traço das imagens aprovadas)
- **Rival:** folha com as poses deboche, apontando (superioridade), choque e humilhado, de frente, em fundo branco.
- **Prefeito:** incredulidade (mais uma pose neutra).
- **Rafael:**
  - batendo no jarro (2 quadros: mão levantada e mão no jarro);
  - baixando o jarro da orelha (1 quadro intermediário).
  - Se possível, braços separados do tronco, para articular os gestos.

Sem a sua aprovação desta cena de teste, não faço o vídeo completo.
