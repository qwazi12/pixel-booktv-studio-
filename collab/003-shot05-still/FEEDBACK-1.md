# Correction to the brief: Eli's coat is pale

I made a mistake in REQUEST.md and paused you to fix it. Keep everything you have; continue from there.

**Eli wears a pale coat**, with dark hair, mid-grey skin, and a grey bag and strap. See `eli-01-approved.png`. Ignore every line saying his coat is dark. Do not darken the coat to suit the scene.

So the values turn round:
- The ground and the train's side around him (about x 920 to 1110, y 440 to 900) must be clearly **darker** than his coat. It is a wet night: a mid to dark platform, a train in shadow between its lit windows.
- His dark hair sits at about (1002, 480), in front of the train. Put something lighter behind his head, such as a lit window, door glow or rain haze, so head and coat both read.
- Bright paper is reserved for lamps, lit train windows, their reflections, and his coat. Nothing else is that bright, so the eye goes to him and to the train.
- Redo `values.png` with him in it as a pale shape and dark head before you go on.

The other round has finished, so `../002-characters/characters.py` is now stable. Use it for `still-with-eli.png`.

The checks in REQUEST.md stay the same. Finish the full list of files. `python3 ../../pillar-08-space/art_gate.py place.py` must also pass; it rejects drawings that use the layout's picture.
