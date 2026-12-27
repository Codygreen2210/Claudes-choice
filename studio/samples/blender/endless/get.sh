#!/bin/bash
# bash get.sh TAG [MINUTES]   waits for a farm job and brings its clips home
B=/root/vt/cube; id=$(cat $B/id-$1); cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"; for i in $(seq 1 $(( ${2:-9}*3 ))); do git ls-remote --exit-code origin refs/heads/render/out-$id >/dev/null 2>&1 && break; sleep 20; done
if git fetch -q --depth 1 origin refs/heads/render/out-$id 2>/dev/null; then mkdir -p $B/farm-$1; git archive FETCH_HEAD | tar -x -C $B/farm-$1; ls $B/farm-$1/clip_* | wc -l; grep -h "^frame" $B/farm-$1/log_* | awk '{s+=$3;n++;if($3>m)m=$3}END{print n,"frames, mean",s/n,"s, slowest",m}'
else r=$(gh run list -R Codygreen2210/Claudes-choice -L 8 --json databaseId,headBranch -q ".[]|select(.headBranch|endswith(\"$id\"))|.databaseId"); gh run view $r -R Codygreen2210/Claudes-choice --json jobs -q '.jobs[]|"\(.status) \(.conclusion)"' | sort | uniq -c; fi
