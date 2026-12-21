# Manga art log

Read this before drawing the next manga Short. Every Short adds one entry: what was drawn, what worked, what was thrown out, and what to do better.

## Who draws what
- **Image model (Z-Image Turbo, free daily quota on HF, about 8 pictures):** the big detailed panels. Prompts and rejects are listed below.
- **My code:** the moving knight (`knight3d.py`), helmet, chest and broken sword (`props3d.py`), the ink look (`ink.py`), bridge, moon, mountains, fire, speed lines, dust, cracks, note, lettering, layout, all motion (`mlib.py`, `short1.py`), music and mix (`snd.py`).
- **Goal over time:** move more panels from the first list to the second without losing detail.

## Page rules (from studying manga layout)
1. Start with action. Quiet panel before a hit, big panel for the hit.
2. Small or slanted panels speed up; tall or full pages slow down and land the moment. One showpiece per page.
3. Even, simple rows read best. Two panels per phone screen is the most that stays readable.
4. Never leave half a page empty: the first panel fills the page, then the second slams in and shoves it up.
5. Black page = silence. White page = action.
6. One colour only (red): scarf, dragon eyes, the key sound word, the I.O.U.

## 2.5D rules
- Cut the character out, paint the hole behind it, warp the background with a depth map. Near slides more than far.
- Only cloth moves on a still figure (scarf wave). Drawn characters step on twos (15 a second); camera and effects run at 30.
- Impact = 2 flipped frames + shake + sound word popping from 1.7x. Keep red red when flipping.
- A figure on a busy background needs a white ink outline.

## Short 1: The Dragon's Treasure (Dec 21 2026)
- Kept: reveal (seed 12), treasure hill (seed 23), fire panel (seed 24, drew two dragon heads, so each head was cut out and used in a different panel).
- Thrown out: first test (two heads, Eastern dragon, samurai armor), both eye close-ups (eyelashes, pebble scales; rebuilt from the dragon's own eye), my first mountains (flat), first fire (looked like a map), brick wall in a cave.
- **Do better next time:** (1) the code-built knight is smoother and plainer than the drawn one: add scratches, dents and rivets, and cross-hatching that follows the form; (2) his hands are ball-shaped, so model fingers; (3) the dragon only slides and shakes: hinge the jaw, neck and wings; (4) use the day's picture quota on the 6 to 8 panels that matter most, one character per picture; (5) give the inked chest darker wood.

Run order: `up.py` (sharpen) > `prep.py` (layers, depth) > `knight3d.py`, `props3d.py` > `vo.py` > `short1.py r F0 F1 out.mp4` > `snd.py 4 1 -8 -8.5`. Work folder is `~/vt/manga`. Models: Depth-Anything-ONNX, rembg isnet, Real-ESRGAN anime_6B (all from GitHub releases).
