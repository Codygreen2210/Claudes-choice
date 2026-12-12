#!/bin/bash
# Send the Vasa Short to the Blender farm with its assets.   bash farm.sh TAG F0 F1 CH SAMPLES SCALE [stride|redo JSON]
# Sends the man (man.blend: sailors, crowd, admiral, divers, visitors) and every photo set the scene loads.
set -e
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
G=studio/samples/blender/vasa3d; tag=$1; f0=$2; f1=$3; ch=$4; sp=$5; sc=$6; kind=$7; js=$8
man=${MAN:-/root/vt/assets/man.blend}
id=$(date +%Y%m%d-%H%M%S)-vasa3d-$tag
env=$(mktemp); printf 'GLB=%s/vasa3d.py\nF0=%s\nF1=%s\nCH=%s\nSAMPLES=%s\nSCALE=%s\n' $G $f0 $f1 $ch $sp $sc > $env
idx=$(mktemp -u); export GIT_INDEX_FILE=$idx
git read-tree HEAD
add() { git update-index --add --cacheinfo 100644,$(git hash-object -w "$1"),"$2"; }
add $env render/blend.env
add $man $G/man.blend
python3 -c "
import sys; sys.path.insert(0, 'studio/props'); import props_bpy as P
ids = 'kloofendal_48d_partly_cloudy_puresky brown_mud large_sandstone_blocks rough_wood PavingStones054 plaster_stone_wall_01 dark_wooden_planks old_wood_floor carved_wooden_plate hessian_230 rusty_metal_02 concrete_floor_02'.split()
for a, b in P.farm_files(['ph:' + i for i in ids], '$G').items(): print(a, b)
" | while read a b; do add "$a" "$b"; done
[ -n "$kind" ] && add $js $G/$kind.json
tree=$(git write-tree); unset GIT_INDEX_FILE; rm -f $idx $env
c=$(git commit-tree $tree -p HEAD -m "blender script job $id")
git push -q https://github.com/Codygreen2210/Claudes-choice.git $c:refs/heads/render/blend-$id 2>&1 | grep -v '^remote' || true
echo $id
