#!/bin/bash
# Send a pastel-toon sample to the Blender farm (no assets needed).   bash farm.sh TAG F0 F1 CH SAMPLES SCALE
# F1 is exclusive: frames F0..F1-1.
set -e
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
G=studio/samples/blender/molasses3d; scr=molasses.py; tag=$1; f0=$2; f1=$3; ch=$4; sp=$5; sc=$6
id=$(date +%Y%m%d-%H%M%S)-mo-$tag
env=$(mktemp); printf 'GLB=%s/%s\nF0=%s\nF1=%s\nCH=%s\nSAMPLES=%s\nSCALE=%s\n' $G $scr $f0 $f1 $ch $sp $sc > $env
idx=$(mktemp -u); export GIT_INDEX_FILE=$idx
git read-tree HEAD
git update-index --add --cacheinfo 100644,$(git hash-object -w $env),render/blend.env
tree=$(git write-tree); unset GIT_INDEX_FILE; rm -f $idx $env
c=$(git commit-tree $tree -p HEAD -m "blender script job $id")
git push -q https://github.com/Codygreen2210/Claudes-choice.git $c:refs/heads/render/blend-$id 2>&1 | grep -v '^remote' || true
echo $id
