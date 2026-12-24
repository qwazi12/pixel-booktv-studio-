# Shot 05 · The lit window behind the runner

## Decide the values at 480 px

First put the figure in the value drawing. A single value for the whole silhouette would have missed the important change at the collar. The dark curls need a light behind them. A hand's width lower, the pale shoulders need shadow.

In `values.png` the four pencil values are 62, 125, 191 and 255. Use the darkest mass for the high sky, contact shadows and the shadow below the windows. Give most of the train and paving the next value. Let the wall and wet upper edges take the third. Save the white shapes for the pale figure, the platform lamps and a single ceiling light through the nearest window. Break their reflections into smaller, darker shapes.

Check the actual figure over the finished drawing in `mini.png`. At 9.3 s the window near x 1002 catches the head. Its sill cuts toward the shoulders. Keep the dark area below that sill continuous into the platform. Lower the reflection from that pair of windows so it doesn't join the pale leg. Other windows still need a long reflection to lead the eye north. Carry these decisions with the carriage. A dark patch pinned to the figure would travel across the doors.

## Second pass · A pale coat in rain

Use the same exposure of the character. Let the two shoulders and the line from their midpoint to the hip orient the broad shadow. Bring that shape across the back toward the vent. Curl a shorter return under the collar and turn the sleeve shadow with the elbow. Avoid adding the full darkness of both shadows at their overlap. Let the far leg fall back by increasing the shadow with ankle depth.

At 9.3 seconds the visible coat, collar, cuffs and sleeves have a median grey of 207. The middle half of their pixels falls between 189 and 222. About three quarters fall between 185 and 235. Those measurements include the seams, pencil lines, wet patches and rim. The lightest train-side accents reach 250. Check the values at the shoulder and hem before deciding whether the whole coat should change.

Keep weight beneath the arm, bag, elbow and shoe. Lift it along the edge facing the windows. Preserve the fingers when the hand passes the bright glass. Draw the overlay on the three-times character matte. Reduce grey multiplied by coverage and coverage together to avoid stair steps and bright fringes. Leave gaps between the single impact on the left shoulder and the two on the right. Release drops from the moving hem. A ring on the wet ground belongs behind him even when the falling rain crosses him.

The lowest pixel of a shoe cannot tell you whether it bears weight. Use the two planted flags. A planted sole gets a short occlusion stroke touching the visible shoe edge. Both airborne feet at 9.3 s get only a diffuse cast shadow. Reflect the torso about the ground under the hip and each leg about its own ground position. Break these images laterally with the same stationary ripple field. The lower page edge crops the head of the reflection in the close running view.

## Where a line earns its weight

- Start with support. Seat weight passes from the slat ends to a cleat and two trestles. Check an end view before adding grain. That view exposed a gap at the back support. Put a few short strokes directly under the feet, a longer fan of lighter strokes to the left and a broken echo below. Keep the joints in the paving visible through the shadow.
- On a window draw the thickness of the rubber, then lose part of the inner lip in the light. Two seat corners, a pole and a ceiling strip are enough to locate the interior. Leave air between them. As distance increases, average several hatch strokes into a tone before the individual strokes become isolated dots.
- Give each material its own direction. Draw short broken groups along ledges on the plaster, across the length of a slat, diagonally along the body panels and almost flat across the ground. Break a long reflected light sideways at many heights. Keep the top of the lamp housing dark enough to say where the light comes from.
- A chip or a drip is most useful at a change of plane. On the curb let a few strokes turn over the rounded lip. From the platform the curb hides its own vertical face and most of the running gear. Preserve that overlap.
- Stop at the thumbnail. If another highlight connects the coat to the paving, take it out. If a distant detail competes with the nearest lamp, keep its value and lose its sharp edge.

## Fourth pass · Read the direction of travel

Check the end of the train by itself at 480 px. When the round lens and the large window both went white, the lens looked like it could throw a beam. Keep the 0.126 m radius housing, reduce the core to 0.049 m at grey 185 and draw a narrow grey ring inside the bezel. Keep the surrounding body free of bloom. Only the ceiling strip in the nearest side window reaches 255. Let the rest of that window stay light grey so the coat remains the largest pale shape near the action.

Start the side at 159, the end at 151 and the plaster at 157. Concentrate detail at changes of material or pressure. Check the negative space between groups before adding a second stroke.

- On the flank, block the shadow below the glass at 118. Pull one family along the car, tapering off toward the windows, the roof and the far carriages. Cross those strokes only along the bottom strip. Keep the middle of each door quiet.
- Long runs rising from the foot of the wall read as grass. Rub short marks along the ledge in scattered groups. Draw down only where water actually runs off a seal. Keep long gaps beside the handle and below the gutter.
- Step from 157 to 177 to 201 near a platform lamp. Draw the two changes in wall coordinates. Keep most of the plaster clear. Start the paving at 92. Tilt the puddles with the joints. Break the reflected light into small horizontal groups below each source and leave dark intervals between them. Keep each reflection dimmer than its source.
- The shared `graphite()` pass is gone. Calls to `family()` specify a bounded place, direction, pitch, reach, pressure and ink. A fixed seed varies bow, ends and spacing. Keep a seed with the surface when it moves.

Stop the two flat carriage drawings at the tangencies of a 0.18 m quarter circle. Draw the pillar on the arc. Carry the short transverse strokes a little way onto both flats and leave a ragged strip of reflected light. Doubling pressure at a tangent makes a false seam. Use one path per gutter or kick strip all the way from the side around the arc and across the end. Turn the hood with its own set-back curve. Break up the last few lit windows with dimmer glass and one high seat back.

### Soft edges retained

The sky lightens toward the horizon through sloping clouds. Rain lowers contrast on the two distant cars. The platform lamps retain a small halo. The tail lamps use drawn rings. Water displaces the edges of the reflected strokes. The bench echo fades with distance. Front rain pressure eases through the running lane and over the paving to avoid a sudden change as a streak crosses the figure.

On the figure the back fold has a soft join. Wet shoulder and hem darks fade into dry cloth. Shadow on the upper trousers softens below the hem and the far leg changes weight with depth. Blurred coverage guides contour pressure, fingers and rim. Soften and fade the broken reflection, the diffuse cast shadow and the short contact shadow under a planted sole. Camera resampling averages fine strokes as they recede. The drawn lines and the reduced character use anti-aliasing.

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

For the empty still skip `eli-light`. For the figure proof insert the unmodified character directly before `eli-light`, then add `rain-front`. The stable character module supplies the parts, hem lifts, curve interpolation and raster. The character itself stays in its own round. In code use `compose(layers)` or `compose(layers, layers.hero)`.

## Adjacent exposures

Read `adjacent.png` by rows. Each column uses a fresh call to `draw_layers` at the time shown. Keep the light layer. Omit the figure and both rain layers so the moving drops cannot hide a drifting stroke. Each crop is 312 × 264 at page resolution. The train starts at (1128, 392), paving at (12, 775) and wall at (12, 304).

Compare absolute grey differences at identical page coordinates. Use the entire wall crop and a 218 × 216 area starting at (12, 823) inside the paving crop, clear of reflected lamps. Across 9.250, 9.292, 9.333 and 9.375 s, the mean and maximum were zero for both static samples in all three pairs. Train-side means were 11.985, 12.460 and 13.115. These last values measure movement. To check the drawing itself, follow the broken edge of the tone below the right window as it travels with the seal.

At 9.3 s, the visible trouser and shoe on the far side touch across about 15 px of the page at the ankle. Ease the upper shoe shadow and leave the space under that heel clear of drops. Keep the planted flags as the only trigger for sole contact.

## Checks and limits

Run `python3 place.py` here. The sheets show the station without the train, three views of the carriage and alternate views of the bench and lamp. `crops.png` starts with the runner at double size followed by unscaled cuts of the rear, bench, nearest light and curb. Read the five unscaled 400 × 400 cuts in `tone.png` left to right, from the side below the windows to the end, pillar, plaster at the lamp and paving. `motion.png` reads from top to bottom at 9.0, 9.3, 9.5, 10.5 and 11.5 seconds. The first two poses are airborne, the next two bear weight on the right foot and the last bears weight on both feet.

- North projects to (641.96, 469.19). The tread centre lines are at x 5.92 and 7.38 m. Wheel centres at −0.305 m with 0.305 m radius put the treads at rail height −0.61 m. The near bench foot lands between (523, 867) and (623, 860).
- The nearer tail lamp moves from x 1567 at 9.0 s to 1342 at 10.5 s. The second lamp enters as the end recedes. Only one is in frame at 9.3 s.
- The saved layers recomposed pixel for pixel. A second draw from the guide camera matched them. No back rain appeared over opaque train pixels. The art gate passed. The character raster and matte matched the shot proof independently.
- These checks cover stills from this fixed shot. They do not establish flicker-free playback. The nearest post reflection still breaks into fairly regular horizontal groups. At thumbnail size the raised fingers still lose some separation against the lit window at 10.5 s. The narrow strip of underframe and rail is clearest in the full-size still.
