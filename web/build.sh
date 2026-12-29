#!/usr/bin/env bash
set -euo pipefail

# Start fresh. Only the web copies share the 1 GB Pages quota.
mkdir _site
mkdir _site/{output,art,audio,UHD,registry}
mkdir _site/registry/plates
cp index.html _site/
cp registry/{index.html,registry.css,marks.js,roll.js,courts.js,layer-guests.js,register.js,view.js} _site/registry/
cp -R registry/{cards,thumbs} _site/registry/
cp registry/plates/*.webp _site/registry/plates/
cp art/{incarnate,extended,bronze,world,nocturne,ink,embodied}.jpg _site/art/
unzip -q output/DIFU_UHD.zip 'UHD/*.png' -d output/

# Preserve master downloads and the offline player. Use same-origin, seekable
# streams for playback so the browser never depends on a signed release URL.
project="https://github.com/${GITHUB_REPOSITORY:-mangooding/DIFU}"
source_audio="$project/raw/${GITHUB_SHA:-main}/audio/score.wav"
sed -i 's/(r.n<=18?"\.png":"\.webp")/".webp"/g' _site/registry/register.js
sed -i 's/\.png/\.webp/g' _site/registry/view.js
sed -i \
  -e 's/\.png/\.webp/g' \
  -e "s|const embodiedBase=\"output/\"|const embodiedBase=\"$project/releases/download/v8.0.0/\"|" \
  -e "s|const inkBase=\"output/\"|const inkBase=\"$project/releases/download/v7.0.0/\"|" \
  -e "s|const nocturneBase=\"output/\"|const nocturneBase=\"$project/releases/download/v6.0.0/\"|" \
  -e "s|const worldBase=\"output/\"|const worldBase=\"$project/releases/download/v5.0.0/\"|" \
  -e "s|const bronzeBase=\"output/\"|const bronzeBase=\"$project/releases/download/v4.0.0/\"|" \
  -e "s|const extendedBase=\"output/\"|const extendedBase=\"$project/releases/download/v3.0.0/\"|" \
  -e "s|const releaseBase=\"output/\"|const releaseBase=\"$project/releases/download/v2.0.0/\"|" \
  -e "s|const originalBase=\"output/\"|const originalBase=\"$project/releases/download/v1.0.0/\"|" \
  -e "s|href=\"research/|href=\"$project/blob/main/research/|g" \
  -e "s|href=\"audio/CREDITS.md\"|href=\"$project/blob/main/audio/CREDITS.md\"|" \
  -e "s|href=\"src/\"|href=\"$project/tree/main/src\"|" \
  -e "s|href=\"art/\"|href=\"$project/tree/main/art\"|" \
  -e "s|href=\"UHD/\">原版 4K 静帧|href=\"$project/releases/download/v1.0.0/DIFU_UHD.zip\">原版 4K 静帧包|" \
  _site/index.html
grep -Fq '"plates/"+r.id+".webp"' _site/registry/register.js
grep -Fq '"art/"+id+".webp"' _site/index.html
grep -Fq '"UHD/"+id+".webp"' _site/index.html
grep -Fq "const embodiedBase=\"$project/releases/download/v8.0.0/\"" _site/index.html
grep -Fq "const inkBase=\"$project/releases/download/v7.0.0/\"" _site/index.html
grep -Fq "const nocturneBase=\"$project/releases/download/v6.0.0/\"" _site/index.html
grep -Fq "$project/releases/download/v5.0.0/" _site/index.html
grep -Fq "$project/releases/download/v4.0.0/" _site/index.html
grep -Fq "$project/releases/download/v3.0.0/" _site/index.html
grep -Fq "$project/releases/download/v2.0.0/" _site/index.html
grep -Fq "const originalBase=\"$project/releases/download/v1.0.0/\"" _site/index.html

for edition in DIFU DIFU_Incarnate DIFU_Extended DIFU_Bronze DIFU_World DIFU_Nocturne DIFU_Ink DIFU_Embodied; do
  for quality in HD 4K; do
    cp "streamed/${edition}_${quality}.mp4" _site/output/
  done
done

# Keep the card downloads, original still dimensions and the lossless ZIP.
# Measure before each decision, leaving headroom for Pages archive overhead.
webp() {
  ffmpeg -nostdin -hide_banner -loglevel error -y -start_number 1 -i "$1/%02d.png" \
    -frames:v "$3" -c:v libwebp -quality "$4" -compression_level 3 -f image2 "_site/$2/%02d.webp"
}
budget=988000000
score=$(stat -c %s audio/score.wav)
webp registry/plates registry/plates 18 93
for q in 92 83 70; do
  webp art art 34 "$q"
  webp output/UHD UHD 34 "$q"
  used=$(du -sb _site | cut -f1)
  echo "Gallery quality $q, page bytes before soundtrack $used"
  if (( used + score <= budget )); then
    cp audio/score.wav _site/audio/
    break
  elif (( q <= 83 && used <= budget )); then
    # Avoid lowering visual quality further just for a second copy of the WAV.
    sed -i "s|href=\"audio/score.wav\"|href=\"$source_audio\"|" _site/index.html
    break
  fi
done
for i in {01..72}; do
  test -s "_site/registry/cards/$i.jpg"
  test -s "_site/registry/plates/$i.webp"
  test -s "_site/registry/thumbs/$i.jpg"
done
for i in {01..34}; do
  test -s "_site/art/$i.webp"
  test -s "_site/UHD/$i.webp"
done
test -s _site/audio/score.wav || grep -Fq "$source_audio" _site/index.html
du -sh _site
test "$(du -sb _site | cut -f1)" -le "$budget"
