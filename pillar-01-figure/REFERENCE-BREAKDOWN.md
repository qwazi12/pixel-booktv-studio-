# Pillar 01 — Reference breakdown: proportions and walk

The references are third-party teaching material (three walk clips by SLYNYRD, three proportion charts). They are used
for measurements only and are not stored here. Our two characters are original.

Accuracy: clip measurements are good to about 1 art pixel (about 1% of height); chart measurements to about 0.1 head;
timestamps to about 0.03 s. The clips are screen recordings, so the artist's original frame rate is not known.

## 1. Walk (side view, eight drawings per cycle)

| | Man, clothed | Woman, clothed | Woman, dummy |
|---|---|---|---|
| Height | 97 px with hair | 92 px with hair and heels | 87 px |
| Full cycle, same foot to same foot | 1.12 s | 1.13 s (one clean cycle) | 1.13-1.18 s |
| Contact, near foot behind | 0.71, 1.81, 2.91, 4.03, 5.17 s | 2.42, 3.55 s | 1.06, 2.21, 3.35 s |
| Contact, near foot in front | 1.25, 2.36, 3.48, 4.61, 5.71 s | 3.00 s | 1.60, 2.78, 3.91 s |
| Step (foot to foot) / height | 0.35 | 0.38 | 0.39 |
| Head rise and fall | 2 px (2%) | 2 px (2%) | 2 px (2%) |

- Pace: about 107 steps a minute, relaxed but purposeful. Each drawing holds about 0.14 s.
- The 4-, 6- and 8-drawing versions take the same time per cycle; fewer drawings are simply held longer.
- Contact: heel lands first with the toe up and the knee nearly straight. The planted foot moves back about 8.5 px
  per drawing, evenly, so it never slides.
- Weight: lowest at contact and down, highest at passing when the body is over a straight leg.
- Swing leg: the knee folds hardest just after toe-off and at passing (about 75 degrees).
- Arms: opposite the legs. Forward swing about 15 degrees at the shoulder with 30 more at the elbow; backward only
  about 8-14 degrees with the arm almost straight. The forward swing is much bigger than the back swing.
- Shoulders: the near shoulder shifts about 2-3 px with the arm. Hips shift about 1-2 px.
- What gives it its feel: an upright body, low bob, even foot travel and lopsided arm swing.

Not measurable: side-to-side hip sway, true hip and shoulder rotation, and foot spacing (side view only). The woman's
clip freezes from 1.55 to 2.23 s and stutters after 3.85 s; those parts were left out.

## 2. Proportions (each reference separately)

| | Chart 1: 3D model, 4 views | Chart 2: red sketch | Chart 3: "8 heads (male)" |
|---|---|---|---|
| Height in heads | 8.0 side, 8.2 front | 6.9 | 8.0 |
| Shoulders / head width | 2.5 | 2.5 | 2.1 |
| Widest hips / head width | 2.1 | 2.2 | 1.8 |
| Neck base to crotch | 3.0 heads | 2.45 heads | 2.7 heads |
| Crotch to sole | 4.0 heads | 3.2 heads | 4.15 heads |
| Arm with hand | 3.15 heads | 2.7 heads | 3.0 heads |

| Clip figures (side view) | Man | Woman | Dummy |
|---|---|---|---|
| Height in heads | 6.9 (hair included) | 7.1 (hair and heels included) | 7.6 |
| Arm with hand / height | 0.39 | 0.38 | 0.44 |
| Hip joint / height | hidden by jacket | hidden by dress | 0.54 |

- Shared: crotch near mid-height, fingertips reach mid-thigh, elbows near the waist, knees about halfway down the leg.
- Distinct: chart 1 is long and athletic; chart 2 is compact with full hips; chart 3 is lean, narrow and long-legged.
- Hard to judge: chart 1 has slight perspective, a wide stance and soft knees, which affect leg length. Chart 3 is only
  236 x 266 px. Clip shoulder widths cannot be seen. Hair and clothes hide landmarks on both clothed figures.

## 3. What we carry into the design

| | Man | Woman | Why |
|---|---|---|---|
| Height | 7.25 heads, 96 px | 7.0 heads, 90 px (+3 px bun) | Between the clips (about 7) and the charts (7-8) |
| Shoulders / head width | 2.4 | 2.05 | Within the charts; woman narrowed to separate the silhouettes |
| Hips / head width | 1.7 | 1.85 | Gives opposite shapes: he tapers down, she tapers up |
| Hip joint / height | 0.54 | 0.54 | Dummy |
| Arm with hand | 2.9 heads | 2.7 heads | Charts 2 and 3 |
| Step / height | 0.375 | 0.40 | Whole pixels (9 per drawing); clips are 0.35 and 0.38-0.39 |
| Bob | 2.2 px | 2.1 px | Clips |
| Cycle | 8 drawings, 1.07 s at 30 fps | same | Nearest even hold to 1.12 s; frame rate is not decided |

Both characters share one body system. A new character changes the ratios, head and clothes, not the walk.

## 4. Checks and known gaps

- Planted foot slide 0 px; leg over-reach 0 px; both characters.
- Front knee at contact is bent 20-22 degrees; the references are straighter.
- Man's and woman's walks differ only slightly. Personality in the walk is not designed yet.
- Hip sway is not shown. It is now measured (MOTION-STUDY.md) but a front-view walk is not built.
- Hands are simple shapes; there are no expressions, turns, starts or stops yet.

Rebuild: `python3 sheets.py out` (needs Python with numpy and Pillow, plus ffmpeg).

Units: the px values above are body units (the man is 96 tall). The characters are now drawn in pencil (`pencil.py`).
