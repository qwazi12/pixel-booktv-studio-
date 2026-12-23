# Pillar 02 — Camera, composition and storyboard (step 0.3)

Eight reference sheets from the owner. Third-party teaching material: used for principles, not stored here, not copied.
Items marked (ours) are our own additions or choices, not from the sheets.

## 1. Shot sizes: how close

| Code | Shot | In frame | Use it to |
|---|---|---|---|
| EST | Establishing | The place; people tiny | Say where we are |
| WS / FS | Wide / full | Whole body and ground | Show action, walking, distance |
| MS | Medium | About the hips or waist up | Show gesture and conversation |
| CU | Close | Head and shoulders | Show a reaction |
| ECU | Extreme close | Face or one detail | Show the most important moment only |

Framing types that combine with a size: two-shot (2S), over the shoulder (OTS), point of view (POV).

## 2. Angles: what the viewer feels

| Angle | Effect |
|---|---|
| Eye level | Neutral |
| Low, looking up | Strong, threatening |
| High, looking down | Small, powerless |
| Bird's view | Isolated, or shows the layout |
| Dutch (tilted) | Speed, unease |

Ground rule (ours, standard perspective): on flat ground the horizon sits at camera height. At eye level it crosses every
standing person of the same height at the eyes, however far away. For any figure:

    feet below horizon / figure height on screen = camera height / real height

For our man, eye level is about 0.93 of his height. Use this to place people at different depths without floating.

## 3. Camera moves

| Move | What happens | In our flat, layered style (ours) |
|---|---|---|
| Static | Nothing moves | Ready |
| Sideways follow | Camera travels with the character | Ready: used in the walk and run tests |
| Pan with layers | Near layers slide faster than far ones | Simple: needs layered backgrounds |
| Tilt / pedestal | View moves up or down | Simple: needs a tall background |
| Push in / pull out | Subject grows or shrinks | Possible: scale in steps, or redraw larger |
| Zoom | Same as above, without depth change | Possible, same limits |
| Roll | Frame rotates | Hard: rotation breaks pixel edges |
| Arc / boom | Camera travels round or over the subject | Hard: needs new drawings of everything |

Meaning, from the sheets: push in for rising intensity, pull out for shock or isolation. Every move needs a reason (ours).

## 4. Screen direction

- In a conversation, A stays on screen left looking right; B stays on screen right looking left, from every angle.
- Keep the camera on one side of the line between them.
- Travel direction stays the same from shot to shot too, unless we show the turn (ours).

## 5. Composition

- Thirds: put faces and key objects near the crossing points, not always dead centre.
- Triangles link three points of interest. Diagonals add energy.
- Lead the eye with walls, floors and doorways that point at the subject.
- Vary head heights and distances: near, middle and far instead of a row.
- Put tension in the pose: lean and tilt, instead of two upright figures.
- Clear layers: foreground, character, background.

## 6. From story to storyboard

1. Break the script into key moments.
2. Choose shot, angle and move for each moment.
3. Draw simple sketches; clarity over finish.
4. Add action, dialogue, sound and camera notes.
5. Review: does the story read without explanation?

Labels: a new shot number at every cut; panel numbers count the key poses inside that shot and restart at 1. Keep
important things inside the safe area. Arrows show movement of characters and camera.

### Shot card (our format)

    Shot:         Panel:   of        Background:
    Story point:  the one thing the viewer must understand
    Size / angle / move:
    Screen direction:  who is left, who is right, which way they travel
    Action:       start pose, action pose, end pose
    Movement:     walk / run / other, and its mood
    Dialogue / sound:
    Length in seconds:

"Movement" is there because the owner wants the run to depend on the scene.

## 7. Where the sheets disagree, and what we use

| Conflict | Our rule |
|---|---|
| "Truck in" means moving closer on one sheet; "trucking" means moving sideways on another | Say "push in / pull out" and "sideways follow" |
| One sheet says one shot per panel; another uses several panels per shot | Several panels allowed, one per key pose |
| "Scene" means a single shot on one sheet and a whole event in live action | "Shot" is between two cuts; "scene" is one place and time |
| "Action shot" listed as a shot size | It is not a size. Name the size and describe the action |

## 8. Left out, or used with care

- "Flat is wrong": not always. A flat, still frame can be calm, lonely or funny. Use it on purpose.
- Golden spiral: hard to apply with any precision. Thirds and triangles do the job.
- Dutch angles, fisheye-style distortion and rotating moves: rare, and costly in pixel art.
- The drawing styles and characters on the sheets.

## 9. What our studio needs because of this

- Close shots: our heads are only about 13 pixels tall, so CU and ECU need separate, larger face drawings.
- Low and high angles: we have front, three-quarter, side and back views only. Each strong angle is new artwork.
- Over the shoulder: needs a large foreground back-of-head drawing.
- Layered backgrounds, so that sideways moves have depth.

## 10. Examples, drawn with our own characters

Run `python3 examples.py out`. `camera.py` holds the camera, the larger faces and a small test street.

| File | Shows |
|---|---|
| `sheets/01-shot-sizes.png` | One moment at six distances |
| `sheets/02-camera-height.png` | Low, eye-level and high cameras with the horizon marked |
| `sheets/03-staging.png` | Row against depth, flat on purpose, right and wrong screen direction |
| `sheets/04-storyboard.png` | "The Scarf": six shots with size, move, action and movement |
| `out/05-the-scarf.mp4` (not in git) | The same six shots in motion, 11.75 s, silent |

Built now: larger front and side faces for both characters with simple gaze, brow and smile; a layered street.
Provisional choices (ours): 320 x 180 native frame, 24 fps, the street, the story.
Still missing: over the shoulder, true low and high angle drawings (figures are not foreshortened), hands that grip,
stops and turns, larger three-quarter and back faces.
