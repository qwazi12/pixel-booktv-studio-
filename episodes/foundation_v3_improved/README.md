# Foundation v3 improved candidate

This episode incorporates the five visual previews from the original v3-improve-preview branch. The approved standard render and original episode are retained for comparison. The candidate activates the 134-colour palette and recast, directional scene light, closer tribunal and approach framing, throne-room texture and props, and the larger lit emperor by default. The reusable palette, lighting, camera and prop support is in the shared PBS engine.

Run from the repository root with the existing GNU Unifont and Kokoro models configured as described in the root README.

```sh
python -m pbs doctor
python -m pbs build episodes/foundation_v3_improved --workers 4
```

To preview only selected visual changes, set PBS_V3_TRY to a comma-separated list of light,framing,throne,emperors. PBS_PALETTE can override the episode palette. The `snap_layers` setting maps legacy hex-based set art to the selected palette, while retaining exact existing palette colors. The composite grade and video encoding add further colors.

The reference ship asset is read from episodes/foundation_v3/assets/ship_slices.png. The v3 comparison render stays in archive/videos/foundation-v3. The combined review copy uses the already recorded approved reference soundtrack for identical comparison timing. A fresh build voices the existing script with its configured local voice.
