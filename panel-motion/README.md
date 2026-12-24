# Panel motion test

Moves finished comic panels instead of slowly zooming on them. First test: three panels, 21 seconds, 1920x1080, 30 fps.

- `masks.py`: hand-placed outlines, tightened automatically, cut out the characters and the sound-effect lettering.
- `anim.py`: fills in what was behind them, streams the background, sways hair, narrows an eye, lands the lettering, adds dust, sparks, shake and flash.

Run `masks.py`, then `anim.py look sheet.png 0,50,120` for stills or `anim.py go out.mp4 0 631` for video.
The panels (`v1.png` to `v3.png`) are not in this repo. The outlines are written for those three panels, so this is a test, not yet a tool that takes any panel.
