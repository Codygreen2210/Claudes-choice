#!/bin/bash
# qs_finish.py flips each frame (made for bottom-up WebGL reads), so the Blender frames go in pre-flipped with vflip.
# Captions and the opening place/date line over the render, then the look: a horror-game grade (cold, drained, crushed, a heavy vignette, grain);
# the reconstruction is darker, grainier and closed in (it must not look like the first-person shots); cut to black after the question.
#   bash finish.sh WORKDIR   (needs WORKDIR/shot.mp4, WORKDIR/mix.wav and WORKDIR/times.json = the sound's times with the film's total)
set -e
here=$(cd "$(dirname "$0")" && pwd); d=$1; cd $here/../..
# the reconstruction (shots 9 and 10: lines 10 and 11) and the cut to black come from the timing
read X0 X1 BK < <(python3 -c "import json; d=json.load(open('$d/times.json')); B=d['starts']; V=d['voice']; print(B[10]-0.05, B[12]-0.05, V[-1][1]+1.35)")
ffmpeg -loglevel error -i $d/shot.mp4 -vf vflip,scale=1080:1920 -f rawvideo -pix_fmt rgba -s 1080x1920 - | python3 qs_finish.py $d/pic0.mp4 $d/times.json $here/cap_lines.json --cfg $here/finish.json
EX="between(t,$X0,$X1)"
ffmpeg -y -loglevel error -i $d/pic0.mp4 -vf "\
eq=saturation=0.6:contrast=1.14:gamma=0.92:brightness=-0.025,\
colorbalance=rs=-0.05:gs=0.01:bs=0.07:rm=-0.02:bm=0.03,\
vignette=angle=PI/4.2,\
noise=alls=10:allf=t,\
eq=saturation=0.55:contrast=1.1:brightness=-0.04:enable='$EX',\
noise=alls=16:allf=t:enable='$EX',\
vignette=angle=PI/3.2:enable='$EX',\
drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill:enable='gte(t,$BK)'" \
  -c:v libx264 -crf 18 -maxrate 15M -bufsize 30M -preset medium -pix_fmt yuv420p $d/pic.mp4
ffmpeg -y -loglevel error -i $d/pic.mp4 -i $d/mix.wav -c:v copy -c:a aac -b:a 192k -shortest $d/final.mp4
echo "final: $d/final.mp4"
