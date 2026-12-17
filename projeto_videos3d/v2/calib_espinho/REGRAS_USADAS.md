# C1 (NÃO POSTAR) — regras usadas para chegar a cada item do padrão

> Rascunho. Só entra no CLAUDE.md (seção de qualidade visual) depois da aprovação do Bruno.

## Reflexo e material
- O reflexo vem da própria cena: a cada quadro, um mapa de ambiente (cubo de 256 px) é renderizado no ponto entre a câmera e o foco e vira o ambiente de todos os materiais PBR. Lataria, vidro, cromado, espinho e vitrines refletem a rua, a sala ou a oficina em volta, nunca um céu genérico.
- Pintura de carro = verniz (clearcoat) por cima de um metálico leve, com mapa de poeira na rugosidade (o brilho falha onde tem pó).
- Paredes, chão, asfalto e madeira com textura de foto PBR (cor, normal e rugosidade) em escala real (UV em metros), mais uma camada de sujeira por fachada e uma camada de marcas no asfalto (remendo, pneu, rachadura, bueiro).
- Sol com sombra macia na mesma direção na tomada inteira; o sol só muda quando a história pede (o placar ficando dourado).

## Texto no cenário (2-3 por lugar, em português, contando piada)
- Rua: "FUNILARIA DO TONHO — BATEU? A GENTE DESAMASSA.", "PADARIA PÃO NOSSO", "FIADO SÓ AMANHÃ", "R. DAS FLORES", placa de 30 km/h, placas Mercosul, táxi "DEVAGAR SE VAI AO LONGE".
- Sala: gráfico "BATIDAS POR DIA" com a linha "COM ESPINHO?", folha "BOLÃO DO ESPINHO", caneca "MELHOR CHEFE DO MUNDO *segundo ele".
- Oficina: caixa "ESPINHOS DE AÇO — QTD: 5.000 — FRÁGIL: O MOTORISTA", "NÃO FAZEMOS FIADO NEM MILAGRE".
- Dentro do carro: painel com velocidade e hora, celular no suporte com mensagens da mãe e do chefe.
- Tudo desenhado em canvas com a fonte Poppins carregada antes do primeiro texto.

## Figurante e multidão
- Cada figurante tem roupa, cabelo, pele e gesto próprios (lista RUA_O, COL_O, TRAF_O); ninguém se repete.
- A turma reage junta na palavra certa (riso entra em 0,3 s no "riu"; aplauso no fim), com squash leve no corpo e cabeça balançando.
- Em volta de quem fala, a multidão fica em arco dos dois lados da linha câmera → personagem, nunca na frente dele.

## Tempo passando e número como objeto
- O número da história é o placar "DIAS SEM ACIDENTE" com lâminas que viram de verdade (0 → 1 → 10 → 30), sincronizado com a palavra.
- O tempo passa no cenário: o sol baixa e fica dourado, as luzes da rua acendem, folha caindo, ninho crescendo no placar com o passarinho.
- Dissolve com o personagem parado: uma segunda camada com o cenário do instante anterior some por cima, e o delegado fica no mesmo lugar.

## Câmera e transições
- Câmera sempre deslizando com leve inclinação; chaves por tomada com interpolação suave; nenhum quadro parado.
- Voo descendo de cima da cidade até o personagem para abrir.
- Travessia do vidro: a câmera encosta no para-brisa na oficina, um clarão curto do reflexo e ela já está dentro do carro na rua, na mesma posição relativa ao carro.
- Dentro do carro a câmera anda junto com o carro (referencial do carro) com um leve tremor de rua.

## Interior funcional
- Painel aceso com velocidade baixa e relógio, costura no banco, copo no porta-copos, celular no suporte, retrovisor, forro do teto.
- Cinto do ombro ao quadril calculado das medidas do desenho sentado; óculos descendo pela altura dos olhos; suor escorrendo.
- Porta abrindo de verdade: a lataria tem um recorte no shader no vão da porta, e a porta é uma peça separada com dobradiça.

## Física de contato (regra §15)
- O teste automático usa o próprio elenco (a mesma função que põe o cartão na tela) e as caixas dos modelos (carros por fora e por dentro, porta aberta, volante, espinho, teto, mesa, cadeiras, bancada, paredes, postes, placar, orelhão).
- Dentro do carro o personagem entra em escala 0,68 (1,24 m do assento ao alto da cabeça não cabe sob um teto a 1,38 m).
- Nenhum figurante em cima de carro: o carro do gancho sai antes do aplauso; o trânsito para antes da faixa enquanto a velhinha atravessa; poste e orelhão fora do caminho dela.

## Som
- Um efeito em cada impacto (brilho do espinho, caixa na bancada, catraca, placar virando, espinho saindo, óculos), ambiente próprio por lugar, plateia rindo nas duas vezes e aplaudindo no fim.
- Música ~20 dB abaixo da voz, mudando de clima na virada; 1 s de silêncio antes de "Ela nunca veio".
