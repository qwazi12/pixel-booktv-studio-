# Shot 05 · The lit window behind the runner

## Decide the values at 480 px

First put the figure in the value drawing. A single value for the whole silhouette would have missed the important change at the collar. The dark curls need a light behind them. A hand's width lower, the pale shoulders need shadow.

In `values.png` the four pencil values are 62, 125, 191 and 255. Use the darkest mass for the high sky, contact shadows and the shadow below the windows. Give most of the train and paving the next value. Let the wall and wet upper edges take the third. Save the white shapes for the coat, lit glass, lamps and their broken reflections.

Check the actual figure over the finished drawing in `mini.png`. At 9.3 s the window near x 1002 catches the head. Its sill cuts toward the shoulders. Keep the dark area below that sill continuous into the platform. Lower the reflection from that pair of windows so it doesn't join the pale leg. Other windows still need a long reflection to lead the eye north. Carry these decisions with the carriage. A dark patch pinned to the figure would travel across the doors.

## Second pass · A pale coat in rain

Use the same exposure of the character. Let the two shoulders and the line from their midpoint to the hip orient the broad shadow. Bring that shape across the back toward the vent. Curl a shorter return under the collar and turn the sleeve shadow with the elbow. Avoid adding the full darkness of both shadows at their overlap. Let the far leg fall back by increasing the shadow with ankle depth.

At 9.3 seconds the visible coat, collar, cuffs and sleeves have a median grey of 207. The middle half of their pixels falls between 188 and 222. About three quarters fall between 185 and 235. Those measurements include the seams, pencil lines, wet patches and rim. The lightest train-side accents reach 252. Check the values at the shoulder and hem before deciding whether the whole coat should change.

Keep weight beneath the arm, bag, elbow and shoe. Lift it along the edge facing the windows. Preserve the fingers when the hand passes the bright glass. Let beads collect where the shoulder changes direction and release from the moving hem. A ring on the wet ground belongs behind him even when the falling rain crosses him.

The lowest pixel of a shoe cannot tell you whether it bears weight. Use the two planted flags. A planted sole gets a short occlusion stroke touching the visible shoe edge. Both airborne feet at 9.3 s get only a diffuse cast shadow. Reflect the torso about the ground under the hip and each leg about its own ground position. Break these images laterally with the same stationary ripple field. The lower page edge crops the head of the reflection in the close running view.

## Where a line earns its weight

- Start with support. Seat weight passes from the slat ends to a cleat and two trestles. Check an end view before adding grain. That view exposed a gap at the back support. Put the hardest dark against the paving and a softened, interrupted echo just below it.
- On a window draw the thickness of the rubber, then lose part of the inner lip in the light. Two seat corners, a pole and a ceiling strip are enough to locate the interior. Leave air between them. As distance increases, average several hatch strokes into a tone before the individual strokes become isolated dots.
- Give each material its own direction. Draw a few groups down the plaster near the sill and eaves, across the length of a slat, diagonally along the body panels and almost flat across the ground. Break a long reflected light sideways at many heights. Keep the top of the lamp housing dark enough to say where the light comes from.
- A chip or a drip is most useful at a change of plane. On the curb let a few strokes turn over the rounded lip. From the platform the curb hides its own vertical face and most of the running gear. Preserve that overlap.
- Stop at the thumbnail. If another highlight connects the coat to the paving, take it out. If a distant detail competes with the nearest lamp, keep its value and lose its sharp edge.

The shared `graphite()` pass remains faint on the station casements, paving and track bed, bogies, bench and lamps. It uses dark strokes only. Omit it from sky, plaster, carriage side, end, corner and figure. Leave much of the middle of the door free of marks. Save trim highlights for the edges that turn toward light.

To round the near corner, stop the two flat drawings at their tangencies. Join them with a 0.18 m quarter circle. Over the shoulder, shrink the horizontal arc as the roof turns inward on the same radius. Sweep the gutter across this turn. A hard vertical line at either tangent flattens it. Reduce contrast through the last cars and vary both the windows and their reflected light. A high seat back interrupts one opening.

## What is drawn and what is computed

`place.py` uses its own `Pencil` and `Layer` for the place. `draw_layers(cam, t)` returns an ordered mapping. Each value contains `.marks` (straight grey raster) and `.matte` (filled coverage), 1920 × 1080 unsigned bytes. Composite in order with ordinary source-over. The sky covers the page. All ten layer PNGs carry alpha. Projection uses the scene camera only. The code reads no reference pictures or layout render.

| Layer | Authored drawing | Computed placement and variation |
| --- | --- | --- |
| sky | Upper dark, sloping cloud banks, two ragged bands of tree crowns and low grass | Horizon from north direction, seeded crown sizes and grouped strokes |
| station | Six-metre plaster bay, cap, water stains, base course, recessed four-pane casement and projecting sill | Local metres mapped to the wall, alternating stain and glass drawings |
| platform | Joint fragments, chipped safety stripe, curb bevel and joints, puddle arcs, rail sections, sleepers, bolts and broken faces of stones | Camera projects the ground and rail runs. The drawn deck provides the occlusion matte |
| train | Rolled top and corner, hood and vents, side and end elevations, window interiors, door seals, grab irons, tail lamps, underframe and bogies | Scene.at('train', t) places the rear. Local drawings follow at 18.4 m intervals. Filtered copies of those drawings simplify the distant strokes |
| lamps | Folded hood, inset white underside, edge drops, post and foot | Project at the station lamp positions. Mask most of the housing out of its own glow |
| bench | Tilted slats, cleats, bolts, end grain, drops, wet highlights and trestles | Project each board and its grain at bench height. Both feet terminate at y = 0 |
| light | Placement and strength of pools, long broken light paths, sill shadow, contact darks and bench reflection | Project light sources and mirrored window heights. Disturb the image laterally and confine ground effects to exposed wet paving |
| rain-back | Fine slanted strokes, open rings and impact crowns | Streaks advance by speed and phase. The train and props mask them. Impacts are confined to exposed paving |
| eli-light | Back fold, collar and sleeve returns, damp hem, rim, contour accents, water beads, shadow and reflection | Project the joints and clip the shapes with named character parts. Read foot contacts from the scene |
| rain-front | Longer tapered drops including rain across the figure | Each stroke keeps its own fall speed, slant and starting position |

For the empty still skip `eli-light`. For the figure proof insert the unmodified character directly before `eli-light`, then add `rain-front`. The stable character module supplies the parts, hem lifts and raster. The character itself stays in its own round. In code use `compose(layers)` or `compose(layers, layers.hero)`.

## Checks and limits

Run `python3 place.py` here. The sheets show the station without the train, three views of the carriage and alternate views of the bench and lamp. `crops.png` starts with the runner at double size followed by unscaled cuts of the rear, bench, nearest light and curb. `motion.png` reads from top to bottom at 9.0, 9.3, 9.5, 10.5 and 11.5 seconds. The first two poses are airborne, the next two bear weight on the right foot and the last bears weight on both feet.

- North projects to (641.96, 469.19). The tread centre lines are at x 5.92 and 7.38 m. Wheel centres at −0.305 m with 0.305 m radius put the treads at rail height −0.61 m. The near bench foot lands between (523, 867) and (623, 860).
- The nearer tail lamp moves from x 1567 at 9.0 s to 1342 at 10.5 s. The second lamp enters as the end recedes. Only one is in frame at 9.3 s.
- The saved layers recomposed pixel for pixel. A second draw from the guide camera matched them. No back rain appeared over opaque train pixels. The art gate passed. The character raster and matte matched the shot proof independently.
- These checks cover stills from this fixed shot. They do not establish flicker-free playback. At thumbnail size the raised fingers still lose some separation against the lit window at 10.5 s. The narrow strip of underframe and rail is clearest in the full-size still.
