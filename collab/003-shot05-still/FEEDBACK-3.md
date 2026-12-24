# Third pass: pencil tone instead of smooth shading

Eli now belongs to the scene: wet cloth, shadow shape, contour weight, rain in front, reflection. The sky, the quiet plaster and the far windows are also better. **Keep all of that, and the composition, camera and values.**

One problem remains, plus four small faults.

## 1. The tone is now airbrushed (main point)
Removing the filter texture left smooth digital gradients: the train's sides, its end wall, the round corner, the plaster near the lamps and the window glow. Smooth shading on a perspective box reads as a 3D render, which is exactly what the owner rejected. The filter look was wrong in one direction; this is wrong in the other.

Build tone the way a pencil does:
- Start each surface from paper or one flat, light wash, not a gradient.
- Darken by laying strokes: long, parallel, slightly curved families with visible direction, then a second family over the darkest part only. Groups have ragged ends and leave slits of the lighter tone between them.
- Steps of three or four values with drawn edges, not a continuous ramp. The change from light to dark on the train side should be visible as strokes thinning out toward the windows.
- Glow round lamps and windows is untouched lighter surface with strokes stopping short of it, plus a very small soft halo at most.
- Strokes follow the form: along the car on its side, down on the end wall, round the corner on the pillar.
- Do not cover everything. The door panels, middle of the end wall and most plaster can stay a flat light tone.
- No random paired light and dark strokes, no all-over texture. Every family has a reason and a place in the code.
Test: at 1:1, any 200 x 200 crop of a shaded area shows pencil strokes making the tone; at 480 px it reads as the same big values as now.

## 2. The round corner
The pillar is right in idea, but there are vertical cuts where it meets the side and the end, and the gutter lines break as they cross. Lines must run round it without a step. The small dark wedge on the roof corner is a leftover; resolve it.

## 3. Eli's outer edge
At 2:1 his outline has stair-steps on the lit side and along the coat hem. Draw `eli-light` at a higher resolution and reduce it.

## 4. Rain on his shoulders
The row of white ticks looks like fur. Use fewer, uneven, at different heights, with some gaps.

## 5. The bench
It is good. Reduce the black shadow on the ground to pencil tone.

## Write as before
Same files, plus `tone.png`: five 1:1 crops, 400 x 400, of the train side under the windows, the end wall, the corner pillar, the plaster by the nearest lamp and the paving. `art_gate.py place.py` must pass. In your reply list every place that still uses a smooth gradient or blur and why. Name what still looks weakest.
