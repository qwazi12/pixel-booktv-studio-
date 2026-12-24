# Round 001: heads, faces and hair

You are the lead for drawing. Claude's faces have failed the owner's review twice, and the owner thinks you draw better. Show how you would do it, and teach the method.

## Look first
Attached, in order:
1. `portraits.png`: the two characters. This is the identity target.
2. `head-angles.png`: the same heads turned and tilted.
3. `building-a-head.png`: construction order.
4. `line-style.jpg`: an 80s animation model sheet. The owner wants this line quality: simple, confident, loose, few lines. Do NOT copy that character, cap or uniform.
5. `claude-vs-owner.png`: the owner's sheets (blue labels) beside Claude's current drawings (red labels).

Claude's current code is in `../../pillar-07-line/` (`ink.py`, `head.py`): it builds a 3D form, finds its edges, and inks them. Read it to judge the method, not to reuse it.

## Known faults in Claude's heads
Hair and beard have no dark mass. Faces are long and mask-like, eyes stare, jaw comes to a point, side-view eye is broken, skull is too large in profile, ears are weak, the line is even and mechanical.

## Draw
Man (curly dark hair, short full beard) and woman (dark hair pulled back into a bun). **No headband**: the owner removed it.
For each: front, three-quarter and side, level, calm expression, same scale, on shared eye, nose, mouth and chin guides. Hair and beard are solid dark masses with a few light strands; the rest is line, with no hatching.

Use Python with numpy, Pillow, OpenCV, scipy (already installed). Place the points yourself, as named strokes and shapes in a readable data structure (for example `brow_L`, `jaw`, `hair_mass`), so they can later be moved by a rig. Do not measure or extract paths from the reference files by program.

Look at your render, compare it with the references, and correct it at least three times. Keep the passes.

## Leave in this folder
- `heads.py`: rerunnable; writes everything below
- `heads.png`: clean sheet, 2 rows by 3 columns, at least 2400 px wide, no text except small view labels
- `passes.png`: construction, rough, and clean for one man view and one woman view, drawn from the real data
- `heads.svg`: editable strokes, grouped by character, view and part name
- `LESSON.md`, at most two pages: (a) your drawing logic in order, what you decide first and why; (b) measured proportions you used, as fractions of head height; (c) rules for line weight, hair masses, eyes and jaw; (d) what is wrong in Claude's method, not just its result, and what should replace it; (e) how your strokes could follow a turning head between these views; (f) what still looks wrong in your own drawings

Final reply: under 200 words, what you made, what you checked by eye, what still fails.
