#!/bin/bash
# qs_finish.py flips each frame (it was made for bottom-up WebGL reads), so the Blender frames go in pre-flipped with vflip
# Captions, hook and labels over the Blender render, then the look: a warm nature-film grade for the first half, a cold grainy expose grade for the
# evidence room, and a VHS REWIND in the cold open (noise, colour split, tracking bars, a rewind sign). Then the sound.
#   bash finish.sh WORKDIR   (needs WORKDIR/shot.mp4 and mix.wav)
set -e
here=$(cd "$(dirname "$0")" && pwd); d=$1; cd $here/../..
R0=2.5; R1=3.3; X0=20.4; X1=38.85
ffmpeg -loglevel error -i $d/shot.mp4 -vf vflip,scale=1080:1920 -f rawvideo -pix_fmt rgba -s 1080x1920 - | python3 qs_finish.py $d/pic0.mp4 $here/times.json $here/cap_lines.json --cfg $here/finish.json
F=/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf
RW="between(t,$R0,$R1)"; EX="between(t,$X0,$X1)"; DOC="not(between(t,$X0,$X1))"
ffmpeg -y -loglevel error -i $d/pic0.mp4 -vf "\
eq=saturation=1.08:gamma_r=1.03:gamma_b=0.97:enable='$DOC',\
eq=saturation=0.78:contrast=1.08:gamma_b=1.05:gamma_r=0.96:enable='$EX',\
noise=alls=10:allf=t:enable='$EX',\
noise=alls=46:allf=t:enable='$RW',\
rgbashift=rh=9:bh=-9:enable='$RW',\
drawbox=x=0:y='mod(t*2600,1920)':w=iw:h=70:color=white@0.25:t=fill:enable='$RW',\
drawbox=x=0:y='mod(t*1700+700,1920)':w=iw:h=26:color=white@0.35:t=fill:enable='$RW',\
drawtext=fontfile=$F:text='◀◀ REWIND':fontsize=72:fontcolor=white:borderw=4:bordercolor=black@0.6:x=70:y=1460:enable='$RW'" \
  -c:v libx264 -crf 17 -maxrate 15M -bufsize 30M -preset medium -pix_fmt yuv420p $d/pic.mp4
ffmpeg -y -loglevel error -i $d/pic.mp4 -i $d/mix.wav -c:v copy -c:a aac -b:a 192k $d/final.mp4
echo "final: $d/final.mp4"
