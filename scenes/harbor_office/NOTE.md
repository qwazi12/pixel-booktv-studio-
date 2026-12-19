# Harbor parcel office: still 01

One original still, built as cel layers in code. No AI image generation, no tracing, no copied pixels.
References (TUESDAY, Line) were used for principles only: one focal action, motivated light, a hand that visibly does something.

Build: `python3 -m cel.render scenes/harbor_office --out <folder>`. Check: `python3 -m cel.check scenes/harbor_office`.
Canvas 384x216, upscaled x5 to 1920x1080, nearest neighbour. (400x225 does not reach 1920x1080 by a whole number.)

## Layers, in order
1. `background.py`: room shell, door and night harbor, shelving, window, notice board.
2. `midground.py`: desk, lamp, parcels, clock, brass clip, the claim slip.
3. `character.py`: the worker, on a jointed rig.
4. `foreground.py`: crate, tied parcel, hand truck, crate corner.
5. `light.py`: no colour. Says which ramp each pixel reads (shadow, warm, cold) and shifts tone.
6. `effects.py`: dust in the lamp, bloom under the shade, a receipt lifted by the draft.

## Palette
`palette.json`, "harbor-office-night": 64 colours, sampled from frames of the two reference films: TUESDAY at 2 frames a
second (182 frames) and Line at 1 frame a second (273 frames). Pixel colours were binned, reduced to 64 by weighted
clustering, and each of the 64 snapped to a colour actually measured in the films. The palette file records what share of
each film falls in each colour. Colour values only were taken: no pixels, shapes, characters or shots.
Limits: the films are compressed video, so each measured colour is close to, not exactly, the artists' original; and very
rare accents (under 0.005% of a film's pixels) were dropped before clustering.
Materials are ramps of indexes into those 64: 12 lit materials, each with a shadow, warm and cold ramp of 5 tones, plus 4
fixed ones (night, glow, coldglow, ink). A layer stores (material, tone), never RGB.

Timebase: 24 fps, set in `scene.json`. Nothing is animated yet.

## What was hand-placed
- Typed pixel grids, 614 pixels: head and face, both hands, shoes, lamp, clock, clip, mug, bell, stamp, boat, pinned notes, receipt.
- About 190 single pixels placed by coordinate: plaster wear, stars, water glints, address tags, nail heads, the paper curl,
  collar, elbow crease, dust motes, bloom.
- Every shape's position, size, material and tone was chosen by hand (door, shelves, desk, each parcel, each crate board).

## What was computed
- Filling those shapes: rectangles, lines, polygons, ellipses. This is most of the picture's area.
- Limbs: a tapered capsule between two rig joints, with one lighter and one darker tone by side.
- Joint positions, from bone lengths and angles.
- Floor board lines, from a vanishing point.
- The light pass: a round lamp pool under a curved shade line, the door-spill polygon, distance fall-off, checker dither on edges, the cold rim on the worker's back.
- Final colour lookup and the upscale.

So "every pixel placed by hand" is not yet true. Faces, hands and small props are; walls, floor, furniture and limbs are
hand-specified shapes filled by code.

## Self-score on the file 09 rubric (0 to 4)
Scored by the author of the still, not by a second viewer.
- Criterion 2, pixel composition and light: **3, weak**. Warm inside against cold outside reads and is motivated; the slip is
  the brightest thing in frame; the lamp now throws a round pool with a curved shade line and two stepped bands, with no
  straight edge. Short of the references: the lower wall and floor are still large flat areas, and the dither bands are
  coarser than the hand-placed clusters the films use.
- Criterion 4, prop and space continuity: **2, improved**. Both hands now show separate fingers: the near index finger comes
  straight down on the slip with three knuckles and gaps behind it, and the far hand lies flat on the desk corner with four
  fingers over the edge. The clip is a lever with a spring and a jaw. Still short: at this canvas a hand is about 12 pixels
  wide, so the fingers are one pixel each; the films show hand work in close inserts, which this single wide shot cannot do.

## 1:1 check
- Face: profile reads, eye looks down at the slip, mouth is set. No in-between expression yet.
- Hands: contact point is clear; fingers separate, one pixel wide each.
- Prop edges: desk, parcels and shelves are clean. The clip reads as a lever on a base; the mug is still weak.

Not done, by instruction: no animation, no sound, no second scene.
