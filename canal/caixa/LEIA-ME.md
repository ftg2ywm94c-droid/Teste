# O que acontece se você tentar roubar um caixa eletrônico (Raio-X Curioso)

Vídeo vertical de 43,3 s no estilo zack-d-films. O cenário é uma rua de centro à noite, com chuva, neon magenta e ciano e fachada de tijolo. Narração do Mark, no tom expressivo e acelerado em 1,15x.

## Cenário (Blender 4.2)
- `bl/atm.py`: modela a rua, a calçada, a fachada, o caixa eletrônico e o interior dele. O interior tem o cofre, os cassetes, os cartuchos de tinta, os sensores e o alarme. Também modela os postes, o neon, os prédios do fundo e a viatura.
- `bl/bake.py`: faz o bake de oclusão ambiente e exporta `atm.glb`.
- `tex.py`: gera as texturas PBR procedurais, como asfalto, piso, tijolo, granito, aço, pneu e cassete.

## Animação (three.js r128)
- `asm.py`: junta `mats.part`, `plan.part`, `scene.part`, `rig.part`, `post.part` e `seek.part` em `src.html`.
- `build.py full`: gera `toolkit-roubo-caixa.html` na raiz.
- Física:
  - A tinta é integrada com gravidade e arrasto, e colide com o chão e o corpo do ladrão. Ela deixa respingos, uma poça que cresce e fumaça roxa.
  - O painel cai como pêndulo e quica, e a porta do cofre abre com mola amortecida.
  - O pé de cabra cai e quica, e as notas planam até o chão.
  - A viatura freia e mergulha a frente.
  - O ladrão deixa pegadas roxas a cada passo e a marca da mão no poste.
  - As mãos usam IK iterativa (`gik`), então a palma fica sobre o ponto de contato sem atravessar o objeto.

## Som
- `sfx.py`: gera os efeitos (ElevenLabs).
- `mix.py`: mixa os efeitos de -22 a -28 dB abaixo da voz, com ducking. Tem chuva baixa constante e master em -14 LUFS.
- A narração está em `../amostras/narracao-caixa-mark.mp3`.

## Render
`render.js` (Playwright, 3 processos) gera os 1299 quadros. Depois eles são concatenados e escalados para 1080x1920 em `raio-x-curioso-caixa.mp4`.
