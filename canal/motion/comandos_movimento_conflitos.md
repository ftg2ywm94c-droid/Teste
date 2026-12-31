# Comandos de movimento (E se? e Raio-X): checagem contra o CLAUDE.md antes de aplicar (31/12/2026)

## Decisão do Bruno (31/12): não mexer no E se?, focar só no Raio-X
- As Partes 1 e 3 (caminhada, pé, oposição, texto espelhado) e a v2 do estacionamento ficam fora desta sessão.
- A Parte 2 entrou no CLAUDE.md do Raio-X como Seção 16 (regra permanente).
- Pendente: refazer ou não a cena A do arrepio (item 4).

## Conflitos levantados

1. **Projeto E se? não está nesta sessão.** Partes 1 e 3 (deslize de pé, pé no chão, oposição braço/perna, texto espelhado) e a v2 do estacionamento dependem do projeto E se?. A sessão só tem o repositório `Teste`, que é do Raio-X, e não há nenhum vídeo de estacionamento aqui. O CLAUDE.md do E se? também não está aqui. Sem o repositório do E se? na sessão, não dá para aplicar.
2. **Deslize de pé: tolerância × reprovação imediata.** O CLAUDE.md §6.1 diz "Pé deslizando = reprovar na hora", sem tolerância. O documento novo diz "deslize máximo 1 cm por quadro". Recomendação: manter a regra de zero deslize visível e usar 1 cm/quadro como limite medido pelo teste automático (acima disso, reprova).
3. **"Cravar no CLAUDE.md dos dois canais."** Este CLAUDE.md é só do Raio-X, e a §5 (estilo abelha) proíbe personagem de corpo inteiro andando. Colocar a Parte 1 (caminhada) aqui contradiz a §5. Recomendação: no CLAUDE.md do Raio-X, entram só a Parte 2 e os testes que se aplicam a ela; a Parte 1 vai no CLAUDE.md do E se?.
4. **Arrepio: o render final já está em andamento.** A cena A está pronta, com a animação aprovada, e a camiseta do arrepio é presa ao corpo, sem pano simulado. Aplicar a Parte 2 obriga a:
   - refazer `anim_A.py` com pano simulado na barra e na manga, e com a hesitação da mão antes de esfregar o antebraço;
   - rodar check_corpo de novo;
   - re-renderizar a cena A (103 quadros, ~25 min).
   O tempo do vídeo não muda. Isso altera uma animação já aprovada, então só faço com o ok do Bruno.
5. **Flecha: "camiseta com cloth de verdade" × proposta B (furo preso ao corpo).** Barra, mangas, costas e gola são pano simulado de verdade e atrasam no recuo e no tremor. Só a região de 7 cm em volta do furo fica presa ao corpo, porque o pano ali atravessava a haste. Isso é compatível com o item 2.1. Fica registrado porque o texto diz "cloth de verdade".

## Sem conflito: aplicado à flecha (vale na animação, que ainda não começou)
- **Roupa atrasada:** a barra e a manga chegam 2 a 4 quadros depois do tronco e balançam até parar, no recuo e no tremor.
- **Antecipação:**
  - Beat 2: a mão sobe, para a ~6 cm da haste tremendo (já está no storyboard aprovado) e hesita 0,15 a 0,3 s.
  - Beat 5: os dedos abrem antes de agarrar (já está no storyboard), com hesitação de 0,2 s antes de fechar.
  - Beat 6a: a mão recua 0,15 s antes de soltar.
- **Peso no recuo:** o ombro vai 8 cm para trás com giro de 9° no tronco (já está no storyboard). O corpo volta devagar e a respiração fica curta depois (beat 6b).
- **Correção encontrada:** no T2 de teste a mão ficou a 15 cm da haste (eu afastei para não atravessar o peito). O storyboard diz ~6 cm, então isso será corrigido.

## Testes automáticos da Parte 2 (a criar em `tools/`)
- **Atraso da roupa:** atraso em quadros entre o movimento do tronco e o da barra e da manga. Passa entre 2 e 4 quadros.
- **Antecipação:** a velocidade da mão inverte ou cai perto de zero por 0,15 a 0,3 s antes do contato.
- **Recuo com giro:** o giro do tronco no impacto fica acima de 5°, e a volta não é linear.
