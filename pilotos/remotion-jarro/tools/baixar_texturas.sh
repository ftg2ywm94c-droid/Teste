#!/usr/bin/env bash
# Baixa as texturas PBR e o HDRI CC0 do Poly Haven usados no piloto (public/tex fica fora do git).
set -e
cd "$(dirname "$0")/.."; mkdir -p public/tex
UA="piloto-render/1.0"
for a in large_sandstone_blocks:2k large_sandstone_blocks_01:2k marble_01:1k clay_plaster:2k fabric_pattern_05:1k castle_wall_slates:1k dirt:1k grass_path_2:1k; do
  n=${a%%:*}; r=${a##*:}; j=$(curl -s -A "$UA" "https://api.polyhaven.com/files/$n")
  for kv in Diffuse:diff nor_gl:nor Rough:rough; do k=${kv%%:*}; s=${kv##*:}
    u=$(echo "$j" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['$k']['$r']['jpg']['url'])" 2>/dev/null || true)
    [ -n "$u" ] && curl -s -A "$UA" -o "public/tex/${n}_$s.jpg" "$u"; done; done
u=$(curl -s -A "$UA" https://api.polyhaven.com/files/kloofendal_43d_clear_puresky | python3 -c "import json,sys;print(json.load(sys.stdin)['hdri']['1k']['hdr']['url'])")
curl -s -A "$UA" -o public/tex/sky_1k.hdr "$u"
