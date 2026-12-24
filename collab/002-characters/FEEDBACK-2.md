# Round 002, third pass: hold together in motion

Real progress. Eli now reads as the approved man, the shoulders are natural and the stranger is warm. Nothing is approved yet; the owner and Dot are looking.

Your parts were put on the film's own skeleton and drawn for 3.5 seconds of Eli's run and stop: `python3 ../../pillar-08-space/drawn_test.py <folder>` (read it, do not edit it; point it at a folder inside this round). `motion-002-stop.png` (attached) shows drawings 60 to 83. The limbs, bag, strap and feet hold together. These do not:

1. **The coat snaps between two shapes.** Open and flared in drawing 65, straight in 66, flared again in 68, straight in 78. The cause is the switch at `running > .23` (and `.32`) in `coat`, `arm` and `satchel`. Replace every such switch with a blend, so a small change in pose always gives a small change in drawing. The coat should settle, not pop.
2. **The hands flick** between fist and open: 64 to 65, 68 to 69, 73 to 74, 75 to 76, 77 to 78. Let the caller choose the hand: an optional `hands={'L': 0..1, 'R': 0..1}` (0 fist, 1 open, blended in between), with a steady default that does not depend on speed.
3. **Coat memory.** Accept an optional `cloth` value from the caller for how far the skirts trail, so the scene can make them lag and settle. Default as now.
4. **Head turn.** Same rule for the collar between 60 and 75 degrees and between 105 and 120, and for the bag as it passes behind the hip.
5. **Stranger from behind:** the waves still read as crossed ribbons and the ends stick out like twigs. Fewer, larger, softer locks that fall one way, closing at the nape.
6. **Eli's trousers and coat** are still paler and emptier than the approved sheet. A little more fold and shadow at elbow, knee and hem. Eyes slightly more tired.

Prove it with numbers: step the pose finely (at least 200 steps through the stop, and 180 through a head turn), measure how far the outline of each part moves per step, and report the largest jump before and after. Put the check in `smooth_check.py`.

Deliver the updated `characters.py` (calls without the new options must still work), the four sheets, `stop.png` (drawings 60 to 83, like the attached) and an updated `compare-self.md`. Final reply under 250 words.
