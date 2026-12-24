# Round 001, third pass: fix what still fails

The second pass is a clear step forward. The owner asked you to fix the heads; nothing is approved yet. Keep the construction, identity, brows and the turn method. Attached: `before-after.png`, `turn2.png`, `portraits.png`, `head-angles.png`.

Work only inside this project. Everything you need is here.

## Must fix
1. Hair still sits on a flat, nearly solid fill, worst on the man in side view. Let the mass come from the strokes: dark at the nape, behind the ear and under overlaps, opening to paper where light lands. No flat grey fill visible between curls. Curls unequal in size and direction, with quiet areas. No uniform noise.
2. The white opening around the man's mouth looks stamped. Join lip contour, moustache, beard edge and jaw as one connected form that changes with the angle. Let the beard thin out toward the lip with a few strokes.
3. The far eye at 65 degrees is squeezed on the face edge. Foreshorten it as a lid wrapped round the eyeball, or let the nose bridge hide it. Check 55, 60, 65, 70 and 75 degrees.
4. The woman's chin is too long and sharp in side view, and the chin turns too sharply at 65. Shorten and round it; keep forehead, nose, lip and chin relationships matched across all angles. Check neck length for both at matched scale.
5. The woman's eyes: keep lid volume and warmth, clear lashes from the far cheek, no enlarged eyes.

## Should fix
6. The bun has a hard seam where it meets the head. Wrap strands into the knot.
7. Line weight: heavier at overlaps, jaw and neck; lighter on open cheek.

## Prove it
- Turn: 0 to 90 degrees in 5 degree steps, both characters, computed with no hand patches.
- Pitch: looking up and down about 20 degrees, front and three-quarter, both characters.
- `turn3.mp4` at 24 fps: each head turning front to side and back in about 4 seconds, made only from your drawing function. Look at consecutive frames for popping strokes; keep each strand attached to the head so it does not flicker. No crossfades.
- Test SVG group toggling and white occlusion on a grey background.

## Leave in this folder, without overwriting earlier passes
`heads3.py`, `heads3.png` (same 2 by 3 layout), `turn3.png`, `pitch3.png`, `turn3.mp4`, `heads3.svg`, `passes3.png` (real construction, rough, clean), `before-after3.png` (second and third pass at the same scale), `LESSON-3.md` of at most one page including what still fails.

No headband. Compare with the references and correct at least three times. Final reply under 200 words.
