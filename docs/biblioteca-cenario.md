# Biblioteca de cenário modular (Three.js + PBR CC0)

Código: `pilotos/remotion-jarro/src/biblioteca/modulos.ts` (módulos) e `src/biblioteca/Folha.tsx` (folha com todos os módulos,
composição `BibliotecaFolha`). Texturas: `public/biblioteca/tex/<material>/` (1K, baixadas por `tools/biblioteca/baixar_texturas.py`).

Regras da biblioteca (pedido do Bruno, 27/12/2026): cenário construído por nós em Three.js, sem imagem gerada; cada módulo nomeado,
em metros reais, com textura PBR CC0 (Poly Haven / ambientCG, fonte e licença abaixo) e sombra de contato. Cena nova = recombinar
módulos + 1 objeto-herói novo. Cenário vivo: portas, rodas, árvores, LEDs, telas e vapor têm animação própria (`userData`).

Convenções: y para cima, metros; base de cada módulo no chão (y = 0) salvo indicação; UV em metros (projeção de caixa no mundo),
então a textura não estica quando o módulo muda de tamanho. Materiais em `MATERIAIS` (tamanho do ladrilho, metal, rugosidade).

## Módulos

| módulo | chamada | medidas | materiais | animação |
|---|---|---|---|---|
| parede | parede(w=4, h=3,2, {mat, e, vaos, rebites, painel, led}) | 4,0 x 3,2 x 0,2 m (padrão) | aco_placas / concreto_pintado | faixa de LED (userData.led) |
| piso | piso(w, d, {mat}) | w x d, laje 0,05 m | grade_piso / chapa_xadrez / concreto_piso | — |
| porta | porta({tipo:'cofre'|'comum', D=2,10, parede=0,4, lado_de_fora}) | cofre: vão Ø 2,10 m, anel Ø 2,66 m; comum 0,90 x 2,10 m | aco_escovado, aco_placas, vidro | abrir(graus), travar(0–1), embacar(0–1) |
| janela | janela(w=1,2, h=1,0, {y0, opac}) | w x h, peitoril a y0 | aco_escovado, vidro | — |
| mesa | mesa(w=1,4, d=0,7, {h=0,75}) | tampo a 0,75 m | madeira, aco_escovado | — |
| cadeira | cadeira({assento=0,45}) | 0,62 x 0,62 x 1,05 m, assento 0,45 m | tela preta, cromo | tremer(t, k) |
| cano | cano(pontos, r=0,06) | raio r, por pontos | aco_escovado / metal_pintado | — |
| painel | painel(w=0,8, h=1,9, d=0,35) | 0,8 x 1,9 x 0,35 m | metal_pintado | tela(fn) em canvas, leds(t, modo) |
| valvula | valvula(r=0,2) | volante Ø 0,40 m, sai 0,38 m da parede | metal_pintado vermelho, aco_escovado | girar(voltas), vapor(k, t) |
| veiculo | veiculo({cor}) | 4,0 x 1,75 x 1,45 m, roda r 0,31 | pintura PBR, vidro | rodar(dist) sem patinar |
| arvore | arvore(h=5, {semente}) | altura h | casca_arvore, folhagem | vento(t, k) |
| poste | poste(h=6) | 6 m, braço 1,2 m | aco_escovado | luz pontual opcional |
| trilho | trilho(L=20) | bitola 1,60 m, comprimento L | brita, madeira, aco_escovado | — |
| plataforma | plataforma(w=10, d=3, {h}) | w x d, altura h (padrão 1,0) | concreto_piso, faixa_alerta | — |
| relogio_o2 (herói) | relogioO2() | 0,60 x 0,28 m | aco_escovado + tela canvas | mostrar(seg, ok|alerta|parado) |
| dinheiro (herói) | dinheiro(n) | maço 0,156 x 0,07 m | nota genérica azul '100' (desenhada, sem marca real) | — |
| giroflex | giroflex() | Ø 0,16 m | plástico emissivo | ligar(t, k) com spot girando |
| ventilador | ventilador(r=0,28) | Ø 0,56 m | aco_escovado | girar(t) |

## Texturas (todas CC0 1.0)

| material | fonte | id | mapas | link |
|---|---|---|---|---|
| concreto_piso | Poly Haven | concrete_floor | ao, cor, normal, rug | https://polyhaven.com/a/concrete_floor |
| madeira | Poly Haven | fine_grained_wood | ao, cor, normal, rug | https://polyhaven.com/a/fine_grained_wood |
| casca_arvore | Poly Haven | bark_brown_02 | ao, cor, normal, rug | https://polyhaven.com/a/bark_brown_02 |
| brita | Poly Haven | gravel | ao, cor, normal, rug | https://polyhaven.com/a/gravel |
| asfalto | Poly Haven | asphalt_02 | ao, cor, normal, rug | https://polyhaven.com/a/asphalt_02 |
| ferro_enferrujado | Poly Haven | rusty_metal_02 | ao, cor, normal, rug | https://polyhaven.com/a/rusty_metal_02 |
| chapa_azul | Poly Haven | blue_metal_plate | ao, cor, normal, rug | https://polyhaven.com/a/blue_metal_plate |
| aco_escovado | ambientCG | Metal009 | cor, metal, normal, rug | https://ambientcg.com/view?id=Metal009 |
| chapa_xadrez | ambientCG | DiamondPlate008C | ao, cor, metal, normal, rug | https://ambientcg.com/view?id=DiamondPlate008C |
| folhagem | ambientCG | ScatteredLeaves008 | ao, cor, normal, rug | https://ambientcg.com/view?id=ScatteredLeaves008 |
| aco_placas | ambientCG | MetalPlates001 | cor, metal, normal, rug | https://ambientcg.com/view?id=MetalPlates001 |
| concreto_pintado | ambientCG | Concrete034 | cor, normal, rug | https://ambientcg.com/view?id=Concrete034 |
| faixa_alerta | ambientCG | PaintedMetal016 | ao, cor, metal, normal, rug | https://ambientcg.com/view?id=PaintedMetal016 |
| grade_piso | ambientCG | MetalWalkway013 | alfa, cor, metal, normal, rug | https://ambientcg.com/view?id=MetalWalkway013 |
| metal_pintado | ambientCG | PaintedMetal012 | ao, cor, metal, normal, rug | https://ambientcg.com/view?id=PaintedMetal012 |

Licença CC0 1.0: domínio público, uso comercial livre, sem atribuição obrigatória (registrada mesmo assim).

## Uso no vídeo "Ele fechou a porta e o ar acabou"

`src/camara/mundo.ts` monta câmara de testes (5,2 x 5,4 x 3,2 m), corredor (14 x 5,6 x 3,4 m) e rua só com estes módulos.
Objetos-herói novos: relógio de O₂ e a válvula de alívio escondida atrás do painel.

## Módulos novos da câmara de ar v2 (27/12/2026)
Todos em `pilotos/remotion-jarro/src/biblioteca/modulos.ts`, escala real em metros, só materiais da tabela acima (PBR CC0) ou cor lisa.

| Módulo | Medidas | Material | Animação (`userData`) |
|---|---|---|---|
| manometro({r}) | mostrador Ø 0,44 m, faixas verde/amarela/vermelha | aço escovado + mostrador desenhado em canvas | `pressao(k, t)`: ponteiro; treme acima de 0,75 |
| sensorPiso({l}) | placa 0,8 x 0,8 m, 12 mm | chapa_xadrez + faixa_alerta, LED emissivo | `pisar(k)`: afunda 6 mm, LED verde → vermelho |
| saidaAr({w, h}) | grade 0,9 x 0,6 m, 6 venezianas | metal_pintado, plaqueta em canvas | `fechar(k)`: venezianas fecham, "SAÍDA FECHADA" |
| papelada(n) | folhas A4 no chão | cor lisa | `ar(k, t)`: tremem com a pressão |
| estante({semente}) | 2,4 x 0,9 x 2,6 m com caixas por semente | metal_pintado azul/laranja | — |
| empilhadeira() | 2,4 x 1,1 x 2,1 m, garfo com palete | cor lisa + aco_escovado | `rodar(dist, t)`: rodas + giroflex âmbar |
| jatoVapor({alcance}) | jato de 1,7 m | partículas aditivas | `soprar(k, t, cam)` |
| fitasVento(n, {r, L}) | fitas de 0,42 m sob o ventilador | cor lisa | `fluxo(k, t)` |
| particulasAr(n, w, h, d) | poeira no volume da sala | pontos | `mover(t, k)` |
| relogioBandeira() | relógio O₂ dupla face em braço | caixa + display canvas | `mostrar(seg, estado)` |

### Efeitos de render (`src/camara/fx.ts`, auditoria técnica)
Instanciamento (automático + folhas procedurais), PBR (mapas da tabela), reflexo planar do piso do galpão, bloom só em emissivos, cones de luz volumétrica e color grading neutro. Cada um liga/desliga por `--props '{"fx":"inst,pbr,refl,bloom,vol,grade"}'`. Valores e custo de render em `docs/auditoria-tecnica-camara.md`.
