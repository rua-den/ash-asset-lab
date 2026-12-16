#!/usr/bin/env bash
set -euo pipefail
# Encode actual Godot samples, holding at 30 fps; no interpolated frames.
input=$1
media=$2
sample_hz=$3
pattern=${4:-frame_%04d.jpg}
ffmpeg -nostdin -hide_banner -loglevel error -y -framerate "$sample_hz" \
 -i "$input/$pattern" -vf fps=30 -an -c:v libx264 -threads 3 -crf 19 \
 -preset fast -pix_fmt yuv420p -movflags +faststart "$media"
ffprobe -v error -select_streams v:0 -show_entries \
 stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration,size -of json "$media"
ffmpeg -nostdin -v error -i "$media" -f null -
