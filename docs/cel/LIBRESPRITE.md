# LibreSprite 1.3 launch and export

Use `open -a libresprite` in a logged-in macOS desktop session. For a cold launch test, first save any work and quit the app completely. Verify the editor appears, quit normally, then repeat. Both launches succeeded on 2026-12-19.

## M1 evidence

| Step | Observation | Crash reports |
|---|---|---|
| 1. Initial count | Five prior SIGABRT reports, two on December 18 at 20:02 and three on December 19 at 02:42. | 5 |
| 2. Owner control | The owner chose Launchpad and reported success. The editor opened. Finder was not tested separately. | 5 |
| 3. LaunchServices | Two fresh processes opened the editor with a normal quit between launches. | 5 after each |
| 4. Direct executable | Running the bundle executable with no arguments opened Home and exited 0 after quit. The tablet support warning did not prevent launch. | 5 |
| 5. Help | `--help` exited 0. It lists `-b` or `--batch` for no UI, `--save-as <filename>` for conversion, `--palette <filename>` for a default palette and `--script <filename>` for a script. | 5 |
| 6. Small batch test | Converted a 4 × 4 indexed PNG fixture to ASE and back. Both commands exited 0. Decoded RGBA pixels matched, including transparency. | 5 |
| 7. Real sprite | Loaded the GPL in the editor, saved an indexed 16 × 16 canvas, drew the key with LibreSprite's native pixel API and exported it twice. Both PNG files matched byte for byte. The cel loader recovered all 54 intended pixels in place. | 5 |

All historical reports reached `_RegisterApplication` during application startup through SDL's `Cocoa_RegisterApp`. The suspected connection to launching a binary outside a window-server session remains unconfirmed. No tested launch method reproduced the abort. No application changes were made.

Count reports before and after a launch using the same scope.

```sh
find "$HOME/Library/Logs/DiagnosticReports" -maxdepth 1 -type f -name 'libresprite-*' | wc -l
```

## Draw and export

1. Create a 16 × 16 transparent sprite. From the palette menu choose **Load Palette** and open `palettes/tuesday128.gpl`. Leave the application default alone.
2. Check **Sprite → Color Mode → Indexed (No Dithering)** before drawing. Loading a palette alone left the test document in RGB. After conversion the ASE header showed 8 bits per pixel and 128 entries. Leave index 0 transparent.
3. Save the editable ASE outside the checkout. Use a one-pixel pencil with exact material indices. For this test the owner confirmed the new canvas dialog. Mouse input proved unreliable, so the drawing used individually authored `putPixel` calls inside LibreSprite. The Drive file `draw_key.js` contains the literal pixel placements. No outline generation or source image was used.
4. Set `bin` to the installed executable inside the app bundle. Run the commands below in the external working folder. The first command replays the drawing on the blank indexed `brass_key.ase`. For a finished source start with the second command. Use fresh output names to preserve prior work.

```sh
"$bin" --batch brass_key.ase --script draw_key.js --save-as harbor_key.ase
"$bin" --batch harbor_key.ase --save-as harbor_key.png
"$bin" --batch harbor_key.ase --save-as check_again.png
cmp harbor_key.png check_again.png
```

In batch mode `app.activeImage` was null. Addressing `app.activeSprite.layer(0).cel(0).image` reached the actual 16 × 16 image. A script error can still leave a blank export. Inspect stderr and check the pixel data even when the command exits successfully.

**Manual fallback.** If batch export is unavailable, the owner can open the finished `harbor_key.ase` in LibreSprite and use **File → Save As** with a new PNG filename. Keep one frame, original dimensions, indexed colours and transparency. Avoid scaling, trimming, dithering and palette conversion. Use the identical loader check below. This fallback was not needed or tested.

## Verify the M1 export

From the repo root, set `sprite` to the PNG path. This test uses the M1 loader and the model sheet's brass ramp. The 5× image is only a review aid.

```sh
python3 - "$sprite" <<'PY'
import sys
from collections import Counter
from PIL import Image
from cel.core import Palette
from cel.sprite_io import load_png

path = sys.argv[1]
im = Image.open(path)
assert im.mode == "P" and im.size == (16, 16)
assert im.info["transparency"] == 0
assert Counter(im.getdata()) == {0: 202, 63: 11, 67: 13, 74: 18, 83: 12}
pal = Palette("scenes/model_sheet/palette.json")
rows = load_png(path, pal, ["brass"])
assert len(rows) == 54
for x, y, material, tone in rows:
    assert material == "brass" and im.getpixel((x, y)) == [63, 67, 74, 83, 102][tone]
print("PASS 54 brass pixels and 202 transparent pixels")
PY
```

The exported positions and indices also matched every placement in the authored pixel list. Reviewed at 1:1 and 5× nearest neighbour. Zero drawing revisions. This is an import test fixture for M4. Creative acceptance remains with the owner.
