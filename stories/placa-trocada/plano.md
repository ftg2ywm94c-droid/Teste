# Plano: "Ele trocou a placa do carro" (HISTÓRIA DE FICÇÃO)
Roteiro aprovado em 27/12/2026 (184 palavras; linhas 11 e 12 ajustadas a pedido do Bruno, aguardando ok). Tempos estimados a 2,84 palavras/s; os reais saem da voz.

## Elenco (tudo do kit)
| Papel | Personagem | Observação |
|---|---|---|
| Ele (Beto, o esperto) | `youngman` | chapéu de palha, colete mostarda; sorriso de canto |
| Vizinho | `oldman` | boina, cabelo branco, óculos pretos fortes, colete marrom |
| Padeira | `baker` | vestido rosa, avental |
| Policial | `cop` | farda azul-marinho, botões dourados |
| Fregueses que riem | `grandma`, `shopper2`, `woman`, `kid`, `mechanic` | plateia da mercearia |

## Cenários
- Reaproveitado: mercearia (interior e fachada), rua do centro com 28 lojas, postes, caixa de correio, ferramentas da oficina, carro.
- Novo, no mesmo estilo: duas casas vizinhas com garagem lado a lado; carro com placa, banco, volante e motorista
  sentado de verdade; radar de rua; duas caixas de correio residenciais; câmera da garagem e tela; envelopes de multa; chave de fenda.
- Letreiros em português. Placas fictícias, legíveis e impossíveis na vida real: a dele é ESP3RTO, a do vizinho é V1Z1NHO.
- Mundo contínuo: casas, rua e mercearia no mesmo mapa.

## Cenas e câmera
Escala inicial→final; deslocamento em metros do mundo do kit; olho acima da cabeça, mirando para baixo.
Cada movimento começa 0,3–1,3 s antes de o anterior terminar. Cortes secos: 4 (C).
| # | Cena | Início | Dur. | Luz | O que se vê | Escala | Desloc. | Curva | Chega em |
|---|---|---|---|---|---|---|---|---|---|
| 1 | troca | 0,0 | 5,6 | noite | Agachado entre os dois carros, uma placa em cada mão; encaixa a do vizinho no dele | 1,00→1,35 | 1,2 direita | Pico suave | "placa", "multa" |
| 2 | riso (C) | 5,6 | 4,6 | dia | Mercearia inteira rindo; padeira aponta | 1,45→1,00 | 1,5 esquerda | Pico | "risada" |
| 3 | ombros | 10,2 | 4,6 | dia | Ele dá de ombros, sorriso de canto; sai pela porta | 1,00→1,25 | 1,0 direita | Pico suave | "pra quem" |
| 4 | radares | 14,8 | 4,6 | dia | Carro passa por três radares, flash em cada um | 1,00→1,12 | 14 com o carro | Freio longo | "primeiro", "segundo", "todos" |
| 5 | correio | 19,4 | 4,9 | dia | Caixa dele vazia; a do vizinho transborda | 1,00→1,30 | 3,0 esquerda | Pico | "vizinho" |
| 6 | policia | 24,3 | 6,0 | dia | Policial com a pilha de multas; vizinho abre a porta assustado | 1,00→1,20 | 2,0 direita | Pico suave | "porta", "quarenta e sete" |
| 7 | garagem | 30,3 | 3,2 | dia | Portão sobe: carro limpo e parado, sem poeira nem teia | 1,20→1,00 | 2,5 esquerda | Pico | "garagem" |
| 8 | placa | 33,5 | 6,7 | dia | Aproximação na placa ESP3RTO; policial olha para a casa ao lado | 1,00→1,45 | 2,0 direita | Pico | "placa", "casa ao lado" |
| 9 | camera (C) | 40,1 | 7,0 | noite | Tela da câmera: 02:00, ele sorrindo com a chave de fenda; abre para vizinho e policial | 1,45→1,00 | 1,5 esquerda | Pico | "mostrou", "sorrindo" |
| 10 | virada (C) | 47,2 | 5,6 | pôr do sol | As duas placas lado a lado; a dele vira assinatura | 1,00→1,40 | 0,8 direita | Pico suave | "deixar a dele" |
| 11 | multas | 52,8 | 5,6 | pôr do sol | 47 envelopes desabam na porta dele; policial atrás | 1,45→1,00 | 2,0 esquerda | Pico | "todas de uma vez" |
| 12 | fim (C) | 58,5 | 6,3 | pôr do sol | Ele paga as multas uma por uma no balcão, na frente de quem riu; todos em silêncio, padeira ergue a sobrancelha. Sem algema | 1,00→1,45 | 1,2 direita | Pico suave | "pra quem?" |

Frames-herói (thumb): 1 (placas nas mãos), 8 (placa ESP3RTO + policial), 11 (avalanche de multas).

Placas ESP3RTO e V1Z1NHO: legíveis com o quadro reduzido a 120 px de largura. No teste de 27/12/2026 já se lê com a placa ocupando 35 % da largura. Mínimos adotados no pico: 45 % cada nas cenas 1 e 10, 60 % na cena 8. Conferir de novo no render.

## Etapas
1. Voz Luciano + tempos das palavras (velocidade 1.0).
2. Peças novas e quadros de teste: motorista no carro (frente e lateral), placa na mão, envelopes no chão, noite e pôr do sol.
3. Encenação, curvas de câmera nomeadas no kit, checks em todos os quadros. Item grave falhando não renderiza.
4. Sons e trilha (-14 LUFS, voz sempre por cima).
5. v1 em 540x960, luz Full, por cena e retomável; assistir inteira em folha de quadros a cada 0,5 s.
6. Medição 20 x 20 com os frames do Rick; só a maior diferença por versão, v1 a v6. Nenhuma versão é apagada.
7. Final 1080x1920 só com aprovação explícita.

## Riscos
- O carro do kit não tem placa, e o motorista dele é um boneco sem braços: precisa ser refeito.
- Os checks do kit não conhecem casas, radares e envelopes: as colisões das peças novas entram antes da encenação.
- Física de contato e personagem em veículo continuam valendo (a exceção cobre só bonecos e Blender).
