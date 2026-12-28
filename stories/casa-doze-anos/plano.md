# Plano: "Ele vendeu a mesma casa por 12 anos" (HISTÓRIA DE FICÇÃO)
Narração aprovada em 28/12/2026 (166 palavras, 65,0 s, `audio/voice_corte.wav`). Tempos reais da voz. Exceção do animated-shorts-kit registrada só para este vídeo.

## Elenco (tudo do kit)
| Papel | Personagem | Observação |
|---|---|---|
| Ele (o vendedor) | `youngman` | mesmo chapéu de palha do vídeo da placa |
| Padeira | `baker` | mesma da mercearia |
| Policial | `cop` | abre o livro da prefeitura |
| 12 compradores | demais personagens do kit | um por família, cada um com a sua chave |
| Mercearia | `grandma`, `shopper2`, `kid`, `mechanic` | também aparecem no fim, em silêncio |

## Cenários
- Reaproveitado: mercearia, casa amarela com porta que abre, rua, carro vermelho com motorista sentado, dinheiro, luz e câmera da placa.
- Novo, no mesmo estilo: rio com água pintada e margens; ponte em três estados (só pilares, metade, pronta); barco; caminhão de mudança
  com cabine, banco e volante (12 iguais, cores diferentes); chave grande com etiqueta; placa "VENDE-SE"; livro da prefeitura; mala.
- Mundo contínuo: casa, rua, ponte e rio no mesmo mapa, com a ponte apontada para a porta da casa. A virada depende disso.
- Todo texto na tela em português.

## Cenas e câmera
Escala inicial→final; deslocamento em metros do mundo do kit; olho acima da cabeça, mirando para baixo; cada movimento começa 0,3–1,3 s antes
de o anterior terminar; velocidade mínima entre picos acima de 10 %. Cortes secos: 4 (C).
| # | Cena | Início | Dur. | Luz | O que se vê | Escala | Desloc. | Curva | Chega em |
|---|---|---|---|---|---|---|---|---|---|
| 1 | venda | 0,0 | 5,5 | dia | Na porta de casa, placa VENDE-SE; entrega uma chave e recebe dinheiro; molho de chaves na outra mão | 1,00→1,35 | 1,2 direita | Pico suave | "casa", "doze anos" |
| 2 | mercearia (C) | 5,5 | 5,4 | dia | Todos de boca aberta; padeira avisa | 1,45→1,00 | 1,5 esquerda | Pico | "boca aberta" |
| 3 | ombros | 10,9 | 3,4 | dia | Dá de ombros, sorriso de canto | 1,00→1,25 | 1,0 direita | Pico suave | "ponte" |
| 4 | ponte (C) | 14,3 | 4,6 | dia | Ponte pela metade sobre o rio; compradores acenam do outro lado | 1,00→1,12 | 8 esquerda | Freio longo | "pronta", "rio" |
| 5 | chaves | 18,9 | 3,7 | dia | Fila na outra margem, cada um com a sua chave, esperando | 1,00→1,30 | 3,0 direita | Pico | "chave" |
| 6 | riqueza | 22,6 | 4,2 | dia | Carro novo na rua; depois barco no cais | 1,20→1,00 | 6 esquerda | Pico | "carro", "barco" |
| 7 | buzinas | 26,8 | 4,7 | manhã | Ele abre a porta com a caneca; câmera sobe e mostra a ponte pronta | 1,45→1,00 | 7 direita | Pico | "buzinas", "pronta" |
| 8 | caminhões | 31,5 | 8,3 | manhã | 12 caminhões cruzam a ponte; 12 famílias na porta; 12 chaves erguidas para uma fechadura | 1,00→1,45 | 9 esquerda | Pico suave | "caminhões", "chaves", "fechadura" |
| 9 | livro | 39,8 | 7,3 | dia | Policial abre o livro: 12 vendas, 12 impostos; cada linha acende um trecho da ponte | 1,00→1,30 | 2,0 direita | Pico | "livro", "imposto", "ponte" |
| 10 | virada | 47,1 | 4,1 | pôr do sol | Câmera corre pela ponte, tábuas numeradas de 1 a 12, e chega na porta dele | 1,00→1,45 | 12 para a frente | Pico suave | "própria porta" |
| 11 | queda | 51,2 | 5,3 | pôr do sol | Devolve o dinheiro à fila; entrega a chave; porta fecha na frente dele | 1,45→1,00 | 2,0 esquerda | Pico | "centavo", "casa", "prisão" |
| 12 | fim (C) | 56,5 | 8,5 | pôr do sol | Mercearia; ele com a mala; silêncio; padeira sorri | 1,00→1,45 | 1,2 direita | Pico suave | "quarto", "doze anos" |

Frames-herói (thumb): 1 (chave, dinheiro e VENDE-SE), 8 (ele na porta diante de 12 chaves), 10 (ponte terminando na porta).

O estúdio (código) fica em `stories/placa-trocada/estudio/src/videos/04_casa`, junto do motor compartilhado.

## Etapas
1. Peças novas e quadros de teste (ponte e rio, caminhão com motorista de frente e de lado, chave na mão, barco) — mostrar ao Bruno.
2. Encenação, câmera e checks em todos os quadros. Item grave falhando não renderiza.
3. Efeitos (buzinas, motores, chave, água, multidão) e trilha: -14 LUFS, voz sempre por cima.
4. v1 em 540x960, por cena e retomável; medir e corrigir só a maior diferença, v1 a v6. Nenhuma versão é apagada.
5. Final 1080x1920 e três thumbnails só com aprovação explícita.

## Riscos
- 12 caminhões + 12 famílias é a cena mais pesada: repetir a mesma malha e medir o tempo antes do render.
- Água não existe no kit: provar em quadro de teste primeiro.
- Contato novo: rodas na ponte, chave na mão, barco na água, porta. Entram nos checks antes da encenação.
- Sombra e troca de luz já saem corrigidas da placa: igual em 540 e 1080, sem quadro com cor errada no corte.
