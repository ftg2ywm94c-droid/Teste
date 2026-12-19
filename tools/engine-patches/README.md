# Patches da animation-engine usados pelo E se?

A engine fica fora do repositório (`/home/user/nocodehack/animation-engine`). Sessão nova: clonar a engine e aplicar
os patches daqui antes de renderizar qualquer história que dependa deles.

    cd /home/user/nocodehack/animation-engine && git apply /home/user/Teste/tools/engine-patches/vidro-translucido.patch

## vidro-translucido.patch
Vidro de verdade nas janelas dos veículos (regra "personagem em veículo", 19/12/2026). Opcional e sem efeito em
cenas antigas: só liga quando a cena define `scene.glass = <id do material>`.
- 2a passada do modelo com mistura alfa (sem escrever profundidade): o motorista aparece através do vidro.
- alfa = 0,07 + 0,55·(1−n·v)^4 (quase transparente de frente, reflexo forte rasante); cor vem do `paint()` da cena.
- o vidro não projeta sombra (passada de profundidade ignora o material) e fica fora das máscaras de checagem.
