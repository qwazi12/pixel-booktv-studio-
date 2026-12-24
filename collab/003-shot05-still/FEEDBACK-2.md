# Second pass: put him in the rain, and let the page breathe

The place is a very large step forward. Night, wet ground, lit windows, bench and depth all work, the train recedes correctly, and it no longer looks like boxes. Keep the composition, camera, values and layer structure. Four things to fix, in this order.

## 1. Eli does not belong to the place yet (most important)
He is flat, thin-lined and dry, so he looks like a paper cut-out laid on top.
- Add a new authored layer, `eli-light`, drawn for this shot and tied to his joints so it follows him from frame to frame. His design and `../002-characters/characters.py` stay unchanged.
- Light: the train windows are on his right and slightly behind the head, the platform lamps ahead and to his left. Decide a simple plan: a lit edge on the window side, a grouped mid-grey shadow over the back of the coat, under the raised arm, under the collar, inside the split of the hem and down the far leg. Two or three shapes, following the form. Aim for the coat to read as pale cloth at night, roughly 185 to 235, with near-white only on the lit edges.
- Give his outer contour the same weight and pressure as the bench: heavier under the arm, hem, bag and shoe; lost where the light hits.
- Wet: darker shoulders and hem, a few drops leaving the hem and heel, rain breaking on his shoulders, rain in front of him.
- Ground: at 9.3 s neither foot is planted, so replace the dark spot under the shoe. Draw a soft broken reflection of his whole figure in the wet paving below him, plus a faint cast shadow away from the windows. When a foot is planted the shadow must meet it. Take contact from `Scene.actors['eli'].body(t)['plantedL'/'plantedR']`.

## 2. Too much equal texture
Sky, train side, end wall and plaster all carry the same short slanted hatch at the same strength, and it is made mostly by one routine, `graphite()`. At full size it looks like an embossing filter. The owner does not want a filter look.
- Leave real quiet areas: most of the plaster, the middle of the train's end wall, large parts of the sky.
- Where tone is needed, use fewer, longer, deliberate strokes grouped by form, authored per surface. Limit `graphite()` to a faint base, or replace it.
- No light and dark pair along a stroke; that is what looks embossed. Same for the wobbling white line beside every dark window and door edge: keep it on one or two sides only, where light would catch it.

## 3. The train's near corner
The design has a clearly rounded vertical corner and roof shoulder. Ours is still a sharp fold with a white line. Turn the form with tone over a real radius of about 0.18 m, on both the side and the end.

## 4. The far end
Vary the far windows: a few dimmer, one dark, one with a figure's shape or a seat back. Lose the edges of the last carriage in rain.

## Write as before
All files in the first request, plus:
- `crops.png` with Eli at 2:1 as the first crop.
- `motion.png` including Eli at 9.0, 9.3, 9.5, 10.5 and 11.5 s.
- In your reply: the grey range of his coat, which surfaces still use `graphite()`, and what still looks weakest.
- `art_gate.py place.py` must pass.
