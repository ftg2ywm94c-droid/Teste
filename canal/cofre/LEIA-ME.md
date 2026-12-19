# Cofre do banco: fontes

- `vault.py`: modela o cenário no Blender 4.2 (salão, porta redonda, pinos, fechadura com placa de vidro, trava com relógios, parede com malha de aço, sensor sísmico, canhão de névoa, interior com cofres de aluguel e dinheiro).
- `bake.py`: assa a oclusão de ambiente (AO) e exporta `vault.glb`.
- `tex.py`: gera os mapas de cor, rugosidade/metal e relevo de todos os materiais (granito, mármore, madeira, aço "engine turned" da porta, inox escovado, concreto, vergalhão enferrujado, cédulas fictícias etc.).
- `src.html` + `build.py`: cena em three.js (gera `toolkit-cofre-banco.html`).
- `sfx.py` + `mix.py`: efeitos sonoros (ElevenLabs) mixados baixos sob a narração, com ducking, master perto de -14 LUFS.
