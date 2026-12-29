#!/bin/bash
# Cachalote — render final por cena, retomável (regra do Bruno, 23/12/2026). 720x1280, 11 amostras + denoise (ampliado depois para 1080x1920).
# Cada cena numa pasta própria; se cair, rode de novo: cenas com OK são puladas e, dentro da cena, quadros prontos também.
# As cenas vizinhas de mundos diferentes se sobrepõem (fusões sem corte): A×L 2,15–2,75 s · L×G 4,30–4,90 s · G×C 25,00–25,60 s.
# Uso: render_cenas.sh <pasta_saida> [cenas...]  |  <pasta> --status
# Variáveis: B (blender), RES, SPP, THREADS.
set -u
OUT=$1; shift
HERE=$(cd "$(dirname "$0")" && pwd)
B=${B:-/tmp/claude-0/-home-user-Teste/75ff0b99-2c2f-5544-a27b-445f0a9300f0/scratchpad/blender/blender-5.2.6-linux-x64/blender}
# cena  script  quadro_inicial  quadro_final(exclusivo)
CENAS=("A anim_mar.py 0 83" "L anim_lingua.py 64 148" "G1 anim_garganta.py 129 235" "G2 anim_garganta.py 235 553" "G3 anim_garganta.py 553 769" "C1 anim_camara.py 750 895" "C2 anim_camara.py 895 1089")
status() {
  for c in "${CENAS[@]}"; do set -- $c
    n=$(ls "$OUT/cena_$1"/f_*[0-9].png 2>/dev/null | wc -l); tot=$(( $4 - $3 ))
    if [ -f "$OUT/cena_$1/OK" ]; then echo "cena $1 (quadros $3–$(( $4 - 1 ))): PRONTA ($n/$tot)"; else echo "cena $1 (quadros $3–$(( $4 - 1 ))): FALTA ($n/$tot)"; fi
  done
}
if [ "${1:-}" = "--status" ]; then status; exit 0; fi
SEL=("$@")
for c in "${CENAS[@]}"; do set -- $c
  id=$1; sc=$2; f0=$3; f1=$4
  if [ ${#SEL[@]} -gt 0 ] && [[ ! " ${SEL[*]} " =~ " $id " ]]; then continue; fi
  D="$OUT/cena_$id"; mkdir -p "$D"
  [ -f "$D/OK" ] && { echo "cena $id já pronta"; continue; }
  echo "== cena $id ($f0–$((f1-1))) $(date +%H:%M)"
  nice -n 10 "$B" -b --python-exit-code 1 -P "$HERE/$sc" -- "$D" "$f0" "$f1" 1 >> "$D/render.log" 2>&1
  n=$(ls "$D"/f_*[0-9].png 2>/dev/null | wc -l)
  if [ "$n" -eq $((f1 - f0)) ]; then touch "$D/OK"; echo "cena $id PRONTA $(date +%H:%M)"; else echo "cena $id incompleta ($n/$((f1-f0))) — rode de novo"; exit 1; fi
done
status
