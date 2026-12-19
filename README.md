# Pixel Video Studio (`pbs`)

**Cel route.** Start with [the overhaul plan](OVERHAUL-PLAN.md) and [cel documentation](docs/cel/), including the [production standard](docs/cel/STANDARD.md). The harbor office is the first production test for a reusable story-to-film studio. The `pbs` pipeline described below is legacy and frozen at `legacy-pbs-freeze`.

> **One working branch (since 18 Dec 2026):** `main` is the only branch Claude Code and Codex work on. Read
> [COLLABORATION.md](COLLABORATION.md) before starting and log every session in [HANDOFF.md](HANDOFF.md). Older
> branches are kept as history only; `snapshot/*-2026-12-18` record each head just before the merge.

## Mission statement (approved by Boah, Dec 17, 2026)

The pixel studio is a code-run video maker that turns any topic into a polished pixel-art video.

- **Purpose:** to let you make pixel-art videos on any subject without drawing or animating by hand, as one production line in your production company.
- **Mission:** you give it a topic and a script, and it builds the whole video in code: voice, sets, characters, lighting, music and the final MP4, with one command.
- **Goal:** game-quality pixel animation, smooth and cinematic, held to the same standard every time, so episodes on any topic can come out on a steady schedule.
- **How it stays topic-free:** sets, characters, palettes and moods are reusable building blocks, and each new subject adds its own pack. Foundation, Reacher and Dune were only tests.
- **What it's modeled on:** your manhwa studio, so it can run as a pipeline from script to posting.

A command-line tool that turns an episode folder into a finished pixel-art video on any topic (explainers, stories,
recaps, history, business; book vs adaptation was only the first test format):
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
python -m pbs build episodes/foundation_v2     # version 2, the original look
python -m pbs build episodes/foundation_v3     # version 3: paper-doll characters, locked palette, moods
python -m pbs build episodes/reacher_killing_floor_test   # any show: templates + a show pack, no episode code
```

## Any topic: show packs and templates
- `shows/<name>/show.json`: a topic or series pack (the name is historical): the cast (each character as palette materials and kinds: skin, hair and hair style,
  top and top kind, bottom and bottom kind, shoes, build), its sets (a kit plus options), and its music (root, mode, tempo).
- `pbs/templates.py`: the shot types every show shares: `establish`, `walk`, `stand` (with gestures: point, raise,
  reach, talk), `talk`, `closeup`, `versus` (any two things side by side, labels set per shot) and `title`.
- `pbs/library/kits.py`: set kits: `street`, `diner`, `office`, `country_road`, `backdrop` (sky and time of day as options).
- `pbs/library/character.py`: one paper-doll character for every show: shirts, jackets, robes, trousers, skirts,
  hair styles, beards, and gestures with wind-up and overshoot.
- `pbs/library/autoscore.py`: score and sound effects read from the shot list (whoosh on cuts, footsteps on walks,
  thuds on gestures, chimes on tags and titles).
- An episode that uses templates only needs `episode.json` (lines with their facts, sources, cues and the shot list).
- `python -m pbs palette` draws the live palette next to the candidate palette for review.
Output: `build/<episode>/<episode>.mp4` (1920x1080, 30 fps). On a 4-core machine each takes about 3 minutes.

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
- `episode.json`: voice, lines (with the pause after each), cues (times tied to lines), the cast and the shot list.
  Every shot names the line it `serves`, its `purpose` and its lighting `mood`; the cast names each character's
  materials (skin, robe, hair, trim). The check stage fails a shot without a purpose or mood, or a character with no cast entry.
- `shots.py`: one function per shot id, returning layers, camera and UI for time `t` in the shot.
- `sound.py`: `design(S, cues, sched)` writes the score and effects with `pbs.library.sound`.
- `assets/`: images the shots use.

## Library
- `pbs/engine/pix.py`: v2 pixel primitives (easing, dithering, index-map shading, pixel text).
- `pbs/engine/palette.py`: the locked master palette (Resurrect 64 by Kerrie Lake + 4 deep shadows from Apollo by AdamCYounis, both from the Lospec palette list), 25 material ramps, mood swaps, palette checks.
- `pbs/engine/pix2.py`: v3 art engine: hue-shifted colour ramps (Slynyrd method), per-part form shading,
  selective outlines, inner lines, stray-pixel clean-up, RotSprite rotation.
- `pbs/library/doll.py`: v3 paper-doll characters (locked head, skeleton walk from Slynyrd's key poses, robe hem follows the feet, far limbs darker); `doll_compat.py` lets an episode swap them in for the v2 calls.
- `pbs/library/rig.py`, `sets.py`: v2 characters, walk and idle cycles, sets and props.
- `pbs/library/sound.py`: synthesised pads, pulses and effects.
- `pbs/library/sprite_stack.py`: sprite-stack renderer (MIT, from danielwh2/sprite-stacking, licence in the file).
- `python -m pbs components` rebuilds the art-engine test sheets in `docs/components/` with their check numbers.

## Rules
`docs/RULES.md` is the style bible: every rule with its source. `docs/research/` holds the notes from PixelLab's documentation.

## Status (Dec 17, 2026)
- Version 2 is reproduced by `python -m pbs build episodes/foundation_v2` and passes all six checks.
- Version 3 renders with `python -m pbs build episodes/foundation_v3` and passes all eight checks. New in v3: side-view
  characters are paper dolls on the v3 engine, drawn only in the master palette, with per-shot moods and an episode cast.
- Still on v2 drawing: the sets, the front-view emperors and the commissioners (old colours, not palette-locked yet).

## Shared production and review

- [Codex and Claude Code handoff](docs/PRODUCTION_HANDOFF.md) is the common index for the Drive videos, production source and comparison evidence.
- Build the five-improvement Foundation candidate with `python -m pbs build episodes/foundation_v3_improved`. It uses the approved 134-color candidate and enables all five previews. [Episode notes](episodes/foundation_v3_improved/README.md).
- Build the separate freight-clerk episode with `python -m pbs build episodes/delivery`. [Episode notes](episodes/delivery/README.md).
- Shared palette activation and exact-color layer snapping support legacy sets. A show's set may specify `key_light: ["#ffe6b0", "right", 0.35]`, and stand/establish shots may set `zoom` with `focus` for closer compositions. `kits.ceremonial_props` supplies reusable banners and braziers. The larger lit emperor is achieved through the existing front-rig scale and shared scene-light helper.
- The compositor initializes episode/palette state in every worker; mux targets -2.0 dBTP before AAC to reserve headroom.
- The original Foundation v3 episode, archived standard MP4, and studio.json baseline remain available. Approval of the combined candidate and the shared Dune/Reacher proof are pending.
