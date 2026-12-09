#!/bin/bash
# qs_finish.py flips each frame (made for bottom-up WebGL reads), so the Blender frames go in pre-flipped with vflip.
# Captions and the opening place/date line over the render, then the look: a horror-game grade (cold, drained, crushed, a heavy vignette, grain);
# the reconstruction is darker, grainier and closed in (it must not look like the first-person shots); cut to black after the question.
#   bash finish.sh WORKDIR   (needs WORKDIR/shot.mp4, WORKDIR/mix.wav and WORKDIR/times.json = the sound's times with the film's total)
set -e
here=$(cd "$(dirname "$0")" && pwd); d=$1; cd $here/../..
# the reconstruction (shots 9 and 10: lines 10 and 11) and the cut to black come from the timing
read X0 X1 BK G0 G1 C1 < <(python3 -c "import json; d=json.load(open('$d/times.json')); B=d['starts']; V=d['voice']; print(B[10]-0.05, B[12]-0.05, V[-1][1]+1.35, B[5]-0.05, B[6]-0.05, V[6][1]+0.55)")
# the galley and the cabin are lit low; lift them so the stores, the organ and the sword can be seen
# the telescope: a soft black ring over the view from "the glass" until the cut to the boat (the picture zooms in under it)
read T0 T1 < <(python3 -c "
import json; d=json.load(open('$d/times.json')); V=d['voice'][1]; L=json.load(open('$here/lines.json'))[1].split(); w=[len(x.strip('.,?!'))+2.0 for x in L]
print(round(V[0]+(V[1]-V[0])*sum(w[:10])/sum(w)-0.8, 3), round(d['starts'][2]-0.12, 3))")
python3 -c "
from PIL import Image, ImageDraw, ImageFilter
m = Image.new('L', (1080, 1920), 255); ImageDraw.Draw(m).ellipse((540-505, 860-505, 540+505, 860+505), fill=0); m = m.filter(ImageFilter.GaussianBlur(28))
im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 255)); im.putalpha(m); im.save('$d/scope.png')"
ffmpeg -loglevel error -i $d/shot.mp4 -vf vflip,scale=1080:1920 -f rawvideo -pix_fmt rgba -s 1080x1920 - | python3 qs_finish.py $d/pic0.mp4 $d/times.json $here/cap_lines.json --cfg $here/finish.json
EX="between(t,$X0,$X1)"
ffmpeg -y -loglevel error -i $d/pic0.mp4 -loop 1 -i $d/scope.png -filter_complex "\
[1:v]format=rgba,fade=in:st=$T0:d=0.4:alpha=1[ring];[0:v][ring]overlay=0:0:shortest=1:enable='between(t,$T0,$T1)',\
eq=gamma=1.5:brightness=0.02:enable='between(t,$G0,$G1)',\
eq=gamma=1.35:enable='between(t,$G1,$C1)',\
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
