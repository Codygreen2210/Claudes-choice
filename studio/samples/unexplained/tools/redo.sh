while ! grep -q ALLDONE /root/vt/doc/re.log; do sleep 5; done
cd /root/vt/doc/tools
for s in far near roar rise; do mkdir -p ../re2/$s; mv ../re/$s/*.exr ../re2/$s/; SPP=4 python3 scene.py $s 2>&1 | grep --line-buffered -E "^$s |rror"; mv ../re/$s/*.jpg ../re2/$s/; python3 ink.py $s; done
echo REDONE
