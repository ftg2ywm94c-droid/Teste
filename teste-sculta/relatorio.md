# Teste controlado do Sculta — ponta de flecha de caça (objeto-herói duro)

Pasta isolada. Nada dos canais foi alterado: CLAUDE.md, `assets/` e os scripts da flecha foram só lidos (personagem, `campo()` e `mat_aco()`).

## Passo 1 — o que é
- Sculta 0.6.0 (pacote npm `sculta-3d`, repositório oficial github.com/wrong-nebula/sculta), licença **MIT**.
- Faz peças duras por texto: primitivas, cortes booleanos, loft, extrusão 2D. Confere cada passo (malha fechada, sem aresta não-manifold, sem borda aberta) e gera prévia em 4 vistas e GLB/STEP/STL.
- Não faz forma orgânica, não pinta textura, não anima. FBX/.blend dependem do Blender.
- Instalação: só `npx -y sculta-3d` (WebAssembly), nada global, sem MCP, sem skill, nenhum arquivo de configuração editado.
- Teste de fumaça do guia oficial: passou (`WT=ok NM=0 B=0 g=5 loops=6`, 6 planos, 5 cilindros).

## Passo 2 — a peça (`ponta.sculta`)
Modo estrito, **1 tentativa**, 105 ms:
- `WT=ok NM=0 B=0` (fechada, sem aresta quebrada, sem borda aberta), 190 vértices / 380 faces
- lâmina 28 mm (fio até a farpa) × 22,00 mm × 1,20 mm, gume afinando até 0,2 mm (chanfro ~2 mm nas duas faces)
- farpas traseiras para trás nos dois lados
- haste Ø6,00 × 15,00 mm; furo transversal Ø2,00 (o Sculta reconheceu como `bore r=1.000`)
- conjunto 43 × 22 × 6 mm. Prévia: `ponta_4vistas.png`.

## Passo 3 — GLB → Blender 5.2.6 LTS (`cena_teste.py`)
- Importou de primeira, já em metros (glTF Y-up convertido). Medida no Blender: **43,00 × 22,00 × 6,00 mm**.
- Régua milimetrada na cena (`regua_escala.png`, vista de cima ortográfica): a peça vai do 0 até 42,9 mm.
- Na palma da mão direita do personagem fixo (mesma escala 1,70 m da flecha). Apoio achado por busca: encosta no fio e na haste, a 0,2 mm da pele.
- `check_contact` ponta × mão: **PASSOU**. `check_corpo` do corpo inteiro: **PASSOU** (0 de 11 pares se atravessando). Pixels quase pretos: 0,02%.
- Aço escovado com a textura CC0 que já usamos: **Metal012 (ambientCG)**, https://ambientcg.com/view?id=Metal012, CC0 1.0 (rugosidade + normal, anisotropia 0,6).
- Luz do vídeo da flecha: HDRI **bloem_field_sunrise (Poly Haven)**, https://polyhaven.com/a/bloem_field_sunrise, CC0 1.0, com o mesmo sol da cena W2 (12°, giro de 96°, AgX Punchy).
- Quadro: `quadro_teste_1080x1920.png` (Cycles, 96 amostras + denoise).

## Passo 4 — comparação

**1. Tempo total:** 19:49 → 20:49 UTC, cerca de **60 min** da leitura do README ao quadro pronto. A conta:
- leitura e instalação: ~4 min
- modelagem no Sculta: ~3 min
- cena no Blender: ~25 min, com 6 prévias em baixa resolução
- render final: ~25 min. A máquina estava dividida com as checagens da flecha; sozinha, seria ~8 min.

**2. Tentativas:**
- Peça no Sculta: 1 (saiu certa e fechada de primeira).
- Cena no Blender: 6 prévias, todas por causa da cena e não da peça:
  - enquadramento fechado demais;
  - aço claro demais;
  - dorso da mão no lugar da palma;
  - mão esquerda entrando na calça na pose padrão do arquivo;
  - apoio em um ponto só, duas vezes.

**3. Quadro:** `quadro_teste_1080x1920.png`.

**4. Sculta × modelar direto no Blender:**
- **Tempo da peça:**
  - Sculta: ~3 min, com as medidas conferidas pela própria ferramenta.
  - Blender (bmesh + boolean em Python): eu estimo 15 a 30 min. A parte demorada é o chanfro dos gumes e o furo booleano sem gerar aresta quebrada. Lá a conferência da malha também é por minha conta.
- **Qualidade da geometria:** equivalente para macro. É malha limpa e fechada, com faces planas e cilindro de 48 lados. No Blender eu teria o mesmo resultado, com um pouco mais de controle fino: microchanfro no fio para pegar brilho, e UV.
- **Mais fácil no Sculta:**
  - medidas exatas em mm direto no texto;
  - o modo estrito recusa malha quebrada;
  - reconhece cilindros e furos e devolve as medidas;
  - a prévia em 4 vistas sai em 0,1 s.
- **Pior no Sculta:**
  - o GLB vem sem UV e sem material útil, então o material PBR precisa ser refeito no Blender (aqui foi projeção em caixa, que funciona para aço);
  - as arestas saem vivas. O fio sem microchanfro não pega a linha de brilho que uma lâmina real tem (o `bevel` do Sculta faria isso, mas não testei);
  - é mais uma ferramenta na corrente, e ela foi lançada em dezembro de 2026.
- **Igual nos dois:** todo o trabalho de cena continua no Blender (pose, apoio, luz, checagens).

**5. Veredito:** **SIM, como ferramenta opcional de objeto-herói duro**: ponta, agulha, pinça, lâmina, parafuso, peça de máquina. Não substitui nada.
- Por quê: a peça saiu exata e fechada na primeira tentativa, em minutos e com conferência automática. Isso é justamente o que dá mais retrabalho quando faço peça dura por script no Blender.
- Condições:
  1. sempre pelo `npx` da versão travada (0.6.0), só do npm ou GitHub oficial;
  2. o material e a textura continuam sendo feitos no Blender, e as checagens de contato e de corpo continuam obrigatórias depois da importação;
  3. orgânico (pele, órgão, bicho, personagem) nunca passa por ele;
  4. antes de entrar na biblioteca, testar o `bevel` para o microchanfro do fio.
- Se você preferir não ter mais uma dependência, descartar não custa nada: nenhum arquivo dos canais foi tocado.
