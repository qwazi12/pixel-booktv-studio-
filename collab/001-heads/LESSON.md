# 001 · Drawing a level turn

## Place the cross first

1. Cross the cranial ball with a level eye line and a curved centre line. On the turned man the centre reaches x = 60 at the eyes and returns to 53 at the chin. This sets the space for the far eye.
2. Hang the jaw from the ear root just below the eyes. Give the man a steep drop and long shelf under the beard. Turn the woman's cheek inward earlier. Flatten the chin so the diagonals never meet at a point.
3. Check the neck against the bare jaw. Set the near lid, nose base and mouth seam. Fit the far lid between bridge and cheek.
4. Add the dark shapes. At thumbnail size, cover the features and check whether the hair still describes the turn.

## Proportions in these drawings

H is 300 drawing units from the main crown to chin. Measure down from the crown. The front bun rises another 0.21 H. The shared guides are at 0.497 H for eyes, 0.673 for nose base, 0.773 for mouth and 1.000 for chin. Let mouth corners lift a few units.

| Front span ÷ H | Man | Woman |
|---|---:|---:|
| Hair excluding bun | 0.728 | 0.754 |
| Face across jaw path, excluding ears | 0.613 | 0.563 |
| Upper lid including lash | 0.163 | 0.183 |
| Mouth seam | 0.260 | 0.207 |

## Where the pen bears down

- **Eyes.** Let the top lid cover the iris. Leave a fine, incomplete lower arc and one pin of white. In profile, draw a wedge with a narrow iris tucked under its forward end. Keep the nose clear of the lid.
- **Weight.** Press to 2–3 units at overlaps and jaw turns. Ease down to 1–1.6 on the ear fold, lip and tendons, then lift almost to zero. Give the brow a broad root and draw the tail in one sweep.
- **Hair.** Use uneven groups of curls on the silhouette. Cut short hooks into the black. Pull longer cuts toward the bun and wrap a second set around the knot. Keep the beard connected through the sideburn and cut one white opening around the lips.

## Carry it into the rig

The existing solid is useful for pose. Depth and region changes decide where contours appear. They can't tell where a lower lid should lift or a cheek line should stop. The hair routine omits the fill. The front eye patch narrows against the relief while the lid line is clipped separately, so the two can part in profile. Keep the pivot and jaw hinge. Use projected landmarks to place authored strokes.

Call `build_heads()` for two rows of part dictionaries. L and R follow the front drawing on the page. Each part has a local frame. The SVG shows pressure outlines and keeps their editable centre lines hidden inside the same groups.

Use front, three-quarter and profile as keys. Match corners, iris centre, ear root and jaw angle first. Interpolate handles relative to those points. At three-quarter the far lid spans 60% of the near one on the man and 58% on the woman. Hide the far eye as the bridge overtakes it. Switch to the profile wedge and move the nose edge onto the silhouette. Check the intervening poses for sliding pupils and popping hair.

## Still weak

The curls repeat too regularly. The beard looks sculpted. The woman's far lashes almost meet her cheek contour. The ink is smoother than the target. The turn between keys remains untested.
