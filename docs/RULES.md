# Style bible: the rules every asset and shot follows

Each rule names where it came from. Full notes from PixelLab's documentation (about 60 pages read) are in
`docs/research/`. Rules marked **[check]** are tested automatically.

## Frame and scale
1. Native picture is 480x270 (16:9), scaled x4 to 1080p with square pixels. Sizes stay divisible by 4. [PixelLab create-image and edit-image docs]
2. Characters sit on power-of-two canvases (64x64 for the hero); the body is about 48 px tall, a 2:3 figure. The hero sets the scale for everything else. [PixelLab rotate, re-pose and 8-rotation docs; PixelLab "sidescroller world" tutorial]
3. Pick the canvas before drawing; never resize finished pixel art by plain scaling. [PixelLab create-image and resize docs]

## Views and directions
4. One camera view per shot type: side view for acting and walking, low top-down (about 20 degrees) for establishing shots. [PixelLab camera and guidance options]
5. Draw south, south-east, east, north-east and north; mirror the rest. Front and back views are left-right symmetric. Start from the front (south) view. [PixelLab general options, rotate tool, rotating-a-character guide]

## Style: palette, outline, shading, detail
6. **[check]** One locked palette: Resurrect 64 (Kerrie Lake) plus four deep shadows from Apollo (AdamCYounis), 68 colours. Any pixel outside it fails. [PixelLab palette options; Lospec palette list]
7. Materials are ramps of palette colours, dark to light, with hue shift: shadows lean purple, lights lean warm. Basic to medium shading: 3 to 5 tones per material, fewer on small parts. [PixelLab shading options; Slynyrd Pixelblog colour ramps]
8. The storyboard decides colour; the code only carries it out. Every shot in episode.json names a lighting mood, and the cast block names each character's materials (skin, robe, hair, trim). **[check]** A shot without a mood, or a character without a cast entry, fails.
9. Time of day is a palette swap (dawn, day, dusk, night, fire, holo), so lighting never adds colours. [classic game technique; enforced by our palette check]
10. Selective outline: darker on the shadow side, lighter on the lit side; inner lines one step darker. Medium detail. [PixelLab outline and detail options; Lospec outline tutorial]

## Animation
11. Animate at 12 drawings a second (on twos at 24); the camera moves every frame at 30 fps with sub-pixel steps. [Pixel Overload video, measured]
12. Keyframes first (walk: contact, down, passing, up), then in-betweens. Frame 1 is the untouched base sprite. Even frame counts, 4 to 16. [PixelLab interpolation and animate docs; Slynyrd walk cycle]
13. Ease in and out of every move (1 to 2 px a frame at the ends, 8 to 9 in the middle); anticipation, overshoot and follow-through on gestures and cloth. [Pixel Overload video]
14. Characters are paper dolls: authored parts on a skeleton; lock the head sprite when the face must not change; outfits are layers applied to every frame. [PixelLab skeleton, edit-animation and transfer-outfit docs; PixelLab 3/4 character tutorial]
15. Turn parts with a pixel-art rotation (RotSprite), never bilinear filtering. [Pixelorama via PixelLab docs; MMPX paper, McGuire 2021]

## Sets and tiles
16. Tiles are 16 or 32 px and must repeat with no seam. [PixelLab map-tiles guide and tileset docs]
17. Anything standing on the ground moves with the ground layer in parallax. [PixelLab sidescroller tutorial]

## Clean-up and quality
18. **[check]** No stray single pixels, no holes in outlines, no lines doubled to 2 px. [PixelLab tutorials: zoom in and fix stray pixels]
19. Work rough to fine: block shapes, then colour, then shading, then detail; when fixing, freeze everything outside the part being changed. [PixelLab init-image and inpainting docs]
20. Seed every random choice and keep the seed with the asset, so any shot renders the same twice. [PixelLab general options]

## Story and pacing
21. **[check]** Every shot names the line it serves and its purpose. Shots last 2 to 5 seconds. [Room 42 and Fern, measured frame by frame]
22. **[check]** Picture and sound the same length; no frozen or black stretches; -14 LUFS, true peak -1.5 dBTP. [YouTube playback level; our checklist]

## Contrast (added after the v3 review)
23. **[check]** Each character's skin, clothes and hair sit at least 15 L* apart (middle steps of their ramps), so people never blend into their clothes. [v3 review; value-structure basics]
24. **[check]** Every figure is at least 18 L* from what is behind it, measured per shot by rendering the frame with and without the characters. A shot may name when to measure (after a reveal). [v3 review]
25. Pair each character with a set from a different hue family (a purple emperor does not walk on a purple carpet). Skins have their own shadow steps, separate from wood and hair. [v3 review]
26. Limbs read apart: far-side arm and leg two steps darker, near sleeve one step lighter, inner outline where a limb crosses the body, and a wide arm and leg swing. [v3 review; PixelLab and Slynyrd walk guidance]

## Review (added after the first Dune test)
27. Passing the automatic checks is not a review. Before any render is called ready, run `python -m pbs review EP` (it compares against the approved baseline named in studio.json, Foundation v3 since Dec 17, 2026) and look at the sheet: this render, the accepted baseline (now Foundation v3) and any reference stills, row by row. Write down every place it looks worse (characters, faces, sets, light, composition, motion), even when every check passes, and report those shortfalls with the render.
28. One character design for every show. People are drawn only by `pbs.library.character.Character` (side view) and `pbs.library.rig.front_char` (front view, closeups). A show pack changes costume, colour and props, never proportions, faces or the body.
29. Figures stand about 100 px tall in the 480x270 frame (the v3 size). Closeups are head-and-shoulders busts from the front rig, eyes on the upper third.
30. Dark sets light their cast: a key light behind centre stage, light pools on the floor, and a rim light on the figures' lit edge.
31. Default outfit is a tunic over trousers so legs always read; a show pack gets a robe only by asking for it (outfit: robe, or top_kind/bottom_kind robe).

## Dec 17 candidate palette and v3 preview update

For the selected candidate work, rule 6 uses the 134-color palette in pbs/engine/palette_candidate.py. The existing 68-color historical baseline remains available for comparison. New candidate episodes explicitly select the palette and use its ramps. Legacy hex-based layers may opt into exact-color-preserving palette snapping. The compositor's intentional final grade, glow, camera interpolation and encoded YUV are evaluated separately from native art palette membership.

Use directional light motivated by visible sources, frame the subject at the required scale, and build props and textures through reusable kits. Review the combined Foundation candidate against the approved v3 render before changing the studio baseline. The pre-AAC mix now reserves an additional 0.5 dB of headroom.
