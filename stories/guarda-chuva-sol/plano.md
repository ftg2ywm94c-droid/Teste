# Plano: "Ele vendeu guarda-chuva só em dia de sol" (HISTÓRIA DE FICÇÃO)
Roteiro aprovado em 02/01/2027 (158 palavras). Voz Luciano, velocidade 1.0, 56,5 s (`audio/voice_corte.wav`); só pausas longas encurtadas. Tempos reais da voz.
Ferramenta: animated-shorts-kit, principal desde 02/01/2027.

## Elenco (personagens do kit)
| Papel | Personagem | Observação |
|---|---|---|
| Ele | corpo do `magee`, figurino novo | chapéu de palha, camisa clara, suspensório vermelho, bigode; diferente dos heróis anteriores |
| Rival | corpo do `banker`, figurino novo | começa de terno cinza simples; depois terno roxo-vinho, cartola e dente de ouro |
| Cidade | `woman`, `grandma`, `shopper`, `kid`, `baker`, `nurse`, `cop`, `teacher` | riem, fazem fila e voltam com o papelzinho; nunca a mesma pessoa duas vezes no quadro |

## Cenários
- Novo: duas lojas frente a frente na mesma rua. A dele, amarela, com guarda-chuvas abertos coloridos; a do rival, azul-escura, com letreiro aceso.
- Novo: guarda-chuva aberto e fechado, papelzinho, porão lotado de guarda-chuvas, fábrica com água até a janela, água subindo na rua.
- Reaproveitado: rua do centro, chuva, poças, moeda, carro e cadeira.
- Mundo contínuo: loja dele → rua → loja do rival, no mesmo mapa. Porão e fábrica são outros lugares.
- Letreiros: "GUARDA-CHUVAS" (dele) e "SÓ NA CHUVA" (rival). Papelzinho: "VALE UM GUARDA-CHUVA NO DIA EM QUE FALTAR".
- Cor: sol quente na loja dele, azul de chuva na do rival. Sombra perto de 23 %, azul perto de 39 %.

## Cenas e câmera
Escala inicial→final; deslocamento em metros do mundo do kit; olho acima da cabeça, mirando para baixo; cada movimento começa 0,3–1,3 s antes
de o anterior terminar; velocidade mínima entre picos acima de 10 %. Cortes secos: 4 (C).
| # | Cena | Início | Dur. | Luz | O que se vê | Escala | Desloc. | Curva | Chega em |
|---|---|---|---|---|---|---|---|---|---|
| 1 | sol | 0,0 | 4,8 | sol → nuvem | Ele oferece guarda-chuva debaixo de um solão; caem os primeiros pingos e ele baixa a porta | 1,00→1,40 | 1,5 direita | Pico suave | "sol", "loja" |
| 2 | riso | 4,8 | 5,0 | sol | Fregueses riem; moeda numa mão, papelzinho na outra; ele sorri. O texto do papel ainda não aparece | 1,40→1,15 | 2,5 esquerda | Pico | "moeda", "papelzinho" |
| 3 | rival | 9,8 | 5,7 | chuva | A câmera atravessa a rua e a chuva começa; o rival abre a porta e mostra dez dedos de moeda | 1,15→1,35 | 9,0 direita | Pico | "contrário", "dez" |
| 4 | rico | 15,5 | 5,2 | chuva | A fila anda; o rival aparece com terno novo, carro novo e dente de ouro, um em cada palavra | 1,00→1,45 | 4,0 esquerda | Pico suave | "fila", "terno", "carro", "dentes" |
| 5 | provoca | 20,7 | 4,6 | chuva | O rival grita da porta; do outro lado, ele lê jornal na cadeira, seco sob o toldo | 1,45→1,10 | 6,0 direita | Pico | "amigo", "chuva" |
| 6 | mês | 25,3 | 4,7 | chuva forte | A mesma rua alaga em três passos: tornozelo, joelho, barco passando | 1,10→1,00 | 5,0 para cima | Freio longo | "dia", "semana", "mês" |
| 7 | acabou | 30,0 | 4,4 | chuva forte | Prateleira vazia e rival de mãos abertas; corte (C) para a fábrica com água na janela e a chaminé parando | 1,00→1,35 | 3,0 esquerda | Pico | "acabou", "parou" |
| 8 | abre | 34,4 | 4,5 | chuva forte | (C) A porta dele sobe com luz quente; ele entrega o guarda-chuva e fica com o papel | 1,00→1,40 | 2,5 direita | Pico | "abriu", "entregou" |
| 9 | papel | 38,9 | 4,6 | luz da loja | De perto: o papelzinho inteiro e legível na mão dela | 1,40→1,45 | 0,8 esquerda | Pico suave | "Vale", "faltar" |
| 10 | porão | 43,5 | 6,0 | sol → lâmpada | (C) No sol, ele compra a carroça cheia quase de graça; a câmera desce ao porão lotado | 1,45→1,00 | 6,0 para baixo | Pico | "ninguém", "graça", "porão" |
| 11 | fim | 49,5 | 7,0 | chuva | (C) O rival atravessa com água no joelho, terno encharcado; ele olha o céu e responde sorrindo | 1,00→1,45 | 4,0 direita | Pico | "encharcado", "céu", "sol" |

Frames-herói (thumb): 1 (guarda-chuva debaixo do solão), 8 (a loja abre no meio do temporal), 11 (o rival encharcado diante dele).

## Etapas
1. Peças novas e quadros de teste (duas lojas, entrega do guarda-chuva, papel, ele sentado, água na rua, porão, fábrica): mostrar ao Bruno.
2. Encenação, câmera e checks em todos os quadros, com o teste de toque (`sentado.ts`). Item grave falhando não renderiza.
3. Efeitos (chuva leve e forte, trovão, moeda, porta de enrolar, guarda-chuva abrindo, risadas, passos na água) e trilha: -14 LUFS, voz sempre por cima.
4. v1 em 540x960; medir contra os 20 quadros do Rick e corrigir só a maior diferença, v1 a v6.
5. Final 1080x1920 e três thumbnails só com aprovação explícita.

## Riscos
- Guarda-chuva aberto é largo: teste contra rostos, portas e outros guarda-chuvas em todos os quadros.
- Água subindo: pés e pernas cortados na linha da água, sem flutuar.
- A cena 2 não pode entregar a virada: o texto do papel só é legível na 9.
