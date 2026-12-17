# Pixel Book-vs-Show Studio

Code-only pixel-art explainer videos (book vs TV adaptation), rendered in Python.

## Layout
- `engine/pix2.py`: v3 art engine. Hue-shifted colour ramps (Slynyrd method), per-part form shading, selective outlines, inner lines, stray-pixel clean-up, RotSprite rotation.
- `engine/comp.py`: component tests (palette, head, hand, walk, tile, light) with automatic checks: stray pixels, colour count, outline holes, doubled lines.
- `v2/scripts/`: version 2 of the 30-second Foundation test (renderer, rig, sets, shots, audio, Kokoro TTS).
- `v2/data/`: narration lines, timing cues, ship sprite slices.
- `v3/components/`: first component sheets and their check results.
- `docs/STORYBOARD_AND_CHECKLIST.md`: shot list and the 10-point production checklist.

## Run
Python 3 with numpy, pillow, scipy (v2 audio also needs kokoro-onnx, soundfile and ffmpeg).
`python3 engine/comp.py out/ c1 c2 c3 c4 c5 c6` builds the component sheets.
Some v2 scripts still use absolute work-folder paths; these get moved into a config file in the studio build.

## Status (Dec 17, 2026)
Palette, hand turning, tile and lighting pass. Head improved. Walk fails; next step is a hand-placed paper-doll parts library.
