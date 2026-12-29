#!/usr/bin/env bash
# Build a self-contained pair of seekable streams from a release.
set -euo pipefail
# Web copies only, in kbit/s. All eight pairs share the Pages quota.
# Including two 320 kbit/s AAC tracks, 1062 s at 4840 + 174 s at 11140
# budgets ~885 MB, leaving room for the art, registry and posters.
hd=1050
uhd=3150
case "$1" in
  v1.0.0) edition=DIFU; frames=2016 ;;
  v2.0.0) edition=DIFU_Incarnate; frames=2592 ;;
  v3.0.0) edition=DIFU_Extended; frames=4176 ;;
  v4.0.0) edition=DIFU_Bronze; frames=4176 ;;
  v5.0.0) edition=DIFU_World; frames=4176 ;;
  v6.0.0) edition=DIFU_Nocturne; frames=4176 ;;
  v7.0.0) edition=DIFU_Ink; frames=4176 ;;
  v8.0.0) edition=DIFU_Embodied; frames=4176; hd=2600; uhd=7900 ;;
  *) echo "Unknown release $1" >&2; exit 1 ;;
esac
mkdir -p streamed
test -s "output/${edition}_HD.mp4"
test -s "output/${edition}_4K.mp4"
(cd output && sha256sum --check --ignore-missing "../web/$1.sha256")
render() {
  local name="${edition}_$1.mp4"
  local out="streamed/$name"
  ffmpeg -nostdin -hide_banner -loglevel error -y -i "output/$name" \
    -map 0:v:0 -map 0:a:0 -c:v libx264 -preset "$3" -crf 20 \
    -x264-params aq-mode=3:aq-strength=0.9 \
    -maxrate "${2}k" -bufsize "$(($2 * 3 / 2))k" -g 48 -pix_fmt yuv420p \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
    -c:a copy -movflags +faststart "$out"
  local stream
  stream=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,nb_frames -of csv=p=0 "$out")
  test "$stream" = "$4,$frames"
  test "$(ffprobe -v error -select_streams a:0 -show_entries stream=codec_name -of csv=p=0 "$out")" = aac
  du -h "$out"
}
render HD "$hd" faster 1920,1080
render 4K "$uhd" faster 3840,2160
