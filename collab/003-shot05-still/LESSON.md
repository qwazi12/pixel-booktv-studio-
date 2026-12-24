# Shot 05 · The lit window behind the runner

## Decide the values at 480 px

First put the figure in the value drawing. A single value for the whole silhouette would have missed the important change at the collar. The dark curls need a light behind them. A hand's width lower, the pale shoulders need shadow.

In `values.png` the four pencil values are 62, 125, 191 and 255. Use the darkest mass for the high sky, contact shadows and the shadow below the windows. Give most of the train and paving the next value. Let the wall and wet upper edges take the third. Save the white shapes for the coat, lit glass, lamps and their broken reflections.

Check the actual figure over the finished drawing in `mini.png`. At 9.3 s the window near x 1002 catches the head. Its sill cuts toward the shoulders. Keep the dark area below that sill continuous into the platform. Lower the reflection from that pair of windows so it doesn't join the pale leg. Other windows still need a long reflection to lead the eye north. Carry these decisions with the carriage. A dark patch pinned to the figure would travel across the doors.

The finished proof uses the character drawing unchanged. Under the opaque parts of the silhouette the median greys were as follows. The measurement uses the drawing and empty background before adding the shoe shadow.

| Rows | Figure | Place beneath |
| --- | ---: | ---: |
| 453–496, head | 90 | 225 |
| 524–701, coat and arms | 233 | 112 |
| 747–893, legs and shoes | 215 | 101 |

## Where a line earns its weight

- Start with support. Seat weight passes from the slat ends to a cleat and two trestles. Check an end view before adding grain. That view exposed a gap at the back support. Put the hardest dark against the paving and a softened, interrupted echo just below it.
- On a window draw the thickness of the rubber, then lose part of the inner lip in the light. Two seat corners, a pole and a ceiling strip are enough to locate the interior. Leave air between them. As distance increases, average several hatch strokes into a tone before the individual strokes become isolated dots.
- Give each material its own direction. Pull short groups down the plaster, across the length of a slat, diagonally along the body panels and almost flat across the ground. Break a long reflected light sideways at many heights. Keep the top of the lamp housing dark enough to say where the light comes from.
- A chip or a drip is most useful at a change of plane. On the curb let a few strokes turn over the rounded lip. From the platform the curb hides its own vertical face and most of the running gear. Preserve that overlap.
- Stop at the thumbnail. If another highlight connects the coat to the paving, take it out. If a distant detail competes with the nearest lamp, keep its value and lose its sharp edge.

## What is drawn and what is computed

`place.py` uses its own `Pencil` and `Layer` for the place. `draw_layers(cam, t)` returns an ordered mapping. Each value contains `.marks` (straight grey raster) and `.matte` (filled coverage), 1920 × 1080 unsigned bytes. Composite in order with ordinary source-over. The sky covers the page. All nine PNGs carry alpha. Projection uses the scene camera only. The code reads no reference pictures or layout render.

| Layer | Authored drawing | Computed placement and variation |
| --- | --- | --- |
| sky | Upper dark, sloping cloud banks, two ragged bands of tree crowns and low grass | Horizon from north direction, seeded crown sizes and grouped strokes |
| station | Six-metre plaster bay, cap, water stains, base course, recessed four-pane casement and projecting sill | Local metres mapped to the wall, alternating stain and glass drawings |
| platform | Joint fragments, chipped safety stripe, curb bevel and joints, puddle arcs, rail sections, sleepers, bolts and broken faces of stones | Camera projects the ground and rail runs. The drawn deck provides the occlusion matte |
| train | Rolled top and corner, hood and vents, side and end elevations, window interiors, door seals, grab irons, tail lamps, underframe and bogies | Scene.at('train', t) places the rear. Local drawings follow at 18.4 m intervals. Filtered copies of those drawings simplify the distant strokes |
| lamps | Folded hood, inset white underside, edge drops, post and foot | Project at the station lamp positions. Mask most of the housing out of its own glow |
| bench | Tilted slats, cleats, bolts, end grain, drops, wet highlights and trestles | Project each board and its grain at bench height. Both feet terminate at y = 0 |
| light | Placement and strength of pools, long broken light paths, sill shadow, contact darks and bench reflection | Project light sources and mirrored window heights. Disturb the image laterally and confine ground effects to exposed wet paving |
| rain-back | Short, fine slanted strokes in groups of different pressures | Seeded paths advance with time. The train, lamps, bench and deck mattes hold them out |
| rain-front | Longer tapered strokes, open rings and tiny impact crowns | Each drop has a speed and phase. Clip impacts to exposed paving |

The character proof uses the stable character module's parts, hem lifts and raster with the shot's projected joints and cloth timing. Add a small contact shadow and reflected shoe only in this proof. Insert the character between the two rain layers. The nine place layers remain empty of people.

## Checks and limits

Run `python3 place.py` here. The sheets show the station without the train, three views of the carriage and alternate views of the bench and lamp. `crops.png` contains unscaled cuts of the rear, bench, nearest light and curb. `motion.png` reads from top to bottom at 9.0, 9.5 and 10.5 seconds.

- North projects to (641.96, 469.19). The tread centre lines are at x 5.92 and 7.38 m. Wheel centres at −0.305 m with 0.305 m radius put the treads at rail height −0.61 m. The near bench foot lands between (523, 867) and (623, 860).
- The nearer tail lamp moves from x 1567 through 1528 to 1342 across the three motion samples. The second lamp enters as the end recedes. Only one is in frame at 9.3 s.
- The saved layers recomposed pixel for pixel. A second draw from the guide camera matched them. No back rain appeared over opaque train pixels. The art gate passed. The character raster and matte matched the shot proof independently.
- These checks cover stills from this fixed shot. They do not establish flicker-free playback. The weakest area is the far end of the train. The last windows merge into a regular row of light, with less variation than the near glass. The few visible rail and underframe marks also carry little information at thumbnail size.
