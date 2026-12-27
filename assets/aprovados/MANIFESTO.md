# Biblioteca de assets aprovados (fonte única)

Traço aprovado: personagem simples, rosto branco, contorno preto grosso, tronco em cápsula e membros palito.
Só entra o que foi aprovado nesse traço, vindo dos pacotes v4, v5, v6 e câmara v2.

## Regras (Bruno, 27/12/2026)
1. Vídeo novo puxa daqui. Nunca pedir de novo uma pose que já está nesta lista.
2. Pose que não existe: parar e pedir só aquela pose, dizendo o nome do arquivo esperado. Nunca inventar desenho fora do traço aprovado.
3. Asset novo recebido entra na biblioteca e neste manifesto no mesmo commit do vídeo.
4. Nunca apagar nem sobrescrever um asset aprovado sem o ok do Bruno.
   - `tools/aprovados/montar_biblioteca.py` só acrescenta.
   - Se encontrar um arquivo existente diferente do que ia gravar, ele para com erro.
5. Ficam fora da biblioteca:
   - o pacote inicial em estilo 3D/esculpido (elenco, props, cabeças e partes);
   - as folhas de olhos e bocas soltas;
   - os cenários fotorrealistas (`cena-palacio`, `cenario-camara`), que não são do traço.

## Convenções
- Nome: `<personagem>-<pose>.webp`.
  - `-pisca`: mesma pose com os olhos fechados, para a piscada.
  - `-v5`: mesmo nome de pose, mas outro desenho, de outro pacote.
- `pecas/` guarda as camadas de montagem tiradas das mesmas folhas: corpo sem cabeça, cabeça e volante da válvula.
- As poses inteiras são recortes das folhas aprovadas, com fundo transparente, em WebP sem perda.
- `indice.json` tem estes mesmos dados para uso nos scripts.

## Faltando (pedir ao Bruno, não desenhar)

Estes três ainda não foram recebidos no traço simples. Os uploads com policial eram do estilo 3D descartado.

| Arquivo esperado | Quem / pose |
|---|---|
| `rival/rival-pegando-dinheiro.webp` | Rival pegando o dinheiro da mesa |
| `rafael/rafael-trocando-placa.webp` | Rafael trocando a placa |
| `policial/policial-apontando.webp` | Policial (personagem novo no traço simples), apontando |

## Folhas originais (como recebidas) (9)

| Arquivo | Quem | Pose | Pacote | Usado em |
|---|---|---|---|---|
| `folhas/prefeito-folha-extras.webp` | Prefeito | 4 poses (folha) | v6 | Piloto Jarro 15 s (v4–v7) |
| `folhas/prefeito-folha-poses.webp` | Prefeito | 4 poses (folha) | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `folhas/rafael-folha-poses-extras.webp` | Rafael | 10 poses (folha) | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `folhas/rafael-folha-poses-simples.webp` | Rafael | 8 poses (folha) | v4 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `folhas/rafael-folha-sentado.webp` | Rafael | sentado olhando o manômetro (folha) | câmara v2 | Câmara de ar v2 |
| `folhas/rafael-folha-transicao-jarro.webp` | Rafael | 5 poses com jarro (folha) | v6 | Piloto Jarro 15 s (v4–v7) |
| `folhas/rafael-folha-valvula.webp` | Rafael | 3 poses na válvula (folha) | câmara v2 | Câmara de ar v2 |
| `folhas/rival-folha-correndo.webp` | Rival | ciclo de corrida, 4 quadros (folha) | câmara v2 | Câmara de ar v2 |
| `folhas/rival-folha-poses.webp` | Rival | 6 poses (folha) | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |

## Rafael: poses inteiras (28)

| Arquivo | Quem | Pose | Pacote | Usado em |
|---|---|---|---|---|
| `rafael/rafael-acenando.webp` | Rafael | acenando | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/rafael-andando-1.webp` | Rafael | andando 1 | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/rafael-andando-2.webp` | Rafael | andando 2 | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/rafael-andando-3.webp` | Rafael | andando 3 | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/rafael-andando-4.webp` | Rafael | andando 4 | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/rafael-andando.webp` | Rafael | andando | v4 | Piloto Jarro 15 s (v4–v7) |
| `rafael/rafael-apontando-v5.webp` | Rafael | apontando | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1 |
| `rafael/rafael-apontando.webp` | Rafael | apontando | v4 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/rafael-baixando-jarro.webp` | Rafael | baixando jarro | v5 | Piloto Jarro 15 s (v4–v7) |
| `rafael/rafael-batendo-mao-erguida.webp` | Rafael | batendo mao erguida | v5 | Piloto Jarro 15 s (v4–v7) |
| `rafael/rafael-batendo-mao-no-jarro.webp` | Rafael | batendo mao no jarro | v5 | Piloto Jarro 15 s (v4–v7) |
| `rafael/rafael-gargalhada.webp` | Rafael | gargalhada | v4 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/rafael-jarro-baixo.webp` | Rafael | jarro baixo | v6 | Piloto Jarro 15 s (v4–v7) |
| `rafael/rafael-jarro-no-peito.webp` | Rafael | jarro no peito | v6 | Piloto Jarro 15 s (v4–v7) |
| `rafael/rafael-jarro-subindo.webp` | Rafael | jarro subindo | v6 | Piloto Jarro 15 s (v4–v7) |
| `rafael/rafael-mao-erguida.webp` | Rafael | mao erguida | v6 | Piloto Jarro 15 s (v4–v7) |
| `rafael/rafael-mao-no-jarro.webp` | Rafael | mao no jarro | v6 | Piloto Jarro 15 s (v4–v7) |
| `rafael/rafael-ouvindo-jarro.webp` | Rafael | ouvindo jarro | v4 | Piloto Jarro 15 s (v4–v7) |
| `rafael/rafael-parado.webp` | Rafael | parado | v4 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/rafael-segurando-jarro.webp` | Rafael | segurando jarro | v4 | Piloto Jarro 15 s (v4–v7) |
| `rafael/rafael-segurando.webp` | Rafael | segurando | v5 | Piloto Jarro 15 s (v4–v7) |
| `rafael/rafael-sentado-manometro-pisca.webp` | Rafael | sentado, olhos fechados (piscada) | câmara v2 | Câmara de ar v2 |
| `rafael/rafael-sentado-manometro.webp` | Rafael | sentado na cadeira, mão no ouvido, olhando o manômetro | câmara v2 | Câmara de ar v2 |
| `rafael/rafael-sentado.webp` | Rafael | sentado | v4 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1 |
| `rafael/rafael-surpreso-maos.webp` | Rafael | surpreso maos | v4 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/rafael-valvula-alcancando.webp` | Rafael | alcançando a válvula | câmara v2 | Câmara de ar v2 |
| `rafael/rafael-valvula-girando-esforco.webp` | Rafael | girando a válvula com esforço | câmara v2 | Câmara de ar v2 |
| `rafael/rafael-valvula-segurando.webp` | Rafael | as duas mãos no volante da válvula | câmara v2 | Câmara de ar v2 |

## Rival: poses inteiras (20)

| Arquivo | Quem | Pose | Pacote | Usado em |
|---|---|---|---|---|
| `rival/rival-apontando-frente-pisca.webp` | Rival | apontando frente, olhos fechados (piscada) | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rival/rival-apontando-frente.webp` | Rival | apontando frente | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rival/rival-choque-maos-no-rosto-pisca.webp` | Rival | choque maos no rosto, olhos fechados (piscada) | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rival/rival-choque-maos-no-rosto.webp` | Rival | choque maos no rosto | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rival/rival-correndo-1-pisca.webp` | Rival | corrida, quadro 1 de 4, piscada | câmara v2 | Câmara de ar v2 |
| `rival/rival-correndo-1.webp` | Rival | corrida, quadro 1 de 4 | câmara v2 | Câmara de ar v2 |
| `rival/rival-correndo-2-pisca.webp` | Rival | corrida, quadro 2 de 4, piscada | câmara v2 | Câmara de ar v2 |
| `rival/rival-correndo-2.webp` | Rival | corrida, quadro 2 de 4 | câmara v2 | Câmara de ar v2 |
| `rival/rival-correndo-3-pisca.webp` | Rival | corrida, quadro 3 de 4, piscada | câmara v2 | Câmara de ar v2 |
| `rival/rival-correndo-3.webp` | Rival | corrida, quadro 3 de 4 | câmara v2 | Câmara de ar v2 |
| `rival/rival-correndo-4-pisca.webp` | Rival | corrida, quadro 4 de 4, piscada | câmara v2 | Câmara de ar v2 |
| `rival/rival-correndo-4.webp` | Rival | corrida, quadro 4 de 4 | câmara v2 | Câmara de ar v2 |
| `rival/rival-deboche-apontando-pisca.webp` | Rival | deboche apontando, olhos fechados (piscada) | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rival/rival-deboche-apontando.webp` | Rival | deboche apontando | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rival/rival-humilhado-cabeca-baixa-pisca.webp` | Rival | humilhado cabeca baixa, olhos fechados (piscada) | v5 | Piloto Jarro 15 s (v4–v7) |
| `rival/rival-humilhado-cabeca-baixa.webp` | Rival | humilhado cabeca baixa | v5 | Piloto Jarro 15 s (v4–v7) |
| `rival/rival-raiva-gritando-pisca.webp` | Rival | raiva gritando, olhos fechados (piscada) | v5 | Piloto Jarro 15 s (v4–v7) |
| `rival/rival-raiva-gritando.webp` | Rival | raiva gritando | v5 | Piloto Jarro 15 s (v4–v7) |
| `rival/rival-superioridade-bracos-cruzados-pisca.webp` | Rival | superioridade bracos cruzados, olhos fechados (piscada) | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rival/rival-superioridade-bracos-cruzados.webp` | Rival | superioridade bracos cruzados | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |

## Prefeito: poses inteiras (16)

| Arquivo | Quem | Pose | Pacote | Usado em |
|---|---|---|---|---|
| `prefeito/prefeito-desconfiado-mao-no-queixo-pisca.webp` | Prefeito | desconfiado mao no queixo, olhos fechados (piscada) | v6 | Piloto Jarro 15 s (v4–v7) |
| `prefeito/prefeito-desconfiado-mao-no-queixo.webp` | Prefeito | desconfiado mao no queixo | v6 | Piloto Jarro 15 s (v4–v7) |
| `prefeito/prefeito-incredulidade-sobrancelha-pisca.webp` | Prefeito | incredulidade sobrancelha, olhos fechados (piscada) | v5 | Piloto Jarro 15 s (v4–v7) |
| `prefeito/prefeito-incredulidade-sobrancelha.webp` | Prefeito | incredulidade sobrancelha | v5 | Piloto Jarro 15 s (v4–v7) |
| `prefeito/prefeito-incredulo-bracos-pisca.webp` | Prefeito | incredulo bracos, olhos fechados (piscada) | v6 | Piloto Jarro 15 s (v4–v7) |
| `prefeito/prefeito-incredulo-bracos.webp` | Prefeito | incredulo bracos | v6 | Piloto Jarro 15 s (v4–v7) |
| `prefeito/prefeito-neutro-pisca.webp` | Prefeito | neutro, olhos fechados (piscada) | v5 | Piloto Jarro 15 s (v4–v7) |
| `prefeito/prefeito-neutro-v6-pisca.webp` | Prefeito | neutro, olhos fechados (piscada) | v6 | Piloto Jarro 15 s (v4–v7) |
| `prefeito/prefeito-neutro-v6.webp` | Prefeito | neutro | v6 | Piloto Jarro 15 s (v4–v7) |
| `prefeito/prefeito-neutro.webp` | Prefeito | neutro | v5 | Piloto Jarro 15 s (v4–v7) |
| `prefeito/prefeito-raiva-apontando-pisca.webp` | Prefeito | raiva apontando, olhos fechados (piscada) | v5 | Piloto Jarro 15 s (v4–v7) |
| `prefeito/prefeito-raiva-apontando.webp` | Prefeito | raiva apontando | v5 | Piloto Jarro 15 s (v4–v7) |
| `prefeito/prefeito-surpreso-maos-no-rosto-pisca.webp` | Prefeito | surpreso maos no rosto, olhos fechados (piscada) | v6 | Piloto Jarro 15 s (v4–v7) |
| `prefeito/prefeito-surpreso-maos-no-rosto.webp` | Prefeito | surpreso maos no rosto | v6 | Piloto Jarro 15 s (v4–v7) |
| `prefeito/prefeito-surpreso-pisca.webp` | Prefeito | surpreso, olhos fechados (piscada) | v5 | Piloto Jarro 15 s (v4–v7) |
| `prefeito/prefeito-surpreso.webp` | Prefeito | surpreso | v5 | Piloto Jarro 15 s (v4–v7) |

## Rafael: peças de montagem 2.5D (corpo, cabeça, camadas) (42)

| Arquivo | Quem | Pose | Pacote | Usado em |
|---|---|---|---|---|
| `rafael/pecas/rafael-acenando-corpo.webp` | Rafael | acenando, corpo sem cabeça (montagem 2.5D) | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/pecas/rafael-andando-1-corpo.webp` | Rafael | andando 1, corpo sem cabeça (montagem 2.5D) | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/pecas/rafael-andando-2-corpo.webp` | Rafael | andando 2, corpo sem cabeça (montagem 2.5D) | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/pecas/rafael-andando-3-corpo.webp` | Rafael | andando 3, corpo sem cabeça (montagem 2.5D) | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/pecas/rafael-andando-4-corpo.webp` | Rafael | andando 4, corpo sem cabeça (montagem 2.5D) | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/pecas/rafael-andando-cabeca-pisca.webp` | Rafael | cabeça piscando da pose andando | v4 | Piloto Jarro 15 s (v4–v7) |
| `rafael/pecas/rafael-andando-cabeca.webp` | Rafael | cabeça da pose andando | v4 | Piloto Jarro 15 s (v4–v7) |
| `rafael/pecas/rafael-andando-corpo.webp` | Rafael | andando, corpo sem cabeça (montagem 2.5D) | v4 | Piloto Jarro 15 s (v4–v7) |
| `rafael/pecas/rafael-apontando-cabeca-pisca.webp` | Rafael | cabeça piscando da pose apontando | v4 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/pecas/rafael-apontando-cabeca.webp` | Rafael | cabeça da pose apontando | v4 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/pecas/rafael-apontando-corpo.webp` | Rafael | apontando, corpo sem cabeça (montagem 2.5D) | v4 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/pecas/rafael-apontando-v5-corpo.webp` | Rafael | apontando, corpo sem cabeça (montagem 2.5D) | v5 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1 |
| `rafael/pecas/rafael-baixando-jarro-corpo.webp` | Rafael | baixando jarro, corpo sem cabeça (montagem 2.5D) | v5 | Piloto Jarro 15 s (v4–v7) |
| `rafael/pecas/rafael-batendo-mao-erguida-corpo.webp` | Rafael | batendo mao erguida, corpo sem cabeça (montagem 2.5D) | v5 | Piloto Jarro 15 s (v4–v7) |
| `rafael/pecas/rafael-batendo-mao-no-jarro-corpo.webp` | Rafael | batendo mao no jarro, corpo sem cabeça (montagem 2.5D) | v5 | Piloto Jarro 15 s (v4–v7) |
| `rafael/pecas/rafael-gargalhada-cabeca-pisca.webp` | Rafael | cabeça piscando da pose gargalhada | v4 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/pecas/rafael-gargalhada-cabeca.webp` | Rafael | cabeça da pose gargalhada | v4 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/pecas/rafael-gargalhada-corpo.webp` | Rafael | gargalhada, corpo sem cabeça (montagem 2.5D) | v4 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/pecas/rafael-jarro-baixo-corpo.webp` | Rafael | jarro baixo, corpo sem cabeça (montagem 2.5D) | v6 | Piloto Jarro 15 s (v4–v7) |
| `rafael/pecas/rafael-jarro-no-peito-corpo.webp` | Rafael | jarro no peito, corpo sem cabeça (montagem 2.5D) | v6 | Piloto Jarro 15 s (v4–v7) |
| `rafael/pecas/rafael-jarro-subindo-corpo.webp` | Rafael | jarro subindo, corpo sem cabeça (montagem 2.5D) | v6 | Piloto Jarro 15 s (v4–v7) |
| `rafael/pecas/rafael-mao-erguida-corpo.webp` | Rafael | mao erguida, corpo sem cabeça (montagem 2.5D) | v6 | Piloto Jarro 15 s (v4–v7) |
| `rafael/pecas/rafael-mao-no-jarro-corpo.webp` | Rafael | mao no jarro, corpo sem cabeça (montagem 2.5D) | v6 | Piloto Jarro 15 s (v4–v7) |
| `rafael/pecas/rafael-parado-cabeca-pisca.webp` | Rafael | cabeça piscando da pose parado | v4 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/pecas/rafael-parado-cabeca.webp` | Rafael | cabeça da pose parado | v4 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/pecas/rafael-parado-corpo.webp` | Rafael | parado, corpo sem cabeça (montagem 2.5D) | v4 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/pecas/rafael-segurando-corpo.webp` | Rafael | segurando, corpo sem cabeça (montagem 2.5D) | v5 | Piloto Jarro 15 s (v4–v7) |
| `rafael/pecas/rafael-segurando-jarro-cabeca-pisca.webp` | Rafael | cabeça piscando da pose segurando jarro | v4 | Piloto Jarro 15 s (v4–v7) |
| `rafael/pecas/rafael-segurando-jarro-cabeca.webp` | Rafael | cabeça da pose segurando jarro | v4 | Piloto Jarro 15 s (v4–v7) |
| `rafael/pecas/rafael-segurando-jarro-corpo.webp` | Rafael | segurando jarro, corpo sem cabeça (montagem 2.5D) | v4 | Piloto Jarro 15 s (v4–v7) |
| `rafael/pecas/rafael-sentado-cabeca-pisca.webp` | Rafael | cabeça piscando da pose sentado | v4 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1 |
| `rafael/pecas/rafael-sentado-cabeca.webp` | Rafael | cabeça da pose sentado | v4 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1 |
| `rafael/pecas/rafael-sentado-corpo.webp` | Rafael | sentado, corpo sem cabeça (montagem 2.5D) | v4 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1 |
| `rafael/pecas/rafael-surpreso-maos-cabeca-pisca.webp` | Rafael | cabeça piscando da pose surpreso maos | v4 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/pecas/rafael-surpreso-maos-cabeca.webp` | Rafael | cabeça da pose surpreso maos | v4 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/pecas/rafael-surpreso-maos-corpo.webp` | Rafael | surpreso maos, corpo sem cabeça (montagem 2.5D) | v4 | Piloto Jarro 15 s (v4–v7); Câmara de ar v1; Câmara de ar v2 |
| `rafael/pecas/rafael-valvula-alcancando-sem-volante.webp` | Rafael | pose alcançando sem o volante (camada de baixo) | câmara v2 | Câmara de ar v2 |
| `rafael/pecas/rafael-valvula-alcancando-volante.webp` | Rafael | camada do volante da pose alcançando | câmara v2 | Câmara de ar v2 |
| `rafael/pecas/rafael-valvula-girando-esforco-sem-volante.webp` | Rafael | pose girando sem o volante (camada de baixo) | câmara v2 | Câmara de ar v2 |
| `rafael/pecas/rafael-valvula-girando-esforco-volante.webp` | Rafael | camada do volante da pose girando | câmara v2 | Câmara de ar v2 |
| `rafael/pecas/rafael-valvula-segurando-sem-volante.webp` | Rafael | pose segurando sem o volante (camada de baixo) | câmara v2 | Câmara de ar v2 |
| `rafael/pecas/rafael-valvula-segurando-volante.webp` | Rafael | camada do volante da pose segurando | câmara v2 | Câmara de ar v2 |

Total: 115 arquivos.
