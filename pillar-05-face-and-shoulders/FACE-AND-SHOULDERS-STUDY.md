# Step 0.6: head angles, expressions, shoulders and arms
Source: twelve reference images from the owner (arm construction, eight-head figure, shoulders, two expression sheets, two head-angle sheets, four face-rig screenshots, hand bones). Used for principles; none is copied or stored here.

## How useful each reference was
| Reference | Use |
|---|---|
| Expression sheet with arrows | High. Shows which way each part pulls, and how to mix two emotions |
| Expression sheet, fifteen faces | High. Brow, eye, cheek and mouth change together |
| Two head-angle sheets | High. The cross on the face, and what is hidden at each angle |
| Shoulder sheet | High. Collarbone, ball and cap move as one unit |
| Arm construction | High. Bones, shapes, join, clean up; joints overlap in a wedge |
| Four face-rig screenshots | Medium. They show where controls belong. The software set-up itself does not apply to drawings |
| Hand bones | Medium. Palm bones let the hand cup and the knuckles arc in a fist. Not built yet |
| Eight-head figure | Low for now. Heroic proportions; our characters are about seven heads and stay that way. Useful check: the crotch is near half height |

## Heads: what we keep
1. **Ball, cross, jaw, features, character,** in that order. The cross sets where the face looks.
2. **Features wrap round the form.** Turn the head and the far eye narrows, then goes behind the nose.
3. **Looking up:** the underside of the jaw shows, features crowd upward, ears drop. **Looking down:** the crown grows, features crowd downward, ears rise.
4. **The neck carries the head.** In a bow the head also moves forward; it does not spin on the spot.

## Expressions: what we keep
1. **Brows and eyes carry the feeling; the mouth confirms it.**
2. **Inner brow ends** separate the look-alikes: up for sadness and fear, down for anger and disgust.
3. **Upper lid shows alertness.** It does most of a blink; the lower lid rises only a little.
4. **A real smile reaches the eyes:** cheeks rise and push the lower lids up.
5. **Mix by halves:** eyes of one feeling, mouth of another. Fear eyes with a smile read as nervous.
6. **Uneven faces** (one brow, one corner) read as doubt, irony or teasing.

## Shoulders and arms: what we keep
1. The collarbones run from the pit of the neck to the shoulder tips and tilt with every shrug.
2. The shoulder muscle is a cap over a ball, visible from every side.
3. Raising the arm past about 35 degrees starts to lift the whole shoulder. The figure is our estimate from general knowledge, not from the sheet.
4. Forearm and upper arm interlock. A flat ring at the elbow looks like a toy.

## Left out
- Heavy realistic wrinkles: they age the characters. We use a few light folds.
- "Anger" on one sheet has wide eyes and on the other narrowed eyes. Both are real; ours is in between and adjustable.
- Extreme angles straight from above and below were not tested.
- The rigs' dozens of small controls. Ours has sixteen, enough for these sheets.

## What is built
- `solid.py`: solid forms seen from any angle, turned into pencil lines and hatching.
- `face.py`: one head per character, sixteen face controls, twelve expressions, mixing, the speech mouths from step 0.4, moving shoulders.
- `examples.py`: six sheets and a 9 s silent acting test.

## Checked
- Sheets and sampled video frames viewed. The head stays within 30 degrees of the chest in the acting test (neck limit 70).
- **Not checked:** the video at full speed; speech mouths on the new head.

## Gaps
- The new head and shoulders are not yet joined to the walking body. "The Scarf" still uses the old heads.
- The side views of the new heads differ slightly from the old drawings.
- In profile an open mouth is drawn on the face but does not cut into its outline.
- Hair and clothes do not move. Hands do not cup.
