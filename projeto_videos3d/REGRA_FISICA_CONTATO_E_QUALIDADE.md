# REGRA PERMANENTE — FÍSICA DE CONTATO + QUALIDADE VISUAL (texto completo do Bruno, 17/12/2026)

> Pedido do Bruno em 17/12/2026. Vale para os dois canais (E se? e Raio-X) e para todo vídeo novo, sem exceção.
> Vídeo que atravessa objeto, pessoa ou parede não passa no pente fino e não renderiza.
> Este arquivo é a cópia de referência para colar nos documentos do projeto Raio-X (que não está neste repositório).

## PARTE 1 — FÍSICA DE CONTATO (ninguém atravessa nada)

1. **Proxies de colisão em tudo:**
   - Personagem: cápsula invisível em volta do corpo inteiro, mais esferas nas mãos e nos pés.
   - Objetos e cenário: caixa ou cápsula de colisão em parede, porta, mesa, cadeira, tronco, pedra, veículo, tudo que o personagem possa encostar.
   - Outros personagens: cápsula igual, tratada como objeto sólido.

2. **Resolução antes de fechar o quadro:**
   - A cada quadro, testa a cápsula do personagem contra todas as caixas da cena.
   - Se houve penetração, empurra o personagem pra fora pelo caminho mais curto até só encostar, com folga de 1 a 2 cm. Nunca deixa atravessar, nem por um quadro.
   - Deslizamento ao longo da parede é permitido; entrar nela, nunca.

3. **Pés plantados de verdade:**
   - Cada pé lança um raio pra baixo e planta exatamente na altura do chão ou do objeto onde pisa.
   - Pé no chão não desliza: fica travado no ponto enquanto o corpo avança por cima dele. Só sai do lugar levantando.
   - Em escada, pedra ou galho, o pé apoia na superfície real daquele degrau, com o tornozelo acompanhando a inclinação.

4. **Mãos e contato com objeto:**
   - Mão que segura, empurra ou apoia fica travada no ponto de contato do objeto, sem atravessar e sem flutuar a centímetros dele.
   - Objeto segurado acompanha a mão com peso: leve atraso e balanço, nunca colado rígido.
   - Corpo sentado apoia no assento de verdade: quadril na altura do banco, costas encostadas, pés no chão.

5. **Teste automático de penetração (obrigatório antes da prévia):**
   - Varre a animação quadro a quadro medindo penetração entre cápsulas e caixas.
   - Penetração maior que 2 cm em qualquer quadro reprova a prévia. Corrige e testa de novo.
   - Entrega junto da prévia o relatório do teste: maior penetração encontrada e em que segundo.

## PARTE 2 — QUALIDADE VISUAL (reflexo e textura nível Rick)

1. **Materiais PBR em toda superfície:**
   - Cada material com cor, rugosidade e relevo (normal map). Madeira com veio, pedra com grão, tecido com trama, pele com poros, metal com reflexo.
   - Texturas livres de alta resolução (Poly Haven ou equivalente), com escala realista: nada de textura esticada ou repetindo visível.
   - Personagem flat 2D continua flat, mas o cenário 3D é realista e rico em volta dele.

2. **Reflexo e luz de estúdio:**
   - Mapa de ambiente (HDRI) da própria cena iluminando e refletindo nos materiais. É isso que dá o reflexo vivo nas superfícies.
   - Luz principal suave com sombra macia e definida.
   - Luz de preenchimento pra sombra nunca ficar preta: sombra colorida, azul-roxa ou quente conforme a cena.
   - Luz de contorno separando o personagem do fundo.
   - Cena noturna legível com brilho do celular em 50%: fill constante, nunca breu.

3. **Acabamento:**
   - Render com denoise, sem ruído visível no quadro parado.
   - Final em 1080x1920, 30fps, com a saída do ffprobe colada na entrega.
   - Quadro de comparação antes do render final: um quadro em qualidade cheia pro Bruno aprovar material, reflexo e luz.

## PARTE 3 — O QUE NÃO MUDA

- Nenhum render final sem aprovação do Bruno e pente fino quadro a quadro.

> Rodar o teste de penetração já no próximo vídeo de cada canal.

## Como isso se aplica no nosso pipeline (Remotion + three.js, personagem em cartão 2D)

- O personagem é um cartão plano; a cápsula de colisão é a do corpo que o cartão desenha (tronco, cabeça, mãos, pés), na posição do cartão no mundo.
- Sentado: o cartão fica na frente da almofada (quadril sobre o assento, pernas penduradas na frente dele), nunca de pé no meio da cadeira com a frente do assento cortando as pernas.
- O teste de penetração roda em código (no V35: `teste_xavier/scripts/contato35.ts`, que usa o mesmo posicionamento do render em `src/videos/juliane/contato.ts`) sobre a timeline inteira, a 30 quadros por segundo, antes de qualquer prévia. O relatório (maior penetração e segundo) vai junto da prévia para o Bruno.
