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
`palette.json`, "harbor-office-night": 64 colours, 45 used in this still. Every colour is a dominant colour measured from
TUESDAY or Line in the reference study tables (286 measured values; the 64 are a farthest-point spread across them, so the
set covers their darks, warm creams, rusts, olive, indigo and Line's signal red). Colour values only were taken: no pixels,
shapes, characters or shots. Limit: the study recorded three dominant colours per shot, so small accent colours in the films
are not represented.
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
- The light pass: cone and door-spill polygons, distance fall-off, checker dither on edges, the cold rim on the worker's back.
- Final colour lookup and the upscale.

So "every pixel placed by hand" is not yet true. Faces, hands and small props are; walls, floor, furniture and limbs are
hand-specified shapes filled by code.

## Self-score on the file 09 rubric (0 to 4)
- Criterion 2, pixel composition and light: **2**. Warm inside against cold outside reads and is motivated; the focal slip is
  the brightest thing in frame. Short of the references: the lamp cone is a visible triangle on the wall, large surfaces are
  flat fills with little texture, and the fall-off dither is mechanical.
- Criterion 4, prop and space continuity: **2**. The index finger lands on the slip beside the clip jaw, the other hand braces
  on the desk corner, occlusion order is correct. Short of the references: at 1:1 the pressing hand is 12x9 pixels and its
  folded fingers do not separate; the bracing hand is a blob; the clip reads as a gold bar more than a sprung clip; the far
  arm disappears behind the torso.

Both are below the pass mark of 3.

## 1:1 check
- Face: profile reads, eye looks down at the slip, mouth is set. No in-between expression yet.
- Hands: contact point is clear; finger anatomy is not.
- Prop edges: desk, parcels and shelves are clean. Clip and mug are weak silhouettes.

Not done, by instruction: no animation, no sound, no second scene.
