# Elenco esculpido (caminho B) · relatório parcial, 27/12/2026

O Blender 5.2.6 LTS foi usado só para esculpir. Animação, expressões e render continuam no Remotion/Three.js. Nada foi feito no Cycles.

- Script: `blender/esculpir.py`. Um comando gera os 9 modelos em `public/modelos/*.glb`:
  `blender -b --factory-startup --python blender/esculpir.py`. Os .glb não vão para o git porque são gerados pelo script.
- Tempo de escultura por personagem, em segundos (`out/tempo-escultura.json`): Rafael 1,8 · Rival 1,8 · Prefeito 1,8 · Bruno 1,8 · Dono 1,9 · Hóspede 1,8 · Hóspede 2 1,6 · Motorista 1,9 · cachorro 0,3.
- Cada personagem tem 81 shape keys: 14 paramétricas e as 67 da biblioteca (`expr_<preset>`).
- Comparativos, com a referência à esquerda: `out/comparativo-b1.jpg` (só o Rafael), `b2` (8 humanos) e `b3` (9 personagens, incluindo o cachorro de pelúcia).

## Status: o comparativo AINDA NÃO EMPATOU, então a cena de 15 s não foi renderizada

**Ficou próximo:**
- Tonalidade da pele e cor das roupas.
- Olhos com íris, pupila e brilho.
- Gravata-borboleta vermelha com nó dourado.
- Quepe e uniforme do Motorista.
- Óculos e coque da Hóspede 2.
- Avental com alças do Dono.
- Faixa e cinto dourados do Rival.

**Ficou abaixo:**
1. **Poses:** os braços não reproduzem as poses das folhas (braços cruzados, mão no queixo, mão na cintura, apontar). As mãos flutuam fora do corpo.
2. **Cabelo:** Rival e Hóspede ainda leem como peruca. Prefeito e Bruno ficam com cara de capacete.
3. **Expressões:**
   - Raiva com boca pequena.
   - Gargalhada com o olho fechado sem a linha da pálpebra.
   - Deboche, tédio e pensando pouco diferentes entre si.
4. **Roupa:**
   - Paletó e moletom saem lisos demais.
   - A calça jeans não tem textura.
   - O vestido não tem a saia rodada da folha.
5. **Cachorro:** a pelúcia ficou volumosa demais e o rosto não tem o ar de filhote da referência.

Próximo passo: corrigir os itens 1 a 5 e gerar um novo comparativo.
