cd /root/vt/doc2/tools
until [ $(grep -c '^DONE' ../notes/r_v.log) -ge 5 ]; do sleep 5; done
python3 build.py sk short > ../notes/b_skS.log 2>&1
until [ $(grep -c '^DONE' ../notes/r_h.log) -ge 9 ]; do sleep 5; done
python3 build.py sk > ../notes/b_sk.log 2>&1
