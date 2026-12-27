#!/usr/bin/env bash
set -euo pipefail

# Only copy resources the browser uses. Start with a fresh staging directory.
mkdir _site
mkdir _site/{output,art,audio}
cp index.html _site/
mkdir _site/registry
cp registry/{index.html,registry.css,marks.js,roll.js,courts.js,layer-guests.js,register.js,view.js} _site/registry/
cp -R registry/{cards,plates,thumbs} _site/registry/
for i in {01..72}; do
  test -s "_site/registry/cards/$i.jpg"
  if (( 10#$i <= 18 )); then
    test -s "_site/registry/plates/$i.png"
  else
    test -s "_site/registry/plates/$i.webp"
  fi
  test -s "_site/registry/thumbs/$i.jpg"
done
cp art/*.png _site/art/
cp audio/score.wav _site/audio/
unzip -q output/DIFU_UHD.zip 'UHD/*.png' -d _site/
for i in {01..34}; do
  test -s "_site/art/$i.png"
  test -s "_site/UHD/$i.png"
done

# Preserve master downloads and the offline player. Use same-origin, seekable
# streams for playback so the browser never depends on a signed release URL.
project=https://github.com/mangooding/DIFU
sed -i \
  -e "s|href=\"output/|href=\"$project/releases/download/v1.0.0/|g" \
  -e "s|href=\"research/|href=\"$project/blob/main/research/|g" \
  -e "s|href=\"audio/CREDITS.md\"|href=\"$project/blob/main/audio/CREDITS.md\"|" \
  -e "s|href=\"src/\"|href=\"$project/tree/main/src\"|" \
  -e "s|href=\"art/\"|href=\"$project/tree/main/art\"|" \
  -e "s|href=\"UHD/\">4K 静帧|href=\"$project/releases/download/v1.0.0/DIFU_UHD.zip\">下载 4K 静帧包|" \
  _site/index.html

# A smaller cover is enough for first paint. Keep the PNG for the catalogue.
ffmpeg -nostdin -loglevel error -i art/04.png -frames:v 1 -q:v 2 _site/cover.jpg
sed -i 's|art/04.png|cover.jpg|g' _site/index.html

encode() {
  local name="DIFU_$1.mp4"
  local out="_site/output/$name"
  ffmpeg -nostdin -hide_banner -loglevel error -i "output/$name" \
    -map 0:v:0 -map 0:a:0 -c:v libx264 -preset veryfast -crf 20 \
    -x264-params aq-mode=3:aq-strength=0.9 \
    -maxrate "$2" -bufsize "$3" -g 48 -pix_fmt yuv420p \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
    -c:a copy -movflags +faststart "$out"
  local stream
  stream=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,nb_frames -of csv=p=0 "$out")
  test "$stream" = "$4,2016"
  du -h "$out"
}
encode HD 5000k 7500k 1920,1080
encode 4K 9000k 13500k 3840,2160
