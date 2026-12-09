#!/bin/bash
# qs_finish.py flips each frame (made for bottom-up WebGL reads), so the Blender frames go in pre-flipped with vflip.
# Captions, labels and the wind readout over the render, then a light film look (a touch of contrast, a soft vignette, fine grain).
#   bash finish.sh WORKDIR   (needs WORKDIR/shot.mp4, WORKDIR/mix.wav and WORKDIR/times.json = the sound's times with the film's total)
set -e
here=$(cd "$(dirname "$0")" && pwd); d=$1; cd $here/../..
# the dive breaks the surface at frame 2166 (72.2 s): one frame shows the half-in seam, so blur and brighten the plunge for a few frames (under the captions)
ffmpeg -loglevel error -i $d/shot.mp4 -vf "gblur=sigma=24:enable='between(t,72.12,72.28)',eq=brightness=0.07:enable='between(t,72.12,72.28)',vflip,scale=1080:1920" -f rawvideo -pix_fmt rgba -s 1080x1920 - | python3 qs_finish.py $d/pic0.mp4 $d/times.json $here/cap_lines.json --cfg $here/finish.json
ffmpeg -y -loglevel error -i $d/pic0.mp4 -vf "\
eq=contrast=1.06:saturation=1.06:gamma=0.98,\
vignette=angle=PI/5.5,\
noise=alls=5:allf=t" \
  -c:v libx264 -crf 20 -maxrate 8M -bufsize 16M -preset medium -pix_fmt yuv420p $d/pic.mp4
ffmpeg -y -loglevel error -i $d/pic.mp4 -i $d/mix.wav -c:v copy -c:a aac -b:a 192k -shortest $d/final.mp4
echo "final: $d/final.mp4"
