# Projétil (objeto-herói do vídeo do tiro), feito no Sculta

- Ferramenta: Sculta 0.6.0, via `npx -y sculta-3d@0.6.0`, do npm oficial. Licença MIT. Nada instalado de forma global.
- Peça: projétil encamisado de ponta redonda, Ø 9,0 mm x 15,5 mm, com canelura a 4 mm da base e chanfro na base.
- Modo estrito: WT=ok, NM=0, B=0, genus 0, 1 componente. Lint limpo.
- Tentativas: 2. A 1ª tinha um degrau na ponta (erro meu no perfil, não do Sculta); a 2ª usa um nariz redondo contínuo.
- Arquivos: `projetil.sculta` (fonte), `projetil.glb` (para o Blender), `projetil_4vistas.png` (prévia).
- No Blender entra com o material de cobre realista (Metal PBR CC0 do ambientCG). A cor do Sculta é só prévia.
- Comando: `npx -y sculta-3d@0.6.0 eval -u mm --strict --critique --out projetil.glb --render projetil_4vistas.png --size 800 projetil.sculta`
