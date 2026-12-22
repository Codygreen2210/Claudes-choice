# Still Unexplained: true-crime style case files (real photos, real documents)
Episode 1, "The Cop Who Saw It Land" (Socorro, April 24 1964). 9:01 long video plus a 60 s Short.

How it is put together (`tools/`):
- `script.py` / `script_s.py` narration blocks, `vo.py` / `vo_s.py` one-pass voice with word times.
- `prep.py` crops the case-file scans, `depths.py` makes depth maps so photos move in layers.
- `scene.py` (Blender) + `ink.py` (charcoal pass) = the re-creations. They are drawings on purpose, and labelled "drawn from his statement". Never a fake photo.
- `eng.py` the desk, lamp, marker, typing, cards, evidence board. `film.py` the long shot list, `short.py` the tall one (same engine, `VT_SIZE=1080x1920`).
- `events.py` walks the shot list and writes down when every highlight, ring, dropped paper and typed line starts. `snd.py` puts a recorded sound on each one, so nothing sounds without a cause. `mix.py` levels it under the voice.
- `build.py doc|sk` renders one file per shot; join with concat and `-c copy`.

Lessons
- Check drawings against the words: the script says two legs, a black Chevy, people in white. The first drawings had four legs, a white car and dark figures. All three were redone.
- Leave out names of minors and home addresses that show up in old statements (page 1 of the statement is not used).
- If a scan can't be fetched, retype the line on a card and mark it "(retyped)".
- Credit every picture on screen, and say when a photo is from another year (the courthouse is 2009).
- Give each normal explanation its best case first, then the problem with it.
