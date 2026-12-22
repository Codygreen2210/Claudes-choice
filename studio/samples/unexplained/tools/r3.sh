cd /root/vt/doc/tools; SPP=4 python3 scene.py far 2>&1 | grep --line-buffered -E "^far |rror"; python3 ink.py far; echo FARDONE
