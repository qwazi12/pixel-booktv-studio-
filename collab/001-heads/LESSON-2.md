# Round 001 · Pencil and the turn

Run `python3 -B heads2.py` beside `heads.py`. The first sheet supplies the scale, guides, ear and neck strokes, mouth seams and bun. Both comparison rows use the same origin and scale.

## What changed and why

- **Crown and nape.** Keep a dark graphite base so the style reads at a distance. Group short hooks around unequal curl centres. Turn their axes around the skull and leave gaps between families. On pulled hair, start at the hairline, bow around the temple and return to the knot. Catch light with broken marks across a few neighbouring locks. Finish with loose tips across the silhouette.
- **Ear and beard.** Curve the sideburn around the ear root, then drop the strands toward the jaw. Let the moustache grow out from the centre toward each lip corner. Place its lower edge relative to the mouth so a smile keeps room to move. A few ends cross onto the skin.
- **Expression.** Build a broad brow root close to the lid with overlapping tapered strokes. Round the upper lid, break the lower arc and shorten the far lashes to clear the cheek. Lift the lip corners more than the centre.
- **Jaw and neck.** Press at the jaw turn, lift briefly on the cheek and follow through lightly under the chin. Let a second fine line run past the neck bend. Reserve hatching for the chin, nose and ear folds.

## Between keys

`Turn(woman, yaw).draw()` accepts level yaw from 0° to 90°. Match landmarks at 0°, 45° and 90°. Interpolate their positions and derive tangent handles from the adjacent points. Give projecting features an extra arc toward profile. Narrow the far lid, clip its iris to both lid and face, then cover the cheek with the nose. The 20° and 65° drawings use that same function without angle-specific repairs.

## Review limits

The beard still bunches near the mouth. A few curls repeat and the bun has a conspicuous seam. At 65° the far eye is cramped and the chin turns too sharply. Fine strokes can shift as visibility changes. Only held yaw views were inspected. Pitch and playback remain untested.
