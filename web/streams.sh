#!/usr/bin/env bash
# Build a self-contained pair of seekable streams from a release.
set -euo pipefail
case "$1" in
  v1.0.0) edition=DIFU; frames=2016 ;;
  v2.0.0) edition=DIFU_Incarnate; frames=2592 ;;
  v3.0.0) edition=DIFU_Extended; frames=4176 ;;
  *) echo "Unknown release $1" >&2; exit 1 ;;
esac
mkdir -p streamed
for quality in HD 4K; do
  test -s "output/${edition}_${quality}.mp4"
done
(cd output && sha256sum --check --ignore-missing "../web/$1.sha256")
encode() {
  local name="${edition}_$1.mp4"
  local out="streamed/$name"
  ffmpeg -nostdin -hide_banner -loglevel error -i "output/$name" \
    -map 0:v:0 -map 0:a:0 -c:v libx264 -preset veryfast -crf 20 \
    -x264-params aq-mode=3:aq-strength=0.9 \
    -maxrate "$2" -bufsize "$3" -g 48 -pix_fmt yuv420p \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
    -c:a copy -movflags +faststart "$out"
  local stream
  stream=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,nb_frames -of csv=p=0 "$out")
  test "$stream" = "$4,$frames"
  test "$(ffprobe -v error -select_streams a:0 -show_entries stream=codec_name -of csv=p=0 "$out")" = aac
  du -h "$out"
}
encode HD 5000k 7500k 1920,1080
encode 4K 9000k 13500k 3840,2160
