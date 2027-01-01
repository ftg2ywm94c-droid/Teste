BLOCO ÚNICO — PERSONAGEM FIXO RAIO-X CURIOSO (colar no Claude com as 2 imagens anexas: folha do personagem + camiseta frente/costas)

OBJETIVO
Criar uma única vez o personagem fixo do canal Raio-X Curioso no Blender 5.2.6 LTS com MPFB 2 (MakeHuman, CC0), salvar como personagem-raio-x.blend na biblioteca commitada do canal e reutilizar em todos os vídeos. Nunca refazer do zero depois de aprovado. Movimento com Mixamo (animações royalty-free para vídeo/comercial, sem redistribuir arquivos crus).

PERSONAGEM
Homem adulto, cerca de 1,70m, cabelo curto escuro, barba curta, pele com textura e subsurface scattering, olhos com brilho e umidade, dentes discretos, mãos detalhadas com dedos articulados (close de contato é regra do canal). Expressões por shape keys: neutro, dor, medo, surpresa, esforço. Nada de rosto de plástico nem boneco genérico sem textura.

CAMISETA PADRÃO (marca do canal dentro da cena)
Camiseta branca, frente com o texto exato "Raio X" em letras pretas grandes e "Curioso" menor logo abaixo, costas com "Raio X Curioso" pequeno no alto, conforme imagem anexa. Estampa é tinta no tecido: textura aplicada no UV acompanhando dobra, sombra e textura da malha, nunca adesivo brilhante, nunca placa flutuando, nunca texto espelhado ou deformado a ponto de não ler. Quando a cena pedir outra roupa (armadura, mergulho), o nome vai no peito do mesmo jeito.

FÍSICA DA CAMISETA (obrigatório, não opcional)
A camiseta não pode ser rígida colada no corpo. Usar cloth simulation do Blender ou deformação equivalente com estes comportamentos:
- Tecido com peso e caimento: barra balança ao andar, dobra na cintura ao sentar e ao levantar os braços.
- Pregas nas axilas e nos ombros ao mover os braços; manga acompanha o braço sem atravessar a pele.
- Colisão com corpo, braços, calça e objetos que ele segurar: nada atravessa nada, em nenhum quadro.
- Vento e movimento rápido (queda, corrida, água) deformam a camiseta de forma coerente; embaixo d'água o tecido flutua devagar, não fica duro.
- Cache da simulação salvo por cena para render em blocos de 5s não recalcular nem quebrar continuidade entre blocos.
- Se cloth completo ficar pesado sem GPU: cloth só na barra e nas mangas com o resto skinned, ou shape keys de dobra por pose. Dizer qual caminho usou e o custo medido. Rígido e feio não é aceitável como resultado final.

RESTO DA ROUPA
Calça jeans azul com textura de denim, costura e bolsos; tênis branco com sola e cadarço. Mesma regra: dobra ao andar, sem atravessar perna nem pé.

RIG E MOVIMENTO
Rig completo compatível com Mixamo: andar, correr, cair, sentar, levantar, pegar objeto, segurar com as duas mãos, reagir com dor. Pés plantados com sombra de contato, sem deslize, sem flutuar. Mão toca o objeto de verdade, dedos fecham ao redor, objeto apoia na superfície.

TEXTURA E BIBLIOTECA
Buscar nesta ordem, registrando fonte e licença de cada asset: 1) biblioteca já commitada do canal; 2) MPFB 2 e seus packs CC0; 3) Poly Haven e ambientCG (textura/HDRI CC0); 4) Sketchfab filtrando CC0/CC-BY e baixável; 5) modelar só o que faltar. Nunca asset de site aleatório "3D grátis" sem licença clara. Textura PBR completa (cor, roughness, normal) em pele, tecido, jeans e tênis.

ENTREGA E TRAVAS
1) Quadros de teste antes de qualquer vídeo: frente, lado, costas, close do rosto, close da mão segurando objeto, camiseta em movimento (andando, braços levantados, sentado) mostrando dobra e barra.
2) Rodar tools/check_contact.py e entregar o resultado; nada atravessa nada.
3) Relatório curto: o que veio de biblioteca, o que foi modelado, licença de cada asset, caminho da física da camiseta e custo de render medido.
4) Nenhum render de vídeo antes do ok do Bruno nos quadros de teste.
5) Depois de aprovado, commitar personagem-raio-x.blend + texturas na biblioteca nomeada do canal. Vídeo novo reutiliza; só muda pose, roupa de cena e objeto-herói.
