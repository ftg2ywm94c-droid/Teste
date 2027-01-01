#!/bin/bash
# Render por cena, retomável (regra do Bruno, 23/12/2026). Cada cena = um beat do storyboard, numa pasta própria.
# Se cair no meio: rode de novo — cenas com OK são puladas e, dentro de uma cena, quadros já prontos também.
# Uso: render_cenas.sh <pasta_saida> [cenas...]    (ex.: render_cenas.sh $S/tp/cenas 3 4)
# Variáveis: B (blender), RES, SPP, THREADS. Depois: render_cenas.sh <pasta> --status   |   --junta <pasta_unica>
set -u
OUT=$1; shift
HERE=$(cd "$(dirname "$0")" && pwd)
# cena: quadro inicial, quadro final (exclusivo) — começo de cada frase da narração
CENAS=("1 0 139" "2 139 202" "3 202 323" "4 323 430" "5 430 536" "6 536 639" "7 639 743" "8 743 936")
status() {
  for c in "${CENAS[@]}"; do set -- $c
    n=$(ls "$OUT/cena_$1"/f_*[0-9].png 2>/dev/null | wc -l); tot=$(( $3 - $2 ))
    if [ -f "$OUT/cena_$1/OK" ]; then echo "cena $1 (quadros $2–$(( $3 - 1 ))): PRONTA ($n/$tot)"; else echo "cena $1 (quadros $2–$(( $3 - 1 ))): FALTA ($n/$tot)"; fi
  done
}
if [ "${1:-}" = "--status" ]; then status; exit 0; fi
if [ "${1:-}" = "--junta" ]; then          # junta as cenas numa pasta só (links), para montar.py
  J=$2; mkdir -p "$J"
  for c in "${CENAS[@]}"; do set -- $c; [ -f "$OUT/cena_$1/OK" ] || { echo "cena $1 não está pronta"; exit 1; }
    for f in "$OUT/cena_$1"/*; do [ "$(basename "$f")" = OK ] || ln -sf "$f" "$J/"; done; done
  echo "juntado em $J"; exit 0
fi
SEL=("$@")
for c in "${CENAS[@]}"; do set -- $c
  id=$1; f0=$2; f1=$3
  if [ ${#SEL[@]} -gt 0 ] && [[ ! " ${SEL[*]} " =~ " $id " ]]; then continue; fi
  D="$OUT/cena_$id"; mkdir -p "$D"
  [ -f "$D/OK" ] && { echo "cena $id já pronta"; continue; }
  echo "== cena $id ($f0–$((f1-1))) $(date +%H:%M)"
  nice -n 10 "$B" -b --python-exit-code 1 -P "$HERE/anim.py" -- "$D" "$f0" "$f1" 1 > "$D/render.log" 2>&1
  n=$(ls "$D"/f_*[0-9].png 2>/dev/null | wc -l)
  if [ "$n" -eq $((f1 - f0)) ]; then touch "$D/OK"; echo "cena $id PRONTA $(date +%H:%M)"; else echo "cena $id incompleta ($n/$((f1-f0))) — rode de novo"; exit 1; fi
done
status
