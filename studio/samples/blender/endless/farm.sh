#!/bin/bash
# bash farm.sh TAG F0 F1 CH SAMPLES SCALE   renders frames (or list $LIST) on the Blender farm -> /root/vt/cube/farm-TAG/.  Clips come back at 30 fps timing: read them frame by frame
B=/root/vt/cube; cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"; T=studio/samples/blender/endless; tag=$1; id=$(date +%Y%m%d-%H%M%S)-cube-$tag; env=$(mktemp)
printf 'GLB=%s/cube.py\nF0=%s\nF1=%s\nCH=%s\nSAMPLES=%s\nSCALE=%s\nCRF=%s\n' $T $2 $3 $4 $5 $6 ${CRF:-10} > $env; [ -n "$LIST" ] && echo "export LIST=$LIST" >> $env
idx=$(mktemp -u); export GIT_INDEX_FILE=$idx; git read-tree HEAD; git add -f $T .github/workflows/blender.yml; git update-index --add --cacheinfo 100644,$(git hash-object -w $env),render/blend.env
tree=$(git write-tree); unset GIT_INDEX_FILE
c=$(git -c user.name=Claude -c user.email=noreply@anthropic.com commit-tree $tree -p HEAD -m "blender script job $id"); git push -q origin $c:refs/heads/render/blend-$id && echo "pushed $id"; echo $id > $B/id-$tag
