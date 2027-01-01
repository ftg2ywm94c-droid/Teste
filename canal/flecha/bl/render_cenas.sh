#!/bin/bash
# Flecha — render por cena, retomável (regra do Bruno, 23/12/2026). RES e SPP por variável (rascunho 540x960; final 720x1280, 11 amostras, ampliado para 1080x1920).
# Cada cena numa pasta própria; se cair, rode de novo: cenas com OK são puladas e, dentro da cena, quadros prontos também.
# Cortes secos: 1,55 s (alvo → ombro) e 25,60 s (dentro → rosto). Fusão W2→W3 3,00–3,60 s.
# Uso: render_cenas.sh <pasta_saida> [cenas...]  |  <pasta> --status
# Variáveis: B (blender), RES, SPP, THREADS.
set -u
OUT=$1; shift
HERE=$(cd "$(dirname "$0")" && pwd)
export CACHE_DIR=${CACHE_DIR:-/tmp/claude-0/-home-user-Teste/75ff0b99-2c2f-5544-a27b-445f0a9300f0/scratchpad/fl}
B=${B:-/tmp/claude-0/-home-user-Teste/75ff0b99-2c2f-5544-a27b-445f0a9300f0/scratchpad/blender/blender-5.2.6-linux-x64/blender}
# cena  script  quadro_inicial  quadro_final(exclusivo)
CENAS=("W1 anim_W1.py 0 47" "W2A anim_W2.py 47 108" "W3a anim_W3.py 90 405" "W3b anim_W3.py 405 768" "W2B anim_W2.py 768 1020")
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
