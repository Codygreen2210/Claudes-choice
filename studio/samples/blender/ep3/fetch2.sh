#!/bin/bash
# bash fetch2.sh TAG ID  : waits for a rerun's results (render/fastout-ID-r2) and adds the clips that were missing
cd "$(git rev-parse --show-toplevel)"; until git ls-remote --exit-code origin refs/heads/render/fastout-$2-r2 >/dev/null 2>&1; do sleep 15; done; d=$(mktemp -d); git fetch -q --depth 1 origin refs/heads/render/fastout-$2-r2; git archive FETCH_HEAD | tar -x -C $d; cp -n $d/clip_*.mp4 /root/vt/ep3/farm-$1/; ls /root/vt/ep3/farm-$1/clip_*.mp4 | wc -l
