# Step 0.4: hands, grips and talking mouths
Source: nine reference sheets from the owner (hand construction, holding objects, holding phones, hand poses, pointing, foreshortening, two mouth charts). Used for principles; none is copied or stored here.

## Hands: what we keep
1. **Same order every time:** palm wedge, knuckle arc and thumb wedge, joints, then the drawing.
2. **The knuckles form an arc.** The middle one is highest, the little one lowest. Fingertips follow the same arc.
3. **Three bones per finger.** Each is shorter than the one before. The thumb has its own base and moves separately.
4. **A resting hand is never flat.** Fingers curl a little more from first to little finger.
5. **A finger pointing at the camera** is drawn as overlapping rounded forms, not as a short finger.
6. **Pointing:** one straight finger, three folded, thumb over them. The gesture must read from the outline alone.

## Grips: what we keep
1. **Layer order:** palm, object, fingers. The thumb closes from the other side.
2. **Thickness decides the hand.** Thin handle: fingers close far round. Glass: fingers stay open.
3. **Small things** are held between the pads of thumb and first finger, not in the fist.
4. **A phone** rests on the palm; finger ends hold the far edge, the thumb the near edge.
5. **Handover:** the receiver closes first, then the giver opens. This rule is ours, from testing the scarf scene.

## Mouths: what we keep
Eleven shapes and a rest shape cover speech. The groups come from combining the two charts.

| Shape | Sounds | Key feature |
|---|---|---|
| MBP | M B P | Lips fully closed. Never skip it |
| AH | A I | Widest opening, jaw lowest |
| EH / EE | bed / see | Half open / corners pulled wide |
| OH / OO | O / U W Q | Round / small and pushed forward |
| FV | F V | Upper teeth on lower lip |
| L / TH | L / TH | Tongue up / tongue between teeth |
| S | S Z SH CH J | Teeth nearly together |
| D | C D G K N R T Y | Quick in-between |

- The jaw drops with the mouth; the skull stays still.
- Each mouth is needed from the front and the side.
- New mouth every second frame at most. Our test shows it about one frame before the sound (our choice; adjust by eye).

## Conflicts and what we leave out
- The charts disagree on G, R and C/D/N. We use one quick in-between shape for all.
- One chart gives A, E and I a single mouth. We split them, because "see" and "bed" look different.
- Thick cartoon mouth outlines and heavy black interiors: not our pencil style.
- The colour coding on the pointing sheets is a teaching aid only.
- Garbled text on one sheet was ignored.

## What is built
- `../pillar-01-figure/hands.py`: one jointed hand, any pose, angle or grip. `../pillar-01-figure/pencil.py`: mouths, jaw and blink.
- `examples.py`: four sheets and a 5.6 s talking test with sound.
- "The Scarf" now has a pickup and a real handover (eight shots, 15 s).

## Checked
- Finger-to-object gap on handle, bottle and glass: at most 0.0012 of a hand length.
- All 24 planned mouth shapes in the talking test reach the screen.
- **Not checked:** lip-sync by ear and eye at full speed. Sounds inside a phrase are spread by estimate, not measured.

## Gaps
- Mouths are drawn for front and side only, not three-quarter.
- Phone, coin and key are placed by hand; only round objects have a calculated grip.
- The voices are the computer's built-in ones, as placeholders.
