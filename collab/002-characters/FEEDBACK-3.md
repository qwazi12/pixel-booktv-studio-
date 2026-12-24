# Round 002, fourth pass: the shoe from behind, then the finish

The third pass worked. The coat settles, the hands are steady, and your drawings now run in the film's own camera: `../../pillar-08-space/shot_proof.py`, shot 05, 9 to 12 s. `shot05-close-1.png` (attached) shows drawings 0 to 47. The arm jump you reported at drawing 68 was a fault in our skeleton. It is fixed there.

## Must fix, it blocks the shot
1. **Drawing 6: the raised shoe floats free of the trouser leg.** Drawings 1, 3 and 8 also show the shin ending before the shoe, or an odd wedge where they meet. The switch `raised=(a>145 and ... )` chooses between two different ways of drawing the foot. Replace it with one foot that turns continuously from side to sole, always joined to the trouser cuff at the ankle.
2. Extend `smooth_check.py`: over all 72 poses of shot 05, seen from the film camera, cuff and shoe must overlap in every drawing, and the shoe outline must not jump. Report the worst case before and after.
3. The coat hem and vent must not cut through the rear leg at any of those 72 poses.

## Then the finish, from the art director's review
4. **Eli's face:** the tone is flat and even. Group the shadow under brow, cheekbone and jaw, leave a few small light areas, fewer strokes. Brows are blocks: give them hair direction and a softer end. Lower edge of the jaw is too flat. Eyes slightly uneven and tired.
5. **Eli's hair:** hide the repeated curl. Fewer marks, grouped into light and dark masses. Do not add density.
6. **Looking up:** the neck stretches. Pivot the head and show the underside of the jaw; collar and neck stay attached.
7. **Stranger:** from behind the hair is now a set of even vertical folds, like a curtain. Break it into short soft clusters of different lengths that feather out at the nape. Lighten the collar edge. Make the face a little uneven so it is not a mask.
8. **Hands:** fingers are long, stiff and parallel. Draw a palm plane, knuckles, fingers that curl by different amounts, and a thumb that visibly wraps in the fist.
9. Remove straight armhole creases and any stroke that crosses the outline. Vary folds: tight on the inside of a bend, stretched on the outside.

Keep the interface, sizes and strap. Points 1 to 3 come first; do not trade them for the finish. Same deliverables, plus `foot.png`: the 24 poses of one run stride from behind through the film camera, feet and hem large. Final reply under 250 words.
