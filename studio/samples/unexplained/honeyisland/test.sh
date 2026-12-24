# test.sh "shot:frames shot:frames ..."
cd /root/vt/doc3/tools; for a in $1; do s=${a%%:*}; f=${a##*:}; rm -f ../art/$PRE$s/info.json; RS=${RS:-.5} SPP=${SPP:-4} TH=1 python3 scene.py $s $f 2>&1 | grep "^$s\|rror\|line " ; TH=1 python3 paint.py $PRE$s $f; done
