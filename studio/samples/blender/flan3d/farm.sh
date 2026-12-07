#!/bin/bash
# Send the Flannan Isles Short to the Blender farm with its assets.   bash farm.sh TAG F0 F1 CH SAMPLES SCALE [stride|redo JSON]
# Ships the man (man.blend, for the hand on the latch) and every photo set / prop the scene loads.
set -e
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
G=studio/samples/blender/flan3d; tag=$1; f0=$2; f1=$3; ch=$4; sp=$5; sc=$6; kind=$7; js=$8
man=${MAN:-/root/vt/assets/man.blend}
id=$(date +%Y%m%d-%H%M%S)-flan3d-$tag
env=$(mktemp); printf 'GLB=%s/flan3d.py\nF0=%s\nF1=%s\nCH=%s\nSAMPLES=%s\nSCALE=%s\n' $G $f0 $f1 $ch $sp $sc > $env
idx=$(mktemp -u); export GIT_INDEX_FILE=$idx
git read-tree HEAD
add() { git update-index --add --cacheinfo 100644,$(git hash-object -w "$1"),"$2"; }
add $env render/blend.env
add $man $G/man.blend
python3 -c "
import sys; sys.path.insert(0, 'studio/props'); import props_bpy as P
ids = 'kloofendal_overcast rock_surface large_sandstone_blocks plaster_stone_wall_01 PavingStones054 weathered_plank_siding wood_planks rough_wood Rope001 Lantern_01 wooden_bucket_01'.split()
for a, b in P.farm_files(['ph:' + i for i in ids], '$G').items(): print(a, b)
" | while read a b; do add "$a" "$b"; done
[ -n "$kind" ] && add $js $G/$kind.json
tree=$(git write-tree); unset GIT_INDEX_FILE; rm -f $idx $env
c=$(git commit-tree $tree -p HEAD -m "blender script job $id")
git push -q https://github.com/Codygreen2210/Claudes-choice.git $c:refs/heads/render/blend-$id 2>&1 | grep -v '^remote' || true
echo $id
