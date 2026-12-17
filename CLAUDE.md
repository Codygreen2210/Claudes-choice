# Claudes-choice: rules for Claude

- **Music rule (from Cody):** anything that uses music must be run through the studio's ears before it's sent: `python3 studio/senses/listen.py file.wav --out notes/`. Fix what it flags (clipping, true peak over -1 dBTP, mud, harshness, buried or missing parts, wrong key/tempo) and look at the picture, not just the numbers. This covers build time-lapse music, LaunchReel tracks, promos, and any generated audio.
  Needs: `pip install --break-system-packages soundfile scipy librosa pyloudnorm matplotlib`.
- **Narration on top (from Cody, Dec 17):** on any narrated video also run `python3 studio/senses/voice_gap.py mix.wav narration.wav`. The background must sit well under the voice (median gap 12+ dB, worst 10% 9+ dB). No random background beds: every effect needs something on screen causing it. In body_sound.py, effects are levelled by `M.fx_under` and music by `M.music_drop` (raise them to push the bed down; changing a cue's dB alone barely moves it).
- Daily builds live in `daily/<date>-<name>/` on their own branch; Cody merges. No "ship" language.
