# Round 003: one finished pencil still of shot 05

This is a new conversation. You are drawing the place, not the people: station, platform, train, bench, lamps, rain and light, at one moment of the film. The character Eli is being drawn in another round (`../002-characters/`); do not edit that folder.

## Why
The film's backgrounds so far are automatic outlines of layout boxes. The owner rejected that: it looks like a 3D wireframe. This is a 2D hand-drawn pencil film. The layout may tell you where things are. It may never supply a visible mark.

## The moment
9.3 s into the film. Night, heavy rain. The last train is pulling away to the north and Eli is running after it, almost level with the bench. The feeling is: he is too late, and the place is big, wet and empty.

## References, for drawing direction only
- `station-02B.png`: the look we want for place, wet platform, lamp light, night sky. Best guide to finish and tone.
- `train-03B.png`: the train's design. Two paired windows, double doors, end door, end windows, round tail lamps, bogies, rounded corners, roof units.
- `props-04B.png`: bench, lamp, curb, rail construction.
- `line-style.jpg`: quality of drawing we aim for. Learn how it groups detail and leaves rest areas. Take nothing from its content.
Never trace, sample or extract from them. Their perspective and any printed dimensions are not reliable; `guide.json` is.

## Construction, hidden
- `guide.json`: camera (with the projection formula), every object's boxes in metres and where corners land on the 1920x1080 page, the ground areas, states and Eli's joints. North vanishing point is (642, 469).
- `guide.png`: the same as a labelled diagram, so you can see the staging. Its look is what we are leaving behind.
- `../../pillar-08-space/space.py` and `proxy.py` hold the scene and camera. You may import `Scene`, and `proxy.View` for its camera projection. You may not call `proxy.render`, use its picture, depth edges or face edges, or loop over the guide's boxes and outline them. Every visible contour is one you chose and authored.
- Rails, train and platform all run north. Wheels stand on the rails. The train is on the right, its rear end nearest to us.

## What to draw, as separate layers in this order from back to front
1. `sky`: night, uneven, darker at the top, faint cloud. Distant tree line at the end of the platform.
2. `station`: wall with stained plaster, base course, roof edge, recessed windows with sills and rain-dark glass.
3. `platform`: wet paving, joints that break and vary, safety line, curb with thickness, a puddle or two, ballast, rails and sleepers where visible at lower right.
4. `train`: body with rounded corners, roof units, double doors, windows showing a lit interior (this is the last warm place and it is leaving), rear door, tail lamps, underframe and wheels where the gap shows them. Later carriages simplify with distance.
5. `lamps` and `bench`: two layers. Slats, bolts, end grain, wet top edge, contact shadow.
6. `light`: pools and long vertical reflections of the lamps and train windows on the wet ground, and cast shadows. A separate tonal layer.
7. `rain-back` and `rain-front`: varied weight, length and spacing with a shared slant, splashes and rings on the ground, light rain near lamps. Rain behind the train is hidden by it.

## Values decide whether this works
- Plan three or four big value groups first, as a small thumbnail, before any detail. Save that thumbnail.
- Eli wears a dark coat and stands in front of the train at about x 920 to 1110, y 440 to 900. Keep the train and ground around him clearly lighter than him, so he reads in half a second at 480 px wide.
- Everything leads toward the receding train and the empty north end.
- White paper shows through as lamp light, lit windows and wet reflections. Pure neutral grey, no colour, no paper tint.

## Drawing
- Contours with varying pressure: heavier near us, in shadow and at contact; broken or lost where light eats them. No uniform line round every edge.
- Tone comes from pencil strokes that follow the form (down the wall, along the train, across the paving), in overlapping groups, not one texture laid over everything.
- Detail gathers near the train's rear, the bench and the nearest lamp; let the far wall and sky rest.
- Slight wobble and overshoot, but perspective must hold.

## Code and API
Write `place.py`. Reuse `Mark`, `Part`, `curve` and `raster` from `../002-characters/characters.py` by importing them if they suit, or write your own; say which.
- `draw_layers(cam, t)` returns an ordered dict: layer name to its marks plus a filled matte, from `cam` (eye, right, up, forward, k) and time `t`.
- Author the train and station in their own flat measurements (metres along the side, metres up), then project your strokes through the camera. That way the same drawing holds as the train moves away. The train's position must come from `Scene.at('train', t)`.
- Strokes keep their identity from frame to frame: same seed per stroke, no flicker when only `t` changes.
- `python3 place.py` writes `still.png` (1920x1080, neutral grey, no Eli), `layers/<name>.png` with transparency, `values.png` (thumbnail), `sheet-station.png`, `sheet-train.png` (side, rear, three-quarter) and `sheet-props.png`.
- Also write `still-with-eli.png`, compositing Eli from `../002-characters/characters.py` over the train as `person()` in `../../pillar-08-space/shot_proof.py` does. If that file is changing while you work, use its last working state and say so.

## Look, then correct
Open `still.png` at full size, at 480 px wide, and cropped at 1:1 on the train rear, bench, nearest lamp and curb. Correct and look again until you would put it next to `station-02B.png`. Also render t = 9.0, 9.5 and 10.5 to `motion.png` and check that the train drawing recedes without breaking.

## Pass or fail
1. It reads as a pencil illustration, not an outlined 3D model.
2. Eli reads at 480 px wide.
3. Train, rails and platform share the north vanishing point; wheels meet rails; the bench stands on the ground.
4. No visible mark comes from the proxy. List for each layer what was computed and what you authored.
5. Pure neutral grey, pure white paper available.

Finish with `LESSON.md`: how you decided values, where to put detail and where to stop. In your reply, name what still looks weakest.
