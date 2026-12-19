# E se? · Perdeu a perna e voltou aos tubarões

**FATOS REAIS** (rótulo da publicação; decisão do Bruno, 19/12/2026). Não usar "HISTÓRIA DE FICÇÃO".
O zombador é personagem nosso (recurso narrativo); o resto é fato conferido pelo Bruno antes de postar.
Calibração privada: NÃO POSTAR sem o ok do Bruno. Nenhum render final sem aprovação.

Ferramentas: animation-engine + Blender 5.2.6 LTS. Personagens: bonecos fixos do E se? (`docs/personagens-e-se.md`).
Regras permanentes: física de contato (CLAUDE.md) e `tools/check_contact.py` no filme inteiro.

## Narração (voz Luciano, velocidade normal 1,0, eleven_multilingual_v2)
- v1: texto do brief (169 palavras, `script-original-169.txt`) gerou 68,2 s (2,48 palavras/s): longo demais (`v1/`).
- v2 (atual, cortes aprovados pelo Bruno para chegar em 60 s): 147 palavras, **59,2 s**, `script.txt` + `voice.mp3`
  + `words.json`. Cortes só de redundância; os fatos (19 anos, perna direita acima do joelho, 9 anos, artéria,
  7 títulos nacionais de surfe adaptado) ficaram iguais.

## Elenco (só o elenco fixo, reaproveitando os bonecos existentes)
- Rafael (waiter): herói calmo. **Perna direita curta, terminando acima do joelho** — adaptação do boneco aprovado
  (mesmo rosto, mesmo figurino), sem ferimento, sem sangue, sem prótese. Mostrar nos quadros de teste antes dos trechos.
- Rival (swept, terno ameixa): o zombador na areia.
- Hóspede (guest, cabelo laranja, verde-água): a bióloga especialista (analogia da mangueira).
- Hóspede 2 (fur, gorro listrado, roxo, bigode): figurante na praia.

## Restrições de conteúdo
- Beat 2: a espuma cobre o ataque inteiro. Nenhum quadro com mordida, sangue ou a perna sendo arrancada. Se algum
  quadro mostrar contato do tubarão com o corpo, o trecho é refeito (o teste de contato mede tubarão × corpo).
- Tubarão: boca fechada, linha de dentes só sugerida.

## Plano
1. Quadros de teste ANTES dos trechos: tubarão-branco (Blender), cada boneco contra a ficha do elenco (Rafael com a
   perna curta em pé, sentado na prancha e surfando), contatos (em pé, ciclo de passo, contato com o objeto-herói).
2. Voz só depois do ok do texto. 3. Rascunho 540x960 completo + entregas. 4. Prévia só com ok.
