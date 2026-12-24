#!/bin/bash
# quick look: cu.sh shot frames  (raw light, no drawing) -> out/raw_shot.jpg
cd /root/vt/doc4/tools; rm -f ../art/${VERT:+v_}$1/info.json; python3 scene.py $1 $2 2>&1 | grep -v "Warn\|use_nodes" | tail -${3:-4}
