# Efeitos sonoros gerados por IA

| Arquivo | Origem | Pedido (prompt) | Data |
|---|---|---|---|
| latido_ia_1.mp3 | ElevenLabs, gerador de efeitos sonoros (plano Starter do usuário, uso comercial permitido pelo plano) | "A medium-sized mixed-breed dog barking urgently and repeatedly outdoors on a quiet street at night, close, clean recording, no music, no other sounds" (4 s, prompt_influence 0,6) | 26/11/2026 |

Conferido por análise: 8 latidos de 0,11–0,16 s, fundamental 500–850 Hz, silêncio limpo entre eles (piso −69 dB). Usado no vídeo 19 (o Thor).
| batidas_porta.mp3 | ElevenLabs, efeitos sonoros | "Three slow heavy knocks on a wooden front door, heard from inside the house, close, dry, no other sounds" (3 s) | 26/11/2026 |
| macaneta.mp3 | ElevenLabs, efeitos sonoros | "A metal door handle slowly being turned and rattling against a locked door, close, quiet room, no other sounds" (2,5 s) | 26/11/2026 |
| celular_vibra.mp3 | ElevenLabs, efeitos sonoros | "A smartphone vibrating twice on a wooden nightstand, close, no ringtone, no other sounds" (2 s) | 26/11/2026 |
| despertador.mp3 | ElevenLabs, efeitos sonoros | "Digital alarm clock beeping repeatedly, close, in a quiet bedroom, no other sounds" (3 s) | 26/11/2026 |

Vídeo 20: das 7 batidas geradas, uma foi recortada e repetida 3 vezes (o roteiro diz "três vezes").
| passos_calcada.mp3 | ElevenLabs, efeitos sonoros | "Slow footsteps of one person in sneakers walking on a concrete sidewalk at night, steady pace, close, quiet empty street, no music, no other sounds" (5 s, prompt_influence 0,6) | 25/11/2026 |
| chaveiro.mp3 | ElevenLabs, efeitos sonoros | "A small ring of metal house keys gently jingling as it sways hanging from a finger, close, quiet night, no other sounds" (2,5 s, prompt_influence 0,6) | 25/11/2026 |

Piloto: conferido por análise. Passos: 7 ataques, ~0,78 s entre eles, piso −71 dB. Chaveiro: 5 ataques, centroide 11,4 kHz (metálico), piso −69 dB.
| praca_tarde.mp3 | ElevenLabs, efeitos sonoros | "Afternoon city park ambience: songbirds chirping in trees, light breeze in leaves, very distant traffic, no voices, no music, calm" (10 s, prompt_influence 0,6) | 25/11/2026 |
| passos_grama.mp3 | ElevenLabs, efeitos sonoros | "Footsteps of one person walking slowly on short grass in a park, close, soft rustle, no other sounds" (4 s, prompt_influence 0,6) | 25/11/2026 |
| fechadura_troca.mp3 | ElevenLabs, efeitos sonoros | "A locksmith replacing a front door lock: screwdriver turning screws, metal lock cylinder clicking into place, a key tested in the new lock, close, no voices, no music" (5 s, prompt_influence 0,6) | 25/11/2026 |

Vídeo 21: conferido por análise. Praça: o grave (<200 Hz, tráfego/vento) fica 11–28 dB acima da faixa dos pássaros (2–8 kHz), então entra com corte abaixo de 300 Hz. Passos na grama: 6 ataques, centroide 8,4 kHz, piso −64 dB. Fechadura: 12 ataques metálicos, centroide 6,9 kHz, piso −70 dB.
| porta_bate_forte.mp3 | ElevenLabs, efeitos sonoros | "A heavy wooden front door slammed shut hard from inside, loud bang, short reverb in a hallway, no other sounds" (2 s, prompt_influence 0,6). Analisado: pico a 0,08 s, vem acima de 0 dBFS (normalizar antes de usar) | 27/11/2026 |
| murro_porta.mp3 | ElevenLabs, efeitos sonoros | "One violent fist pound on a heavy wooden front door from outside, heard from inside right against the door, deep thud, door rattling in its frame, no other sounds" (1,5 s). Ataque no início, pico −4,6 dBFS | 27/11/2026 |
| rangido_assoalho.mp3 | ElevenLabs, efeitos sonoros | "A single slow creak of old wooden floorboards upstairs in a silent house at night, someone stepping, distant, no other sounds" (2,5 s). Baixo (pico −24,5 dBFS), pico a 0,94 s | 27/11/2026 |

Vídeo 22 (O Exército Fantasma): ElevenLabs, efeitos sonoros (prompt_influence 0,6), 29/11/2026. Pedidos em `gerar_22.py`:
| campo_manha.mp3 | campo de manhã: pássaros, brisa, vacas longe (10 s) |
| ar_enchendo.mp3 | compressor enchendo um inflável de borracha: motor, ar sibilando, borracha esticando (5 s) |
| borracha_range.mp3 | objeto de borracha grande rangendo ao ser levantado (3 s) |
| caminhao_motor.mp3 | motor de caminhão militar antigo em marcha lenta, de noite (8 s) |
| tanques_alto_falante.mp3 | som gravado de motores e esteiras de tanque tocando num alto-falante (6 s) |
| radio_morse.mp3 | rádio de campanha: estática, sintonia, bipes de morse (5 s) |
| rio_noite.mp3 | rio largo correndo de noite, água na margem, grilos (10 s) |
| ponte_passos.mp3 | soldados andando em fila numa ponte de barcos de madeira, de noite (6 s) |
| medalha_brilho.mp3 | um brilho de sino curto (2 s) |

Vídeo 23 (os bastões de contagem): ElevenLabs, efeitos sonoros (prompt_influence 0,6), 29/11/2026. Pedidos em `gerar_23.py`:
| moinho_manha.mp3 | moinho d'água de manhã: roda girando, riacho, pássaros (10 s) |
| moedas_mao.mp3 | moedas caindo uma a uma na palma da mão (4 s) |
| faca_entalhe.mp3 | faca fazendo cortes num graveto seco (3 s) |
| madeira_racha.mp3 | faca rachando o graveto ao comprido (3 s) |
| vento_outono.mp3 | vento de outono, folhas secas na estrada (5 s) |
| salao_eco.mp3 | salão de pedra medieval: eco, pena riscando pergaminho (10 s) |
| madeira_encaixe.mp3 | duas metades de madeira encaixando, estalo seco (2 s) |
| anos_passando.mp3 | "passagem do tempo": sopro com relógio acelerando (4 s) |
| carroca_rampa.mp3 | carroça de madeira cheia descendo uma rampa de pedra (5 s) |
| fornalha_pa.mp3 | pá raspando o chão e jogando gravetos numa fornalha (4 s) |
| fogo_duto.mp3 | fogo correndo por um duto de tijolo (4 s) |
| incendio_grande.mp3 | prédio grande pegando fogo à noite visto do rio, multidão ao longe (10 s) |
| brasa_agua.mp3 | brasa boiando na água, chiado (4 s) |

Vídeo 24 (The Milkman's Watch): ElevenLabs, efeitos sonoros (prompt_influence 0,6), 01/12/2026. Pedidos em `gerar_24.py`:
| estacao_1853.mp3 | estação de madeira de 1850, manhã de verão, locomotiva parada chiando (10 s) |
| relogio_bolso.mp3 | tique-taque de relógio de bolso, de perto (6 s) |
| corrente_relogio.mp3 | corrente do relógio passando de uma mão para outra (2 s) |
| locomotiva_partida.mp3 | locomotiva a lenha partindo: vapor dos cilindros, baforadas acelerando (8 s) |
| trem_correndo.mp3 | trem a vapor correndo no trilho único: baforadas, rodas nas emendas (10 s) |
| apito_vapor.mp3 | apito longo de locomotiva do séc. XIX (4 s) |
| apito_alarme.mp3 | dois apitos curtos de alarme e freio de ferro (4 s) |
| freio_choque.mp3 | rodas travando e o choque abafado das duas locomotivas, corta para o silêncio (4 s) |
| camera_antiga.mp3 | câmera de fole de 1850: clique e o "puf" do flash (3 s) |
| tempo_passando.mp3 | passagem do tempo com relógio acelerando (4 s) |
| estacao_1883.mp3 | plataforma movimentada de 1880 no outono, ao meio-dia (10 s) |
| sino_estacao.mp3 | sino de latão da estação batendo meio-dia (5 s) |
| relogio_ajuste.mp3 | girando os ponteiros de um relógio grande à mão, catraca (3 s) |
| trem_passa.mp3 | trem a vapor passando rápido perto, e sumindo (6 s) |

Vídeo 25 (O alarme dos 5 mísseis): ElevenLabs, efeitos sonoros (prompt_influence 0,6), 02/12/2026. Pedidos em `gerar_25.py`: bunker_ambiente, sirene_alarme, alerta_bipe, contador_clique, telefone_fone, telefone_desliga, radar_varredura, coracao, espaco_ambiente, brilho_sol, pasta_fecha, papel_folhear.

Vídeo 26 (O 13º andar): ElevenLabs, efeitos sonoros (prompt_influence 0,6), 02/12/2026. Pedidos em `gerar_26.py`: cabine_ambiente, elevador_motor, elevador_para, elevador_ding, porta_abre, porta_fecha, porta_trava, botao_clique, interruptor, fita_volta, corredor_ambiente, lampada_pisca, interfone_chiado (coracao reaproveitado do 25).

Vídeo 27 (Vire à direita): ElevenLabs, efeitos sonoros (prompt_influence 0,6), 02/12/2026. Pedidos em `gerar_27.py`: carro_interior, carro_externo, noite_mato, gps_aviso, recalculando, freada, cascalho, motor_marcha_lenta, radio_chiado, sinal_perdido, farol_acende, outdoor_zumbido.

Vídeo 28 (A piscina embaixo do reator): ElevenLabs, efeitos sonoros (prompt_influence 0,6), 04/12/2026. Pedidos em `gerar_28.py`: reator_noite, porao_alagado, passos_agua, valvula_gira, agua_escoando, geiger, lanterna_clique, porta_metal.

Vídeo 29 (Seu motorista chegou): ElevenLabs, efeitos sonoros (prompt_influence 0,6), 05/12/2026. Pedidos em `gerar_29.py`: festa_abafada, teclado_celular, mensagem_enviada, trava_carro, destrava_carro, nota_suspense, acelera_motor, pop_cartao, posto_ambiente, carro_passa, respira, notificacao, tique (reaproveitados: carro_interior, carro_externo, motor_marcha_lenta, celular_vibra, farol_acende, freada, porta_abre, passos_calcada).

Vídeo 34 (O pedreiro que molhava a parede pronta): ElevenLabs, efeitos sonoros (prompt_influence 0,6), 12/12/2026. Pedidos em `gerar_34.py`: balde_parede, risada_encarregado, risada_dois, mangueira, obra_ambiente, cigarras, estalo_fino, racha_parede, rolo_tinta, giz_risco, forno_ding, balde_chao.

Calibração C1 (NÃO POSTAR; espinho no volante): ElevenLabs, efeitos sonoros (prompt_influence 0,6), 17/12/2026. Pedidos em `gerar_C1.py`: multidao_risada, reuniao_risada, multidao_comemora, catraca_parafuso, espinho_tira, caixa_bancada, oficina_ambiente, escritorio_ambiente, cidade_ambiente, placar_vira, seta_pisca, moto_passa, oculos_desliza, espinho_brilho, notas_mesa, bengala_passos.
