#!/usr/bin/env bash
# Pós-render da prévia da câmara: encode final (H.264 yuv420p 30 fps, AAC), ffprobe, grade 2 fps, quadros de contato e loudness.
set -euo pipefail
cd "$(dirname "$0")/../.."
O=out/camara
ffmpeg -y -v error -i $O/bruto.mp4 -c:v libx264 -pix_fmt yuv420p -crf 17 -preset slow -r 30 -c:a aac -b:a 192k -movflags +faststart $O/previa-camara-v2-1080x1920.mp4
ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt,nb_frames,duration -show_entries format=duration,size -of default=nw=1 $O/previa-camara-v2-1080x1920.mp4 > $O/ffprobe.txt
ffmpeg -y -v error -i $O/previa-camara-v2-1080x1920.mp4 -vf "fps=2,scale=216:-1,drawtext=text='%{pts\:hms}':x=6:y=6:fontsize=16:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=10x12" -frames:v 1 $O/grade-2fps.jpg
mkdir -p $O/quadros
for t in 0.3 4.5 11.0 12.7 16.0 20.3 21.6 24.4 28.35 31.9 35.5 37.5 40.1 41.5 44.0 45.7 48.9 49.5 50.7 52.9 54.7 57.3; do
  ffmpeg -y -v error -ss $t -i $O/previa-camara-v2-1080x1920.mp4 -frames:v 1 -vf scale=540:-1 $O/quadros/t$t.png; done
ffmpeg -v info -i $O/previa-camara-v2-1080x1920.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -A12 "Summary" > $O/loudness.txt || true
ffmpeg -y -v error -i $O/previa-camara-v2-1080x1920.mp4 -c:v libx264 -pix_fmt yuv420p -crf 23 -preset medium -c:a copy -movflags +faststart $O/previa-camara-v2-1080x1920-leve.mp4
cat $O/ffprobe.txt; cat $O/loudness.txt
