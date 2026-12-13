#!/bin/bash
# Send a pastel-toon sample to the Blender farm (no assets needed).   bash farm.sh SCRIPT TAG F0 F1 CH SAMPLES SCALE
# F1 is exclusive: frames F0..F1-1.
set -e
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
G=studio/samples/blender/pastel_toon; scr=$1; tag=$2; f0=$3; f1=$4; ch=$5; sp=$6; sc=$7
id=$(date +%Y%m%d-%H%M%S)-toon-$tag
env=$(mktemp); printf 'GLB=%s/%s\nF0=%s\nF1=%s\nCH=%s\nSAMPLES=%s\nSCALE=%s\n' $G $scr $f0 $f1 $ch $sp $sc > $env
idx=$(mktemp -u); export GIT_INDEX_FILE=$idx
git read-tree HEAD
git update-index --add --cacheinfo 100644,$(git hash-object -w $env),render/blend.env
tree=$(git write-tree); unset GIT_INDEX_FILE; rm -f $idx $env
c=$(git commit-tree $tree -p HEAD -m "blender script job $id")
git push -q https://github.com/Codygreen2210/Claudes-choice.git $c:refs/heads/render/blend-$id 2>&1 | grep -v '^remote' || true
echo $id
