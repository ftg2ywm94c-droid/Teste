#!/bin/bash
# bash monta.sh <pasta das cenas> <saida.mp4> [crf]  — recusa montar se faltar cena ou quadro
set -e; cd "$(dirname "$0")"; n=$(ls "$1"/[01]*.mp4 | grep -vc '\.tmp\.'); [ "$n" = "${N:-13}" ] || { echo "faltam cenas: $n/${N:-13}"; exit 1; }
l=$(mktemp); for f in "$1"/[01]*.mp4; do echo "file '$(realpath "$f")'"; done > "$l"
ffmpeg -v error -y -f concat -safe 0 -i "$l" -i audio/mix_v1.wav -map 0:v -map 1:a -vf "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf "${3:-17}" -maxrate "${4:-11M}" -bufsize 22M -c:a aac -b:a 192k -movflags +faststart "$2"
q=$(ffprobe -v error -select_streams v -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "$2"); echo "$n cenas, $q quadros"; [ "$q" = 1697 ]
