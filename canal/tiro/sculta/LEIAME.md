# Projétil (objeto-herói do vídeo do tiro), feito no Sculta

- Ferramenta: Sculta 0.6.0, via `npx -y sculta-3d@0.6.0`, do npm oficial. Licença MIT. Nada instalado de forma global.
- Peça: projétil encamisado de ponta redonda, Ø 9,0 mm x 15,5 mm, com canelura a 4 mm da base e chanfro na base.
- Modo estrito: WT=ok, NM=0, B=0, genus 0, 1 componente. Lint limpo.
- Tentativas: 2. A 1ª tinha um degrau na ponta (erro meu no perfil, não do Sculta); a 2ª usa um nariz redondo contínuo.
- Arquivos: `projetil.sculta` (fonte), `projetil.glb` (para o Blender), `projetil_4vistas.png` (prévia).
- No Blender entra com o material de cobre realista (Metal PBR CC0 do ambientCG). A cor do Sculta é só prévia.
- Comando: `npx -y sculta-3d@0.6.0 eval -u mm --strict --critique --out projetil.glb --render projetil_4vistas.png --size 800 projetil.sculta`

## Frente da pistola (genérica, sem marca), pedido do Bruno em 01/01
- Arquivos: `pistola.sculta` → `pistola.glb` e `pistola_4vistas.png`.
- Peças: ferrolho (com o furo do cano vazado e serrilhas), cano (Ø 11 mm por fora, 9 mm por dentro, boca em x = 0), armação com trilho e guia da mola.
- 4 peças, todas fechadas no modo estrito (WT=ok, NM=0, B=0) e nenhuma dentro da outra (cano no furo do ferrolho, guia no furo da armação). Saiu em 3 rodadas: erro de sintaxe (`for`), depois a sobreposição cano × ferrolho, corrigida com o furo vazado.
- Os materiais finais (aço oxidado, polímero, aço do cano) são feitos no Blender; as cores do Sculta são só prévia.
