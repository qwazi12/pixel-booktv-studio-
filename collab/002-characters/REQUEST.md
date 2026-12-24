# Round 002: draw Eli and the stranger

The owner has approved the look of both characters. Six concept sheets by Dot are attached. **The people on those sheets are who you are drawing.** Do not invent new ones. The sheets are direction only: no tracing, no copied pixels, no paths taken from the files. Every line is drawn by your own code.

The last two heads (round 001) are not these people. Do not reuse them. Reuse the lessons.

## Who they are
**Eli** (sheet 1 decides; 2, 3, 4 support). 1.80 m. Black man, early thirties, slim and athletic. Short clustered curls, clean-shaven, kind tired eyes, clear nose and jaw. Long open raincoat with wide lapels and three buttons, sweater with a ribbed neck, straight trousers, lace-up shoes. **The bag strap always runs from his own right shoulder to a bag at his own left hip.** Sheet 4's running drawing loses the bag and flares the coat too far: both are mistakes, ignore them.

**The stranger** (sheet 6 decides; 7 supports). 1.64 m. Woman of about sixty, short swept silver waves, hooded warm eyes, soft cheeks, a few natural age lines. Knee-length coat with a round collar, belt and cuffs, ankle trousers, flat shoes. No headband, no bag. The umbrella is always in her own left hand until she gives it away. The resting pose on sheet 7 forgets it: ignore that.

## Sizes, in metres, joint to joint
| | Eli | Stranger |
|---|---|---|
| Height | 1.80 | 1.64 |
| Shoulder joint above ground | 1.46 | 1.33 |
| Between shoulder joints | 0.41 | 0.38 |
| Hip above ground | 0.95 | 0.87 |
| Thigh, shin | 0.44, 0.44 | 0.40, 0.40 |
| Upper arm, forearm | 0.31, 0.33 | 0.28, 0.30 |

These are the scene's working sizes. If the approved look needs different ones, say so with numbers; do not quietly change them.

## This pass
1. `characters.py`: both people built from separate parts: head, hair, brows, eyes, nose, mouth, ears, neck, collar, coat body, coat skirts, sleeves, cuffs, sweater, hands, trousers, shoes, bag and strap, belt. Each part has a name, a draw order and a joint it follows.
2. The parts must be able to follow a moving body. One function takes joint positions in metres and a camera direction and returns the drawn parts in order. Use the joint names returned by `Actor.body()` in `../../pillar-08-space/space.py` (`hip, neck, head, shL, elL, handL, hipL, kneeL, ankL, toeL, heelL`, the same with `R`, and the directions `r, f, hr, hu, hf`). Do not edit that file.
3. `turnaround.png`: both people standing, front, three-quarter, side, back three-quarter and back, on one ground line at one scale.
4. `heads.png`: both heads large, same five angles, plus looking down and up.
5. `moving.png`: proof that the parts follow joints. Eli at four moments of the run from `../../pillar-09-run/cycle.py`, side view and from behind. Keep the coat's trailing modest.
6. `LESSON.md`: the rules you used, and what still looks wrong.

Hands holding the umbrella, facial expressions and sitting come in the next pass.

## What went wrong last time
- Chin too long and pointed from the side; jaw flat when looking up.
- Mouth and features too symmetrical. Far eye vanished too early in the turn.
- Hair was a dense mass of small highlights. Use a few large shapes, with a small number of deliberate lines inside.
- Hair joins left a visible seam.

## Look
Pencil on **pure white**, neutral greys only: red, green and blue equal in every pixel. No paper colour or texture. Heavier line on outer edges and overlaps, lighter inside. A little hatching for shadow, as on the sheets.

Work at least three passes: render, compare each view with the attached sheet, write down what is wrong, fix it. Keep an image of each pass. `../RULES.md` applies: write only in this folder, do not commit. Nothing is approved until the owner says so. Final reply under 250 words.
