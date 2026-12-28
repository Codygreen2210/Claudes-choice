#!/bin/bash
# bash send.sh ID   pushes the speed test (scene + kit from /root/vt/brk) to bench/in-ID; results come back on bench/out-ID
B=/root/vt/brk; cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"; T=studio/samples/blender/brakes; id=$1; export GIT_INDEX_FILE=$(mktemp -u); git read-tree HEAD; git add -f $T studio/samples/blender/bench .github/workflows/bench.yml
put(){ git update-index --add --cacheinfo 100644,$(git hash-object -w "$1"),"$2"; }
put $B/kit.blend $T/kit.blend; (cd $B/ast && find -L . -type f) | while read f; do put "$B/ast/${f#./}" "$T/ast/${f#./}"; done; tree=$(git write-tree); unset GIT_INDEX_FILE
c=$(git -c user.name=Claude -c user.email=noreply@anthropic.com commit-tree $tree -p HEAD -m "render speed test $id"); git push -q origin $c:refs/heads/bench/in-$id 2>/dev/null && echo pushed $id
