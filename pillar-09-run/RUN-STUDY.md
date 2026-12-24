# The run

The owner supplied two running references on 2026-12-24 and asked for the run to be rigged the way the walk was. They were studied for mechanics only. Nothing was traced and no reference image is kept here.

- Reference A: a side-view run in eight drawings.
- Reference B: SLYNYRD "163 Run", a six-drawing run from eight directions (five drawn, three mirrored).

## What was measured
Angles were read by eye from a grid laid over the drawings, so take them as accurate to about 5 degrees.

| | Reference A | Our run |
|---|---|---|
| Time for two steps | 0.58 s, eight drawings | 0.58 s, 14 frames at 24 a second |
| Body lean: land, down, pass, push | 21, 14, 12, 21 degrees | 20, 14, 12, 19 (man) |
| Rear upper arm | about level with the ground | up to 77 degrees back from straight down |
| Free knee, most bent | about 150 degrees | 125 (our joint limit is 135) |
| Raised thigh at push-off | 62 to 68 degrees | 62 |
| Rise and fall of the body | about 3 percent of height at the head | 2.7 percent at the hips |

Reference B holds each drawing 0.1 s, 0.60 s for two steps. From the front, the feet land near one line, the rear elbow points outward and the front hand comes toward the middle. The head is lowest just after landing.

## What changed against the old run
1. The lean grows into each reach and eases on landing. It used to stay almost constant.
2. The elbow drives far back and the arms meet at the sides halfway through each step.
3. The free foot folds tight under the hip; the rear foot kicks up to knee height.
4. The planted knee gives under the weight.
5. Shoulders and hips turn against each other, which is what makes the front and back views work.

## Files
- `cycle.py`: the rig and its checks. `Cycle(MAN).at(phase)` gives the joints. `vary=1` makes steps differ a little; the feet keep their marks.
- `examples.py`: sheets and videos.
- `sheets/`: eight keys, and eight directions for each character. Videos are not kept in the repository.

## Checked on the finished poses
Planted foot slide 0. No leg over-reach. Feet at most 0.12 units below the ground (the man is 96 tall). Both feet in the air 25 percent of the time.

## Falls short
- Checked as still frames, not watched at full speed.
- A planted ankle may bend 28 degrees; the general limit is 20. My choice, because a loaded ankle bends further.
- Speed is constant within a step.
- In the side-view video he catches up with her and they overlap in the last second.
- Straight, level running only: no start, stop or turn.
- The old bodies and heads are used. Codex and Dot are designing the new characters.
- Not yet used in The Last Train.
- Not approved by the owner.
