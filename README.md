# Pixel Book-vs-Show Studio (`pbs`)

A command-line tool that turns an episode folder into a finished pixel-art explainer video (book vs TV adaptation):
narration, timing, score and sound effects, picture, loudness and automatic quality checks. Everything is generated
in code. No paid services.

## Setup (once)
1. Python 3.10+, then `pip install -r requirements.txt`
2. ffmpeg on your PATH (macOS: `brew install ffmpeg`, Ubuntu: `apt install ffmpeg`)
3. GNU Unifont for the pixel text (Ubuntu: `apt install fonts-unifont`; elsewhere set `PBS_FONT=/path/to/unifont.otf`)
4. Kokoro voice model: download `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the kokoro-onnx project's
   `model-files-v1.0` GitHub release into `models/` (or set `PBS_MODELS` to their folder)
5. `python -m pbs doctor` should print `Ready.`

## Make a video
```
python -m pbs build episodes/foundation_v2
```
Output: `build/foundation_v2/foundation_v2.mp4` (1920x1080, 30 fps). On a 4-core machine version 2 takes about 3 minutes.

Stages run in this order and can be run on their own with `--stages`:

| Stage | What it does | Writes |
|---|---|---|
| `tts` | voices each line with Kokoro; unchanged lines are reused | `l1.wav` ... |
| `timeline` | start times from the real voice lengths + gaps; cues tied to lines | `schedule.json`, `cues.json` |
| `sound` | episode score and effects, voice laid in, music ducked under it | `mix_raw.wav` |
| `video` | renders every shot through the camera, grade, bloom, grain (parallel) | `video.mp4` |
| `mux` | two-pass loudness to -14 LUFS / -1.5 dBTP, joins picture and sound | `<episode>.mp4` |
| `check` | picture/sound same length, no frozen or black frames, loudness, shot length, every shot has a purpose | `check.json` |

Fast preview of single frames: `python -m pbs sheet episodes/foundation_v2 1.0,5.5,12,21.5`

## An episode folder
- `episode.json`: voice, lines (with the pause after each), cues (times tied to lines), and the shot list.
  Every shot names the line it `serves` and its `purpose`; the check stage fails a shot without them.
- `shots.py`: one function per shot id, returning layers, camera and UI for time `t` in the shot.
- `sound.py`: `design(S, cues, sched)` writes the score and effects with `pbs.library.sound`.
- `assets/`: images the shots use.

## Library
- `pbs/engine/pix.py`: v2 pixel primitives (easing, dithering, index-map shading, pixel text).
- `pbs/engine/palette.py`: the locked master palette (Resurrect 64 by Kerrie Lake + 4 deep shadows from Apollo by AdamCYounis, both from the Lospec palette list), 25 material ramps, mood swaps, palette checks.
- `pbs/engine/pix2.py`: v3 art engine: hue-shifted colour ramps (Slynyrd method), per-part form shading,
  selective outlines, inner lines, stray-pixel clean-up, RotSprite rotation.
- `pbs/library/rig.py`, `sets.py`: v2 characters, walk and idle cycles, sets and props.
- `pbs/library/sound.py`: synthesised pads, pulses and effects.
- `pbs/library/sprite_stack.py`: sprite-stack renderer (MIT, from danielwh2/sprite-stacking, licence in the file).
- `python -m pbs components` rebuilds the art-engine test sheets in `docs/components/` with their check numbers.

## Rules
`docs/RULES.md` is the style bible: every rule with its source. `docs/research/` holds the notes from PixelLab's documentation.

## Status (Dec 17, 2026)
- Version 2 is reproduced by `python -m pbs build episodes/foundation_v2` and passes all six checks.
- Version 3 (paper-doll characters on the v3 engine) is in progress.
