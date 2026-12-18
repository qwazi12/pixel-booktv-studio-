# Foundation • A thousand years

A separate two-minute Pixel Studio episode built on the 134-color candidate in qwazi12/pixel-booktv-studio- at 589eb32. The original v3 files remain separate. The drawings use the palette directly. Encoded YUV video and fades can introduce intermediate values.

Run `python3 rebuild.py` from this folder on macOS with FFmpeg, Pillow, NumPy, SciPy and SoundFile. The rebuild reuses the twelve WAV files and requires Menlo at /System/Library/Fonts/Menlo.ttc. It overwrites this episode’s generated outputs. The source includes the studio modules used by the render and their original credits.

- film.py draws the sets, commuters, planets, orbital routes and institutional symbols at 480 × 270.
- render.py schedules 12 ten-second narration beats, draws captions and scales to 1080p. The art updates at 12 fps in a 30 fps file. Caption boundaries within each beat are approximate.
- mix.py scores and mixes the episode. rebuild.py reserves additional headroom for AAC.
- For changed narration, run voice.py with kokoro_onnx, eSpeak and PBS_MODELS set to a folder containing kokoro-v1.0.onnx and voices-v1.0.bin. Use the cached WAVs for the supplied version. The pronunciation spelling Harry is displayed as Hari in captions.
- This is a custom coded episode. It does not automate topic research, scriptwriting, shot selection or publishing.

Story sources include Isaac Asimov, Foundation, “The Psychohistorians” and “The Encyclopedists”, the [publisher’s synopsis](https://www.penguinrandomhouse.com/series/FOU/foundation/), and Apple TV’s Foundation, season one. The station crowd is an analogy. The route map, numbered seats and DNA displays are illustrative.
