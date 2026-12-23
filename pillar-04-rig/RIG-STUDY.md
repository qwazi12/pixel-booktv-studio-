# Step 0.5: skeleton, joints and limits
Source: five reference sheets from the owner (two bone-naming charts, joint axes, range of motion, a glowing angle poster). Used for principles; none is stored here.

## What we keep
1. **One root: the hips.** Everything hangs from it: spine to neck and head, shoulders to hands, hips to toes. Move a parent and its children follow.
2. **One naming scheme:** `hips, spine1, spine2, spine3, neck, head, shoulder, upper_arm, forearm, hand, thigh, shin, foot, toe`, ending in `.R` or `.L`. Right and left are always the character's own.
3. **Three turns per joint:** bend, side, twist. Elbows bend and twist; knees only bend.
4. **Every joint has limits,** and the rig refuses to pass them.

| Joint | Bend | Side | Twist |
|---|---|---|---|
| Neck | -45 to 45 | -45 to 45 | -70 to 70 |
| Spine (shared by 3 bones) | -30 to 90 | -30 to 30 | -30 to 30 |
| Shoulder | -60 to 180 | -30 to 180 | -80 to 70 |
| Elbow | 0 to 145 | none | -80 to 80 |
| Wrist | -70 to 80 | -30 to 20 | none |
| Hip | -30 to 120 | -30 to 40 | -40 to 50 |
| Knee | 0 to 135 | none | none |
| Ankle | -50 to 20 | -20 to 30 | none |

Degrees from standing with arms down. These are ends of the range; everyday acting should stay well inside them.

## Corrected or left out
- **The glowing angle poster is not used.** Its numbers contradict each other (350, 340, 187 and 152.5 degrees) and some labels are not words.
- **Range chart:** it labels the backward spine bend 90 degrees while drawing about 30; we use 30. It gives the shoulder 80 backward; we use 60. It gives 90 for raising the arm sideways; we use 180. Wrist bend has no readable number; we use 80 and 70. These replacements are usual textbook values from general knowledge, not from the sheets.

## Our own rules, from testing
1. **Feet first.** Fix the feet, place the hips, then solve the legs. Feet cannot slide.
2. **Keep the weight over the feet.** Body weight is estimated from rounded shares per body part.
3. **To reach the ground,** put one foot back and let its heel lift. A flat-footed squat only just balances.

## What is built
- `rig.py`: skeleton in three dimensions, limits, planted feet, balance, and a test for existing drawings.
- `examples.py`: skeleton sheet, range-of-motion sheet, six checked poses, a 3.9 s full-body pickup.

## Checked
- All six poses and all 47 pickup drawings: inside limits. Weight over the feet throughout (sitting is held by the seat). Foot slide 0.
- A knee asked to bend 40 degrees backward is held at 0.
- **Walk:** the woman is inside limits; the man's ankle is 2 degrees over in drawings 1 and 5.
- **Run: fails at the ankle.** Drawings 2 and 6 bend it to 38 degrees against a limit of 20, and the raised foot reaches 26. Not changed; needs the owner's decision.

## Gaps
- The skeleton turns to any angle, but the pencil body is drawn from rig poses in side view only.
- The side view uses bend only; twist and sideways lean do not show in the drawing yet.
- Toes do not bend, so the back toe dips slightly under the ground in the low reach.
- The walk and run still use their own pose tables, not the rig.
