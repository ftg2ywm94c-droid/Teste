# O que acontece se você cair num rio congelado (Raio-X Curioso)

Vídeo vertical de 55,2 s no estilo zack-d-films. O cenário é um rio congelado entre pinheiros ao entardecer. A narração é do Mark, no tom expressivo e acelerado em 1,15x.

## Cenário (Blender 4.2)
- `bl/gelo.py` modela:
  - a placa de gelo com o buraco e os 16 estilhaços;
  - o leito e as margens com neve;
  - os pinheiros nevados, as pedras, os juncos e o tronco.
- `bl/bake.py` faz o bake de oclusão ambiente e exporta `gelo.glb` com cor de vértice (neve nos pinheiros).
- `tex.py` gera as texturas PBR procedurais: gelo negro com rachaduras e bolhas, neve, casca, rocha, agulhas e junco.

## Animação (three.js r128)
- `asm.py` junta as partes em `src.html` e inclui a biblioteca de movimento `../motion/motion.part`.
- `build.py full` gera `toolkit-rio-congelado.html` na raiz.
- Movimento natural (`motion.part`):
  - a passada mistura caminhada e corrida;
  - quadril, joelho e tornozelo seguem curvas suaves;
  - a pelve balança e a coluna gira no sentido contrário;
  - o atraso dos braços e da cabeça dá inércia;
  - a respiração e o peso mudam quando ele está parado;
  - as camadas de pose se misturam com sobreposição.
- Física:
  - o gelo cede e racha, e os estilhaços afundam e boiam;
  - o corpo cai em queda livre e depois flutua com amortecimento;
  - as ondas da água são calculadas no processador e as gotas seguem balística;
  - os braços se apoiam no gelo por IK (`gik`) sem atravessá-lo;
  - ele sai rolando de bruços.
- Raio-X:
  - receptores de frio na pele e nervos;
  - pulmões com o reflexo do suspiro e a água entrando;
  - coração acelerado;
  - músculos que esfriam aos 10 min e o núcleo do corpo esfriando em 1 h.

## Som
- `sfx.py` gera os efeitos (ElevenLabs).
- `mix.py` mixa os efeitos de -22 a -30 dB abaixo da voz, com ducking. O vento fica baixo e constante, e o master fica em -14 LUFS.
- A narração está em `../amostras/narracao-rio-mark.mp3`.

## Render
`render.js` (Playwright, 3 processos) gera os 1656 quadros. Depois eles são concatenados e escalados para 1080x1920.
