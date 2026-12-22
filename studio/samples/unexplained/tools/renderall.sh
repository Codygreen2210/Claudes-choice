cd /root/vt/doc/tools
for s in rise near roar run far away chase hill; do SPP=4 python3 scene.py $s 2>&1 | grep --line-buffered -E "^$s |rror" ; done
echo ALLDONE
