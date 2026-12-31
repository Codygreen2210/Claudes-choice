#!/bin/bash
# Downloads the Qwen voice that takes directions into ~/qwen/cv. Safe to run again; waits when Hugging Face says "too many requests".
D=${1:-$HOME/qwen/cv}; R=https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice/resolve/main; mkdir -p "$D/speech_tokenizer"; bad=0
for f in config.json generation_config.json tokenizer_config.json preprocessor_config.json vocab.json merges.txt model.safetensors \
         speech_tokenizer/config.json speech_tokenizer/configuration.json speech_tokenizer/preprocessor_config.json speech_tokenizer/model.safetensors; do
  for w in 0 45 60 90; do [ -s "$D/$f" ] && break; sleep $w; curl -sS -L -f -o "$D/$f.part" --max-time 900 "$R/$f" && mv "$D/$f.part" "$D/$f"; done
  # tokenizer_config.json missing = the model runs but ignores half the notes, so a missing file is an error
  [ -s "$D/$f" ] || { echo "MISSING $f"; bad=1; }
done
exit $bad
