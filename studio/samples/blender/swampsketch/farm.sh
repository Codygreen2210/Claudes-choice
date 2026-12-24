#!/bin/bash
# bash farm.sh TAG F0 F1 CH SAMPLES SCALE WORKDIR   renders list.json[F0:F1] on the Blender farm -> WORKDIR/farm-TAG/clip_*.mp4 + logs
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"; tag=$1; id=$(date +%Y%m%d-%H%M%S)-swamp-$tag; env=$(mktemp)
printf 'GLB=studio/samples/blender/swampsketch/swamp.py\nF0=%s\nF1=%s\nCH=%s\nSAMPLES=%s\nSCALE=%s\nCRF=17\nexport LIST=%s\n' $2 $3 $4 $5 $6 ${LIST:-list.json} > $env
idx=$(mktemp -u); export GIT_INDEX_FILE=$idx; git read-tree HEAD; git add -f studio/samples/blender/swampsketch .github/workflows/blender.yml; git update-index --add --cacheinfo 100644,$(git hash-object -w $env),render/blend.env; tree=$(git write-tree); unset GIT_INDEX_FILE
c=$(git -c user.name=Claude -c user.email=noreply@anthropic.com commit-tree $tree -p HEAD -m "blender script job $id"); git push -q origin $c:refs/heads/render/blend-$id && echo "pushed $id"
t0=$(date +%s); until git ls-remote --exit-code origin refs/heads/render/out-$id >/dev/null 2>&1; do (( $(date +%s)-t0 > 14400 )) && { echo timeout; exit 1; }; sleep 30; done
mkdir -p $7/farm-$tag; git fetch -q --depth 1 origin refs/heads/render/out-$id && git archive FETCH_HEAD | tar -x -C $7/farm-$tag; echo "DONE in $(( $(date +%s)-t0 )) s"; ls $7/farm-$tag | wc -l
