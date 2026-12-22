cd /root/vt/doc2/tools; export SPP=3 TH=1
for s in $1; do python3 scene.py $s >> ../notes/r_$2.log 2>&1; python3 ink.py $s >> ../notes/r_$2.log 2>&1; echo "DONE $s" >> ../notes/r_$2.log; done
