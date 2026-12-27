# Relatório: Câmara de ar v2, prévia corrigida para pente fino

Este é só a prévia. O render final não foi feito: ele depende da aprovação explícita do Bruno. Nada foi postado.

## Entregas
Todas ficam em `pilotos/remotion-jarro/out/camara/`:
- `previa-camara-v2-1080x1920.mp4`: o mestre, em H.264 CRF 17, yuv420p, 30 fps.
- `previa-camara-v2-1080x1920-leve.mp4`: a mesma prévia em CRF 23, para ver no celular.
- `grade-2fps.jpg`, `ffprobe.txt`, `loudness.txt`.
- `quadros/`: frames de contato e frames-herói.
- `checks.json` e `camspeed.json`.
- `partes/`: o render retomável, um arquivo por beat. O comando é `tools/camara/render_partes.sh`, e `--status` mostra o que já está pronto.

Também entregues:
- Auditoria técnica: `docs/auditoria-tecnica-camara.md` e `docs/auditoria/`.
- Quadros de teste: `docs/auditoria/quadros-teste-v2-32.jpg` (32 quadros, antes dos últimos ajustes) e `docs/auditoria/quadros-teste-v2-corrigidos.jpg`.

## ffprobe e loudness
| Medida | Valor |
|---|---|
| Vídeo | h264 1080x1920, 30/1, yuv420p |
| Quadros e duração | 1722 quadros, 57,40 s |
| Áudio | AAC, 57,39 s |
| Arquivo mestre | 168,9 MB |
| Arquivo leve | 74,9 MB |
| Loudness integrado | **-14,1 LUFS** |
| LRA | 2,1 LU |
| Pico da mix antes do encode | -1,0 dBFS |

## Tempo de render
- Prévia completa: **84 min 59 s** (5099 s).
- Feita em 12 partes retomáveis, com os 6 recursos ligados, swangle sem GPU e 4 processos; cerca de 2,96 s por quadro.

| Beat | Tempo de render |
|---|---|
| B1 | 310 s |
| B2 | 677 s |
| B3 | 363 s |
| B4 | 457 s |
| B5 | 291 s |
| B6 | 555 s |
| B7 | 291 s |
| B8 | 401 s |
| B9 | 440 s |
| B10 | 401 s |
| B11 | 564 s |
| B12 | 346 s |

- Pós-processamento (encode, cópia leve, grade, quadros e loudness): 5 min.
- A v1 levou 59 min. A diferença vem dos recursos da auditoria, sobretudo o PBR (ver `docs/auditoria-tecnica-camara.md`).

## Roteiro
- Roteiro v2 do Bruno: `stories/camara-de-ar-v2/script.txt`, 163 palavras, 57,4 s.
- Voz Luciano: FOhTvAmqIK234DPck9zT, eleven_multilingual_v2, velocidade 1.0. Os tempos de cada palavra estão em `words.json`.
- A válvula vermelha é plantada aos 13–19 s (B4) e paga na analogia da panela de pressão (B9, 38,9–43,6 s).
- O final faz loop: a câmera volta exatamente ao quadro de abertura (k0), com Rafael na porta.

## Os 15 itens da correção

| # | Item | Situação | Como ficou |
|---|---|---|---|
| 1 | Gancho 0–4 s | **fechado** | Rafael na porta olhando para a câmera, com o Rival rindo ao lado. Rostos separados: Rafael em x 0,67 e Rival em x 0,24 no quadro de 0,3 s. A porta-cofre e o relógio 04:00 aparecem no primeiro frame. |
| 2 | Sentado certo | **fechado, com ajuste declarado** | Pose do pacote `rafael-sentado.webp`: bumbum no assento de 0,45 m, coxa na horizontal, canela na vertical e pé no chão (o check confere pé em y 0). O desenho sentado é escalado a 0,82 para o assento cair em 0,45 m (cabeça 0,245 m nesse trecho). |
| 3 | Relógio coerente | **fechado** | `segRelogio(t)` conta 04:00 até zerar, acelerando quando a narração acelera, sem pulo. No loop ele volta a 04:00 na palavra "relógio" (54,65 s). |
| 4 | Válvula | **fechado, com ajuste declarado** | Rafael anda até a válvula (38,9–41,0 s, pé plantado) e gira com a pose do pacote `rafael-valvula.webp`, braço de tamanho normal. O volante desenhado da pose fica sobre o volante 3D de 41,0 a 46,3 s e gira em camada. A válvula foi mudada 0,4 m na parede (z 1,35) para abrir o corredor. |
| 5 | Rival correndo e sensor | **fechado, com 1 desvio** | Rival em ciclo de corrida (`rival-correndo.webp`) de 48,5 a 51,5 s. O sensor do chão é visível, com LED, placa "SENSOR" e apito. A porta dispara em seguida e bate em 52,45–52,95 s. O pacote não tem pose de pegar o dinheiro: o Rival aponta para o dinheiro, sem gesto improvisado. |
| 6 | Pressão com causa visível | **fechado** | A ordem na tela é a mesma da física: (1) o ventilador empurra ar, com fitas e poeira (20 s); (2) as venezianas da saída fecham e aparece "SAÍDA FECHADA" (21–24,6 s); (3) o ponteiro sobe e entra no vermelho (34,3–35,5 s); (4) o ouvido estala depois disso; (5) a porta força presa e a luz vermelha acende. |
| 7 | Pé no chão | **fechado** | O check marca pé fora do apoio em 0 quadros e personagem atravessando em 0. Há sombra de contato sob cada pé. Os 2 saltos de sentar e levantar (18,85–19,15 s e 38,95–39,25 s) ficam fora do teste e estão declarados. |
| 8 | Escala real | **fechado** | Ver a tabela de alturas abaixo. |
| 9 | Contato | **fechado** | `tools/camara/check_camara.mjs` rodou antes do render: 0 quadros com algo atravessando. |
| 10 | Biblioteca própria PBR CC0 | **fechado** | `src/biblioteca/modulos.ts`: 15 materiais Poly Haven e ambientCG, fonte e licença em `public/biblioteca/tex/FONTES.json`. Nenhuma imagem do Muse no cenário. |
| 11 | Quatro ambientes vivos | **fechado** | Exterior: rua com carro passando, árvores ao vento e folhas no chão. Corredor/galpão: empilhadeira indo e voltando e luminárias com feixe. Dentro da câmara: ventilador, poeira, embaçamento e luz vermelha. Close da válvula: canos vibrando e jato de ar. |
| 12 | Cada beat declara cenário e câmera | **fechado** | Ver as tabelas abaixo. O raio do rosto fica travado em 0,298 m, com variação 0. |
| 13 | Efeitos ElevenLabs | **fechado** | 13 arquivos gerados (12 efeitos e 1 trilha), em `stories/camara-de-ar-v2/sfx/`. |
| 14 | Voz dona do vídeo | **fechado** | Voz em -14,2 LUFS e mix em -14,0 LUFS. Efeitos de 6,5 a 9,5 dB abaixo da voz, com ducking. As risadas caem só em pausas. A trilha é baixa e corta seco no loop. |
| 15 | Relatório de som | **fechado** | Ver a tabela de som abaixo. |

## Alturas declaradas (escala real)

| Elemento | Medida |
|---|---|
| Personagem em pé | 1,70 m (nas poses da válvula, 1,72 m) |
| Personagem sentado | desenho escalado a 0,82, para o assento cair em 0,45 m |
| Porta | vão de 2,10 m (porta-cofre de Ø 2,10 m) |
| Mesa | 0,75 m |
| Assento | 0,45 m |
| Pé-direito | 4,0 m na câmara e 4,6 m no galpão |

## Cenário e mundo por beat

| Beat | Tempo | Narração | Cenário | O que se move no mundo |
|---|---|---|---|---|
| B1 | 0.00–3.58 | gancho | galpão do laboratório | empilhadeira cruzando ao fundo, carro na rua, relógio 04:00, Rival rindo |
| B2 | 3.58–10.40 | você vê | galpão -> vão da porta -> dentro da câmara | Rafael entra andando, ventilador e poeira, LED do sensor |
| B3 | 10.40–15.00 | aceitou / Rival riu | dentro, porta aberta para o galpão | Rival debocha no galpão, empilhadeira ao fundo, ventilador |
| B4 | 15.00–19.40 | válvula plantada | parede direita: painel + válvula | LEDs do painel, tela, fitas do ventilador |
| B5 | 19.40–25.00 | porta trava, ar entra, saída fecha | dentro da câmara | porta bate e trava, venezianas da saída fecham, fitas e poeira empurradas |
| B6 | 25.00–31.00 | vidro embaça, ouvido estala | dentro: porta e cadeira | embaçamento, ponteiro subindo, canos começam a vibrar |
| B7 | 31.00–34.30 | Rival bate no vidro | dentro: janela da porta | batidas, embaçado limpo pela mão, poeira |
| B8 | 34.30–38.90 | ponteiro no vermelho, porta presa | close do manômetro -> sala | ponteiro no vermelho, luz vermelha e giroflex, porta forçando, papelada tremendo |
| B9 | 38.90–43.60 | lembrou da válvula | close da válvula | Rafael anda, canos vibrando, luz vermelha |
| B10 | 43.60–48.00 | girou, ar escapou, porta abriu | close da válvula -> porta | volante gira, jato de ar, ponteiro cai, vidro desembaça, porta abre |
| B11 | 48.00–54.20 | Rival entra correndo, sensor, porta fecha | vão -> dentro -> galpão | Rival corre, sensor acende, porta bate, empilhadeira |
| B12 | 54.20–57.40 | relógio recomeça (loop) | galpão | relógio volta a 04:00 e conta, empilhadeira, carro na rua |

## Câmera de cada movimento
Curvas: Pico, Pico suave e Freio longo (CLAUDE.md). O zoom vai de 1,00 a 1,10 ao longo de cada beat, de forma contínua; o
resíduo do beat anterior se desfaz em 0,8 s, sem salto. Há uma deriva circular de raio 0,35 m e período 7 s, e a câmera
nunca para.

| Movimento | Tempo (s) | Duração | Deslocamento | FOV | Zoom | Curva |
|---|---|---|---|---|---|---|
| B1 GALPÃO gancho: aproxima de Rafael na porta + Rival rindo ao lado (chega em "minutos") | 0.00–2.90 | 2.90 s | 1.11 m | 50→50 | 1.00→1.10 | freioLongo |
| B1 push-in de impacto em "minutos" | 2.50–2.90 | 0.40 s | push 0.12 | — | 1.09→1.10 | picoSuave |
| B2 viagem: vai para trás do Rafael entrando pela porta (chega em "câmara") | 1.70–5.90 | 4.20 s | 3.32 m | 50→46 | 1.04→1.01 | picoSuave |
| B2 viagem: atravessa o vão da porta para dentro (chega em "laboratório") | 4.70–7.00 | 2.30 s | 3.68 m | 46→48 | 1.00→1.05 | picoSuave |
| B2 DENTRO: sobe e revela sensor, cadeira e mesa (chega em "sentado") | 5.80–8.30 | 2.50 s | 1.32 m | 48→48 | 1.01→1.09 | picoSuave |
| B2 desliza até o dinheiro na mesa (chega em "mil") | 7.10–9.50 | 2.40 s | 3.76 m | 48→40 | 1.06→1.10 | freioLongo |
| B3 abre para o Rafael aceitando, porta aberta ao fundo (chega em "aceitou") | 8.30–11.00 | 2.70 s | 0.63 m | 40→45 | 1.09→1.01 | picoSuave |
| B3 vira para a porta: Rival rindo no galpão (chega em "riu") | 10.40–12.70 | 2.30 s | 1.32 m | 45→42 | 1.10→1.05 | picoSuave |
| B3 empurra no Rival debochando (chega em "fácil") | 11.50–14.30 | 2.80 s | 0.77 m | 42→42 | 1.01→1.10 | picoSuave |
| B4 viagem para o alto do fundo: válvula vermelha na frente, Rafael atrás olhando (chega em "válvula") | 13.40–16.00 | 2.60 s | 2.90 m | 42→46 | 1.09→1.01 | picoSuave |
| B4 desce e aproxima da válvula, Rafael ao fundo (chega em "painel") | 14.70–17.30 | 2.60 s | 0.45 m | 46→44 | 1.10→1.06 | picoSuave |
| B4 recua para o Rafael sem dar importância (chega em "importância") | 16.10–18.60 | 2.50 s | 1.08 m | 44→45 | 1.01→1.10 | picoSuave |
| B5 porta fechando e travando (chega em "travou") | 17.40–20.30 | 2.90 s | 2.16 m | 45→44 | 1.07→1.00 | pico |
| B5 sobe para o ventilador empurrando ar (chega em "ventilador") | 20.00–21.60 | 1.60 s | 1.53 m | 44→46 | 1.01→1.02 | picoSuave |
| B5 desce até a saída de ar fechada (chega em "fechada") | 20.80–24.60 | 3.80 s | 1.33 m | 46→45 | 1.01→1.10 | picoSuave |
| B5 push-in curto em "fechada" | 22.90–24.60 | 1.70 s | push 0.28 | — | 1.08→1.10 | picoSuave |
| B6 vidro da porta embaçando (chega em "embaçou") | 24.10–26.30 | 2.20 s | 1.34 m | 45→42 | 1.10→1.00 | picoSuave |
| B6 gira até o Rafael sentado, mão no ouvido (chega em "estalou") | 25.10–28.35 | 3.25 s | 3.49 m | 42→46 | 1.10→1.07 | picoSuave |
| B6 push-in de reação no ouvido | 27.95–28.35 | 0.40 s | push 0.1 | — | 1.05→1.07 | picoSuave |
| B7 volta ao vidro: Rival bate (chega em "bateu") | 27.15–31.90 | 4.75 s | 3.41 m | 46→43 | 1.02→1.01 | picoSuave |
| B7 recua um passo: Rival manda relaxar (chega em "relaxar") | 30.70–33.30 | 2.60 s | 0.32 m | 43→45 | 1.10→1.09 | freioLongo |
| B8 CLOSE manômetro: ponteiro entra no vermelho (chega em "vermelho") | 32.90–35.50 | 2.60 s | 2.14 m | 45→40 | 1.07→1.01 | picoSuave |
| B8 recua: sala vermelha, porta presa, Rafael sentado (chega em "pressão") | 34.30–38.10 | 3.80 s | 4.26 m | 40→48 | 1.10→1.10 | picoSuave |
| B9 aproxima do Rafael lembrando da válvula (chega em "válvula") | 36.80–40.10 | 3.30 s | 0.74 m | 48→46 | 1.07→1.01 | picoSuave |
| B9 CLOSE da válvula na analogia (chega em "panela") | 38.90–42.35 | 3.45 s | 0.62 m | 46→46 | 1.10→1.09 | freioLongo |
| B10 push-in de impacto em "girou" | 43.60–44.00 | 0.40 s | push 0.12 | — | 1.10→1.05 | picoSuave |
| B10 desliza com o jato de ar escapando (chega em "escapou") | 41.15–45.30 | 4.15 s | 0.43 m | 46→46 | 1.04→1.02 | picoSuave |
| B10 vira para a porta abrindo sozinha (chega em "abriu") | 44.10–47.10 | 3.00 s | 0.89 m | 46→50 | 1.02→1.10 | picoSuave |
| B11 viagem: vai até o vão, Rafael sai e o Rival entra correndo (chega em "correndo") | 45.60–48.90 | 3.30 s | 3.50 m | 50→50 | 1.04→1.00 | picoSuave |
| B11 acompanha o Rival até o sensor do chão (chega em "sensor") | 47.70–51.10 | 3.40 s | 1.12 m | 50→50 | 1.10→1.05 | picoSuave |
| B11 viagem: sai pelo vão antes de a porta bater (galpão) | 50.40–52.50 | 2.10 s | 4.40 m | 50→46 | 1.02→1.09 | picoSuave |
| B11 GALPÃO: recua vendo a porta bater (chega em "fechou") | 51.65–52.95 | 1.30 s | 2.37 m | 46→44 | 1.08→1.10 | picoSuave |
| B12 recua e mostra o relógio bandeira zerando sobre os dois (chega em "relógio") | 51.75–54.65 | 2.90 s | 1.35 m | 44→48 | 1.08→1.03 | freioLongo |
| B12 recua para a porta: Rafael ao lado, Rival preso na janela (loop na porta) | 53.45–57.40 | 3.95 s | 2.97 m | 48→44 | 1.10→1.10 | picoSuave |

**Teste de velocidade** (`tools/camara/check_camspeed.py`, PASS):
- 21 picos e 20 pares;
- menor razão vale ÷ pico de 11,6 % (o limite é 10 %), maior de 59,8 %;
- 0 janelas de 1 s com a câmera quase parada.

## Testes antes do render

| Teste | Resultado |
|---|---|
| câmera dentro de geometria | 0 quadros |
| câmera perto da folha da porta, de móveis ou de personagem | 0 / 0 / 0 |
| pé fora do apoio | 0 |
| personagem atravessando cadeira, mesa, painel, válvula ou parede | 0 |
| cano na parede | 0 cm |
| tamanho da cabeça | raio 0,298 m, variação 0 |
| frames-herói (13) | 13 passam |
| **pé na faixa da legenda** | **NÃO FECHOU por completo, ver abaixo** |

**Pé na legenda (honesto).** A faixa da legenda começa em 0,854 da altura do quadro. O pé passa dela por pouco tempo em
6 trechos de caminhada perto da câmera, quando o personagem sai pela borda de baixo:

| Tempo | Quem | Pé chega a |
|---|---|---|
| 3,67–4,00 s | Rafael | 0,876 |
| 5,87–5,97 s | Rafael | 0,975 |
| 14,67–14,73 s | Rafael | 0,992 |
| 40,17–40,63 s | Rafael | 0,996 |
| 47,63–47,83 s | Rafael | 0,985 |
| 51,07–51,13 s | Rival | 0,955 |

São de 0,07 a 0,47 s cada, sempre com o pé saindo do quadro, nunca parado atrás da legenda. Há também 5 quadros-limite
em 0,845–0,848, que ainda ficam acima da faixa. Corrigir de vez exige subir a câmera nesses trechos, o que quebrava a
geometria ou o teste de velocidade nas tentativas desta rodada.

## Som: efeitos, entrada e nível

| Efeito | Entra (s) | Duração | Tipo | RMS vs voz falando (dB) | Nota |
|---|---|---|---|---|---|
| porta_aco_trava | 20.15 | 2.2 s | efeito | -7.2 | porta de aço bate e trava (fim do fechamento 20,25 s, trava 20,3 s) |
| vapor_chiado | 20.60 | 30.0 s | ambiente | -18.0 | ar entrando com a saída fechada, até o ar escapar (45,3 s) |
| relogio_apita_acelera | 22.00 | 10.0 s | efeito | -6.7 | relógio apitando e acelerando enquanto a contagem acelera (22-34 s) |
| ouvido_estala | 28.96 | 0.8 s | efeito | -6.5 | ouvido estala logo depois de "estalou" (28,35-28,96 s) |
| risada_rival | 30.76 | 0.6 s | risada | -6.5 | risada debochada curta do Rival, dentro da pausa 30,76-31,36 s |
| palma_vidro | 31.84 | 1.5 s | efeito | -8.5 | palma batendo no vidro nas batidas 31,86 / 32,12 / 32,38 s |
| alarme_grave | 35.45 | 12.0 s | efeito | -6.5 | alarme grave com a luz vermelha (35,4-45,7 s) |
| valvula_range_ar | 43.70 | 3.0 s | efeito | -9.5 | válvula rangendo ao girar (43,75 s) e ar saindo de uma vez (45,0 s) |
| porta_abre_alivio | 46.00 | 2.2 s | efeito | -8.1 | porta destrava (46,0 s) e abre com alívio de pressão (46,4-47,4 s) |
| passos_correndo | 46.50 | 0.9 s | efeito | -8.4 | Rival corre até o lado da porta (46,5-47,4 s) |
| passos_correndo | 48.50 | 3.0 s | efeito | -8.4 | Rival entra correndo até a mesa (48,5-51,5 s) |
| sensor_apita | 50.62 | 0.8 s | efeito | -8.8 | sensor do chão apita no pisão (50,62 s) |
| porta_aco_trava | 52.85 | 2.2 s | efeito | -7.1 | porta bate atrás do Rival (52,45-52,95 s) e trava |
| relogio_apita_acelera | 54.62 | 0.5 s | efeito | -6.5 | apito do relógio voltando a 04:00 em "relógio" (54,65 s) |
| risada_rafael | 56.86 | 0.5 s | risada | -6.6 | risada final curta do Rafael, depois da última palavra (56,84 s) |

- Trilha: -30 dB abaixo da voz, sobe a -20 entre 38 e 46 s, -4 dB sob palavra, corte seco em 57,4 s (loop).
- Números finais: voz -14,2 LUFS (ganho +8,8 dB); mix -14,0 LUFS; efeitos -24,5 LUFS; trilha -44,8 LUFS.
- Pico -1,0 dBFS com limitador com lookahead.
- Ferramenta: `tools/camara/mix_v2.py`. Dados em `stories/camara-de-ar-v2/sfx/mix.json`.

## Desvios declarados

| Desvio | Motivo |
|---|---|
| Rafael sentado escalado a 0,82 | Com o desenho do pacote em 1,70 m, o assento ficaria acima de 0,45 m. |
| Volante desenhado sobre o volante 3D (41,0–46,3 s) | A pose do pacote traz o volante na mão; a camada gira junto com o 3D. |
| Rival não pega o dinheiro | O pacote não tem essa pose. Pela regra, "pose que faltar: pedir asset". **Se quiser o gesto, mandar `rival-pegando.webp`.** |
| Saltos curtos ao sentar e levantar | Troca de pose em 0,3 s, sem quadro de transição. |
| Válvula a z 1,35 (antes 0,95) | Abre espaço para a câmera passar sem atravessar a cadeira. |
| Render completo antes da aprovação dos quadros de teste | O documento do pacote diz "sem aprovação dos quadros, sem render completo", mas o pedido do Bruno foi a prévia completa. Os quadros de teste foram enviados antes. |
| Câmera | Mira interpolada por ângulo e zoom contínuo entre beats, para evitar chicote de câmera e salto de escala. |
| Feixes de luz mais fracos dentro da câmara | Opacidade × 0,6, para não lavar o rosto no close (ver a auditoria). |

## O que eu vi na grade de 2 fps (para o pente fino)

| Tempo | O que acontece | Situação |
|---|---|---|
| 51,0–51,3 s | O Rival entra pelo vão perto da câmera: o rosto fica grande e é cortado pela borda, e depois metade do corpo some atrás da folha da porta que começa a fechar. A oclusão está certa (a folha passa entre a câmera e ele), mas o quadro fica feio. | não fechado |
| 51,5–52,0 s | O quadro fica quase todo na folha da porta, com o Rival quase fora. É um quadro fraco. | não fechado |
| 45,5–46,5 s | Rafael em close rindo, com o Rival preso na janela ao fundo. Lê bem. | ok |

Para corrigir esses dois trechos de 51 a 52 s basta re-renderizar só a parte B11
(`tools/camara/render_partes.sh` depois de apagar `partes/b10.mp4`), cerca de 10 min.
