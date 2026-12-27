#!/bin/bash
# bash farm.sh TAG F0 F1 CH SAMPLES SCALE   renders frames (or list $LIST) on the Blender farm -> /root/vt/brk/farm-TAG/clip_*.mp4 + logs.  kit.blend and textures go on the render branch only
B=/root/vt/brk; cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"; T=studio/samples/blender/brakes; tag=$1; id=$(date +%Y%m%d-%H%M%S)-brk-$tag; env=$(mktemp)
printf 'GLB=%s/brakes.py\nF0=%s\nF1=%s\nCH=%s\nSAMPLES=%s\nSCALE=%s\nCRF=%s\n' $T $2 $3 $4 $5 $6 ${CRF:-14} > $env; [ -n "$LIST" ] && echo "export LIST=$LIST" >> $env
idx=$(mktemp -u); export GIT_INDEX_FILE=$idx; git read-tree HEAD; git add -f $T .github/workflows/blender.yml; put(){ git update-index --add --cacheinfo 100644,$(git hash-object -w "$1"),"$2"; }
put $env render/blend.env; put $B/kit.blend $T/kit.blend; (cd $B/ast && find -L . -type f) | while read f; do put "$B/ast/${f#./}" "$T/ast/${f#./}"; done
tree=$(git write-tree); unset GIT_INDEX_FILE
c=$(git -c user.name=Claude -c user.email=noreply@anthropic.com commit-tree $tree -p HEAD -m "blender script job $id"); git push -q origin $c:refs/heads/render/blend-$id && echo "pushed $id"
t0=$(date +%s); until git ls-remote --exit-code origin refs/heads/render/out-$id >/dev/null 2>&1; do (( $(date +%s)-t0 > 14400 )) && { echo timeout; exit 1; }; sleep 20; done
mkdir -p $B/farm-$tag; git fetch -q --depth 1 origin refs/heads/render/out-$id && git archive FETCH_HEAD | tar -x -C $B/farm-$tag; echo "DONE in $(( $(date +%s)-t0 )) s"; ls $B/farm-$tag | wc -l
