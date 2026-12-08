#!/bin/bash
# Send the Mary Celeste Short to the Blender farm with its assets.   bash farm.sh TAG F0 F1 CH SAMPLES SCALE [stride|redo JSON]
set -e
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
G=studio/samples/blender/celeste3d; tag=$1; f0=$2; f1=$3; ch=$4; sp=$5; sc=$6; kind=$7; js=$8
id=$(date +%Y%m%d-%H%M%S)-celeste3d-$tag
env=$(mktemp); printf 'GLB=%s/celeste3d.py\nF0=%s\nF1=%s\nCH=%s\nSAMPLES=%s\nSCALE=%s\n' $G $f0 $f1 $ch $sp $sc > $env
idx=$(mktemp -u); export GIT_INDEX_FILE=$idx
git read-tree HEAD
add() { git update-index --add --cacheinfo 100644,$(git hash-object -w "$1"),"$2"; }
add $env render/blend.env
python3 -c "
import sys; sys.path.insert(0, 'studio/props'); import props_bpy as P
ids = 'kloofendal_overcast rough_wood wood_floor_deck weathered_plank_siding dark_wood Rope001 rusty_metal_02 rough_linen wooden_bucket_01 wooden_bucket_02 wine_barrel_01 brass_pot_01 carved_wooden_plate tea_set_01 wooden_crate_01 wooden_lantern_01 hessian_230 old_wood_floor wool_boucle gingham_check wooden_handle_saber painted_wooden_chair_01'.split()
for a, b in P.farm_files(['ph:' + i for i in ids], '$G').items(): print(a, b)
" | while read a b; do add "$a" "$b"; done
[ -n "$kind" ] && add $js $G/$kind.json
tree=$(git write-tree); unset GIT_INDEX_FILE; rm -f $idx $env
c=$(git commit-tree $tree -p HEAD -m "blender script job $id")
git push -q https://github.com/Codygreen2210/Claudes-choice.git $c:refs/heads/render/blend-$id 2>&1 | grep -v '^remote' || true
echo $id
