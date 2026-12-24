# Round 002, sixth pass: sitting, looking down, and holding the umbrella

The coat now swings properly in the run. Keep the shoe, hem and run exactly as they are.

`sitting-1.png` (attached) shows both people sitting down, from the side: the grey layout above, your drawing of the same poses below. The poses come from `../../pillar-08-space/scenes/last_train`, through `Scene.load(...).actors['eli'].body(t)`. Eli sits from 16.2 to 16.95 s, the stranger from 20.7 to 21.7 s. Both stay seated until 30 s.

## Must fix
1. **The coat ignores the bench.** Seated, it still hangs straight down, through the seat. It should fold at the hip, lie over the thighs, and fall in front of the seat edge and behind or beside the hips onto the seat. No cloth below the seat top behind the knees. Blend it smoothly from standing to seated through the poses in between.
2. Work out how seated a pose is from the joints (thigh angle), or add an optional argument from 0 to 1. Keep the present call working and every standing and running drawing unchanged.
3. **Stray grey patch:** when Eli looks down and partly away (16.5 s and 18.0 s), a grey shape floats beyond his nose. Find it and remove it. Check the whole range of head turns with the head down for both people.
4. **Bag:** seated, it rests on the bench by his left hip. It does not hang behind him in the air. The strap stays on his right shoulder.
5. **Hands:** seated and waiting, his hands rest and rub together above his knees. They must read as two hands with weight, not paddles.
6. **Umbrella grip:** a hand closed around a shaft 26 mm wide. Let a hand take an optional shaft direction, so the fingers wrap it and the thumb closes over. The stranger holds it from 18.92 to 24.3 s in the left hand, Eli from 23.7 s in the right hand, and both hold it for a moment in between. You draw the hands; the umbrella itself is a separate layer.

## Views to test
Through the film's cameras, `Scene.camera(Scene.shot(t), t)`: shots 07, 08, 09, 10, 11 and 12, so front, three-quarter, side and back. Both people.

Same tests as before for popping between drawings, over 14 to 30 s. Deliver `seated.png` (both people, five views, seated), `sitting.png` (eight stages of sitting down, side and three-quarter) and `grip.png` (large hands: holding, handing over, both holding). Do not redesign the faces. Final reply under 250 words.
