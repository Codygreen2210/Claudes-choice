#!/bin/bash
# bash farm.sh ID OUTDIR 'parts:seed parts:seed ...' SCRIPT_JSON     many takes at once on the farm -> OUTDIR/PART/takeN.wav
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"; id=$(date +%Y%m%d-%H%M%S)-$1; e=$(mktemp); python3 - "$3" "$4" > $e <<'P'
import sys,json; print(json.dumps(dict(script=sys.argv[2],jobs=[dict(parts=x.split(':')[0],seed=int(x.split(':')[1])) for x in sys.argv[1].split()])))
P
export GIT_INDEX_FILE=$(mktemp -u); git read-tree HEAD; git add -f .github/workflows/voice.yml studio/voice "$4"; git update-index --add --cacheinfo 100644,$(git hash-object -w $e),render/voice.json; t=$(git write-tree); unset GIT_INDEX_FILE; c=$(git -c user.name=Claude -c user.email=noreply@anthropic.com commit-tree $t -p HEAD -m "voice farm $id"); git push -q origin $c:refs/heads/render/voice-$id 2>/dev/null; echo "pushed $id"; t0=$(date +%s)
until git ls-remote --exit-code origin refs/heads/render/voiceout-$id >/dev/null 2>&1; do (( $(date +%s)-t0 > 5400 )) && { echo timeout; exit 1; }; sleep 12; done; d=$(mktemp -d); git fetch -q --depth 1 origin refs/heads/render/voiceout-$id && git archive FETCH_HEAD | tar -x -C $d; for f in $d/*_take*.wav; do b=$(basename $f .wav); mkdir -p "$2/${b%_take*}"; cp $f "$2/${b%_take*}/take${b##*_take}.wav"; done; echo "BACK in $(( $(date +%s)-t0 )) s"; ls "$2"/*/
