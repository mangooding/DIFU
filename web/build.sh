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
cp art/{incarnate,extended}.jpg _site/art/
cp audio/score.wav _site/audio/
# Keep all 34 frames at native 3840x2160. Serve WebP viewing copies on Pages
# to leave room for six streams. The gallery bundle still has the source PNGs.
unzip -q output/DIFU_UHD.zip 'UHD/*.png' -d output/
mkdir _site/UHD
ffmpeg -nostdin -hide_banner -loglevel error -start_number 1 -i output/UHD/%02d.png \
  -frames:v 34 -c:v libwebp -quality 94 -compression_level 3 -f image2 _site/UHD/%02d.webp
for i in {01..34}; do
  test -s "_site/art/$i.png"
  test -s "_site/UHD/$i.webp"
done

# Preserve master downloads and the offline player. Use same-origin, seekable
# streams for playback so the browser never depends on a signed release URL.
project=https://github.com/mangooding/DIFU
sed -i \
  -e 's|UHD/01\.png|UHD/01.webp|g' \
  -e 's|"UHD/"+id+"\.png"|"UHD/"+id+".webp"|g' \
  -e "s|const extendedBase=\"output/\"|const extendedBase=\"$project/releases/download/v3.0.0/\"|" \
  -e "s|const releaseBase=\"output/\"|const releaseBase=\"$project/releases/download/v2.0.0/\"|" \
  -e "s|const originalBase=\"output/\"|const originalBase=\"$project/releases/download/v1.0.0/\"|" \
  -e "s|href=\"research/|href=\"$project/blob/main/research/|g" \
  -e "s|href=\"audio/CREDITS.md\"|href=\"$project/blob/main/audio/CREDITS.md\"|" \
  -e "s|href=\"src/\"|href=\"$project/tree/main/src\"|" \
  -e "s|href=\"art/\"|href=\"$project/tree/main/art\"|" \
  -e "s|href=\"UHD/\">原版 4K 静帧|href=\"$project/releases/download/v1.0.0/DIFU_UHD.zip\">原版 4K 静帧包|" \
  _site/index.html
grep -Fq '"UHD/"+id+".webp"' _site/index.html
grep -Fq "$project/releases/download/v3.0.0/" _site/index.html
grep -Fq "$project/releases/download/v2.0.0/" _site/index.html
grep -Fq "const originalBase=\"$project/releases/download/v1.0.0/\"" _site/index.html

# A smaller cover is enough for first paint. Keep the PNG for the catalogue.
ffmpeg -nostdin -loglevel error -i art/04.png -frames:v 1 -q:v 2 _site/cover.jpg
sed -i 's|art/04.png|cover.jpg|g' _site/index.html

for edition in DIFU DIFU_Incarnate DIFU_Extended; do
  for quality in HD 4K; do
    cp "streamed/${edition}_${quality}.mp4" _site/output/
  done
done
du -sh _site
test "$(du -sb _site | cut -f1)" -lt 1000000000
